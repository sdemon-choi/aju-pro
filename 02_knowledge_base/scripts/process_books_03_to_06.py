"""3권~6권([박주현] 4종) 전처리, 문단 자연 리플로우, 챕터별 MD 분할 및 가독성 강화 PDF 생성 스크립트."""
from __future__ import annotations

import html
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "raw"
CHROME_EXE = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

BOX_CHARS = set("┌┐└┘─│├┤┬┴┼═║╔╗╚╝╠╣╦╩╬")
BULLET_RE = re.compile(
    r"^(\d+[\.\)]\s|\(\d+\)\s|[가나다라마바사아자차카타파하]\)\s|[①②③④⑤⑥⑦⑧⑨⑩]|★|◆|●|■|▶|▷|※|-\s|·\s|【|\[)"
)
SENT_END_RE = re.compile(r'[\.\?\!…"\'\)\]\>]$')


def sanitize_filename(name: str) -> str:
    s = re.sub(r'[<>:"/\\|?*]', "", name).strip()
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_.")
    return s[:64] or "chapter"


def is_box_or_table_line(ln: str) -> bool:
    if any(ch in BOX_CHARS for ch in ln):
        return True
    if re.search(r"\S\s{4,}\S", ln) and len(ln.strip()) <= 68:
        return True
    return False


def reflow_korean_lines(lines: list[str]) -> str:
    """구형 35자 강제 줄바꿈 텍스트를 자연스러운 문단으로 리플로우 (ASCII 표·목록·제목 보존)."""
    out: list[str] = []
    para_buf: list[str] = []
    pre_buf: list[str] = []

    def flush_para() -> None:
        if not para_buf:
            return
        # Join wrapped Korean lines cleanly: add space only when needed between words
        joined = para_buf[0]
        for nxt in para_buf[1:]:
            if not joined:
                joined = nxt
            elif joined.endswith((" ", "-", "(", "[", "「", "《", "‘", "“")):
                joined += nxt
            elif nxt.startswith((" ", ".", ",", "!", "?", ")", "]", "」", "》", "’", "”", "는", "은", "이", "가", "을", "를", "의", "에", "에서", "로", "으로", "와", "과", "도", "만", "고", "며", "면", "서", "다", "요", "죠", "니", "까", "지", "데", "라", "야")):
                # Korean syllable split across 35-char hard wrap (e.g. "달라지\n는군요") -> join without space
                joined += nxt
            else:
                joined += " " + nxt
        out.append(joined)
        para_buf.clear()

    def flush_pre() -> None:
        if not pre_buf:
            return
        out.append("```text")
        out.extend(pre_buf)
        out.append("```")
        pre_buf.clear()

    for raw_ln in lines:
        ln = raw_ln.rstrip()
        stripped = ln.strip()

        if not stripped:
            flush_para()
            flush_pre()
            if out and out[-1] != "":
                out.append("")
            continue

        if is_box_or_table_line(ln):
            flush_para()
            pre_buf.append(ln)
            continue

        flush_pre()

        # Horizontal divider
        if re.match(r"^[-=*#]{3,}(\s+[-=*#]{1,})*$", stripped):
            flush_para()
            out.append("---")
            out.append("")
            continue

        # Indented new paragraph (2+ leading spaces) or bullet/list item
        is_indented = len(ln) - len(ln.lstrip(" ")) >= 2
        is_bullet = bool(BULLET_RE.match(stripped))
        if is_bullet:
            flush_para()
            para_buf.append(stripped)
            continue

        if is_indented and para_buf and SENT_END_RE.search(para_buf[-1]):
            flush_para()
            out.append("")
            para_buf.append(stripped)
            continue

        para_buf.append(stripped)

    flush_para()
    flush_pre()
    # Collapse >1 blank lines
    cleaned: list[str] = []
    blank = 0
    for item in out:
        if item == "":
            blank += 1
            if blank <= 1:
                cleaned.append("")
        else:
            blank = 0
            cleaned.append(item)
    return "\n".join(cleaned).strip() + "\n"


def detect_splits(book_code: str, lines: list[str]) -> list[tuple[int, str]]:
    """책별 구조에 맞춘 정밀 챕터 분할 지점 [(0-based line_idx, chapter_title)] 반환."""
    splits: list[tuple[int, str]] = []
    n = len(lines)

    def next_nonempty(idx: int) -> str:
        for k in range(idx + 1, min(idx + 5, n)):
            s = lines[k].strip()
            if s:
                return s
        return ""

    if book_code == "book_03":
        # 왕초보 사주학(心理篇): 서문 + 제N부 제N장 + 의견 1409
        cur_part = ""
        for i, ln in enumerate(lines):
            s = ln.strip()
            if re.match(r"^第\s*[一二三四五六七八九十]+\s*部$", s):
                nxt = next_nonempty(i)
                cur_part = f"{s.replace(' ', '')} {nxt}".strip()
                splits.append((i, cur_part))
            elif re.match(r"^第\s*[一二三四五六七八九十]+\s*章$", s):
                nxt = next_nonempty(i)
                prefix = cur_part.split()[0] + " " if cur_part else ""
                splits.append((i, f"{prefix}{s.replace(' ', '')} {nxt}".strip()))
            elif s.startswith("제목 :"):
                splits.append((i, s.replace("제목 :", "").strip()))

    elif book_code == "book_04":
        # 왕초보 사주학(연구편): 서문 + 제4~7부 + 핵심 대주제
        for i, ln in enumerate(lines):
            s = ln.strip()
            if re.match(r"^제\s*[4567]\s*부$", s):
                nxt = next_nonempty(i)
                splits.append((i, f"{s.replace(' ', '')} {nxt}".strip()))

    elif book_code == "book_05":
        # 陰陽五行篇: 제1~5부 + 번호 절 (1. 木, 2. 火 ... / 1. 오행의 상생 ... / 1. 생이 지나치면 ...)
        cur_part = ""
        for i, ln in enumerate(lines):
            if i < 10:
                continue  # skip cover TOC
            s = ln.strip()
            if re.match(r"^第\s*[一二三四五]+\s*部$", s):
                nxt = next_nonempty(i)
                cur_part = s.replace(" ", "")
                title = f"{cur_part} {nxt}".strip() if len(nxt) <= 25 else cur_part
                splits.append((i, title))
            elif re.match(r"^[1-7]\.\s*[가-힣一-龥]", s) and len(s) <= 32:
                prev_blank = (i == 0 or not lines[i - 1].strip())
                if prev_blank:
                    prefix = f"{cur_part} " if cur_part else ""
                    splits.append((i, f"{prefix}{s}"))

    elif book_code == "book_06":
        # 알기쉬운天干地支: 들어가는 말 + 제1부(1~3장) + 제2부(1.甲木~10.癸水) + 제3부(1.子水~12.亥水)
        cur_part = ""
        for i, ln in enumerate(lines):
            if i < 15:
                continue  # skip cover TOC
            s = ln.strip()
            if re.match(r"^第\s*[一二三]\s*部$", s):
                nxt = next_nonempty(i)
                cur_part = s.replace(" ", "")
                title = f"{cur_part} {nxt}".strip() if len(nxt) <= 25 else cur_part
                splits.append((i, title))
            elif re.match(r"^제\s*[123]\s*장$", s):
                nxt = next_nonempty(i)
                prefix = f"{cur_part} " if cur_part else ""
                title = f"{prefix}{s.replace(' ', '')} {nxt}".strip() if len(nxt) <= 28 else f"{prefix}{s.replace(' ', '')}"
                splits.append((i, title))
            elif re.match(r"^(\d{1,2})\.\s*[甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥][木火土金金水]$", s):
                prefix = f"{cur_part} " if cur_part else ""
                splits.append((i, f"{prefix}{s}"))

    # Ensure intro section from line 0 if first split is > 20 lines in
    if not splits or splits[0][0] > 20:
        splits.insert(0, (0, "들어가는 말 (서문)"))

    # Merge tiny splits (< 8 lines, e.g., part header immediately followed by chapter 1)
    merged: list[tuple[int, str]] = []
    for pos, title in splits:
        if merged and (pos - merged[-1][0]) < 8:
            # Keep combined title on earlier start
            merged[-1] = (merged[-1][0], f"{merged[-1][1]} - {title}")
        else:
            merged.append((pos, title))
    return merged


def md_body_to_html(md_text: str) -> str:
    """리플로우된 MD 텍스트를 깔끔한 HTML로 변환."""
    lines = md_text.splitlines()
    out: list[str] = []
    in_code = False
    code_buf: list[str] = []

    for ln in lines:
        s = ln.strip()
        if s.startswith("```"):
            if in_code:
                out.append('<pre class="ascii-block">' + html.escape("\n".join(code_buf)) + "</pre>")
                code_buf.clear()
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_buf.append(ln)
            continue
        if not s:
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl + 1} class='md-h{lvl}'>{html.escape(m.group(2))}</h{lvl + 1}>")
        elif s == "---":
            out.append("<hr class='md-hr'/>")
        elif BULLET_RE.match(s) and len(s) <= 60:
            out.append(f"<p class='sub-head'>{html.escape(s)}</p>")
        else:
            out.append(f"<p>{html.escape(s)}</p>")
    if code_buf:
        out.append('<pre class="ascii-block">' + html.escape("\n".join(code_buf)) + "</pre>")
    return "\n".join(out)


def build_readable_pdf(title: str, subtitle: str, md_files: list[Path], html_out: Path, pdf_out: Path) -> None:
    """가로 간격(자간·여백·자연 리플로우)과 글자 크기(10.8pt)를 읽기 편하게 최적화한 PDF 생성."""
    toc_rows: list[str] = []
    sections: list[str] = []

    for idx, fp in enumerate(md_files, 1):
        md_text = fp.read_text(encoding="utf-8")
        first_line = md_text.splitlines()[0].lstrip("# ").strip() if md_text.splitlines() else fp.stem
        toc_rows.append(
            f"<tr><td class='tc'>{idx:02d}</td><td><strong>{html.escape(first_line)}</strong></td>"
            f"<td class='fname'>{html.escape(fp.name)}</td></tr>"
        )
        sections.append(
            f"""
            <section class="chapter">
              <div class="chapter-meta">{idx:02d} / {len(md_files)} · {html.escape(title)}</div>
              {md_body_to_html(md_text)}
            </section>
            """
        )

    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<title>{html.escape(title)}</title>
<style>
  @page {{
    size: A4;
    margin: 19mm 19mm 19mm 19mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Malgun Gothic", "맑은 고딕", "Apple SD Gothic Neo", sans-serif;
    color: #1a202c;
    font-size: 10.8pt;
    line-height: 1.84;
    letter-spacing: 0.015em;
    margin: 0;
  }}
  .cover {{
    min-height: 232mm;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background: linear-gradient(145deg, #0f172a 0%, #1e3a5f 55%, #0f766e 100%);
    color: #ffffff;
    border-radius: 14px;
    padding: 48px 42px;
    page-break-after: always;
  }}
  .cover-eyebrow {{
    font-size: 9.8pt;
    letter-spacing: 1.6px;
    color: #99f6e4;
    font-weight: 700;
    margin-bottom: 14px;
  }}
  .cover h1 {{
    font-size: 27pt;
    margin: 0 0 14px 0;
    line-height: 1.32;
  }}
  .cover p {{
    font-size: 11.5pt;
    color: #e2e8f0;
    margin: 0;
    line-height: 1.7;
  }}
  .cover-foot {{
    margin-top: 42px;
    font-size: 9.5pt;
    color: #cbd5e1;
    border-top: 1px solid rgba(255,255,255,0.22);
    padding-top: 14px;
  }}

  .toc-page {{ page-break-after: always; }}
  .toc-title {{
    font-size: 15.5pt;
    color: #0f172a;
    border-left: 4px solid #0f766e;
    padding-left: 11px;
    margin: 0 0 14px 0;
  }}
  table.toc {{
    width: 100%;
    border-collapse: collapse;
    font-size: 9.3pt;
    line-height: 1.5;
  }}
  table.toc th, table.toc td {{
    border: 1px solid #cbd5e1;
    padding: 6px 8px;
  }}
  table.toc th {{ background: #f1f5f9; text-align: left; }}
  .tc {{ text-align: center; width: 38px; font-weight: 700; color: #0f766e; }}
  .fname {{ color: #64748b; font-family: Consolas, monospace; font-size: 7.8pt; }}

  .chapter {{ page-break-before: always; }}
  .chapter-meta {{
    font-size: 8.2pt;
    color: #64748b;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 4px;
    margin-bottom: 12px;
  }}
  .md-h1 {{
    font-size: 15pt;
    color: #0f172a;
    background: #f1f5f9;
    border-left: 4px solid #1d4ed8;
    padding: 8px 13px;
    border-radius: 5px;
    margin: 0 0 16px 0;
    line-height: 1.4;
    page-break-after: avoid;
  }}
  .md-h2 {{
    font-size: 12.5pt;
    color: #1e3a8a;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 4px;
    margin: 18px 0 10px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 11px 0;
    text-align: justify;
    word-break: keep-all;
    overflow-wrap: break-word;
  }}
  p.sub-head {{
    font-weight: 700;
    color: #0f172a;
    margin: 14px 0 6px 0;
    text-align: left;
    page-break-after: avoid;
  }}
  .md-hr {{
    border: 0;
    border-top: 1px dashed #cbd5e1;
    margin: 14px 0;
  }}
  pre.ascii-block {{
    font-family: "D2Coding", "GulimChe", "DotumChe", Consolas, monospace;
    font-size: 9pt;
    line-height: 1.48;
    letter-spacing: 0;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 10px 12px;
    margin: 12px 0;
    white-space: pre-wrap;
    overflow-wrap: break-word;
    page-break-inside: avoid;
  }}
</style>
</head>
<body>
  <div class="cover">
    <div class="cover-eyebrow">SAJU ARCHIVE · READABLE EDITION (10.8PT · REFLOWED)</div>
    <h1>{html.escape(title)}</h1>
    <p>{html.escape(subtitle)}</p>
    <div class="cover-foot">원본 텍스트의 좁은 줄바꿈을 자연스러운 문단으로 정리하고 글자 크기·자간·여백을 최적화한 전자책 PDF입니다. (총 {len(md_files)}개 챕터)</div>
  </div>

  <div class="toc-page">
    <h2 class="toc-title">목차 (총 {len(md_files)}개 챕터)</h2>
    <table class="toc">
      <thead><tr><th class="tc">No</th><th>챕터 제목</th><th>MD 파일명</th></tr></thead>
      <tbody>{"".join(toc_rows)}</tbody>
    </table>
  </div>

  {"".join(sections)}
</body>
</html>
"""
    html_out.write_text(doc, encoding="utf-8")
    cmd = [
        str(CHROME_EXE),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_out}",
        html_out.as_uri(),
    ]
    subprocess.run(cmd, check=True, timeout=120)


BOOKS = [
    ("book_03", "[박주현]왕초보 사주학(心理篇)", "제3권 · 십성의 원리 · 부부의 심리학 · 사주의 심리학"),
    ("book_04", "[박주현]왕초보 사주학(연구편)", "제4권 · 연구 명리학 · 종합 명리학 · 실전 명리학"),
    ("book_05", "[박주현]陰陽五行篇", "제5권 · 음양오행의 원리 · 상생상극 · 변화론"),
    ("book_06", "[박주현]알기쉬운天干地支", "제6권 · 간지일반론 · 십간각론(甲~癸) · 십이지각론(子~亥)"),
]


def main() -> None:
    for code, title, subtitle in BOOKS:
        raw_src = RAW_DIR / f"{title}.txt"
        bdir = ROOT / code
        raw_dst = bdir / "01_raw" / f"{title}.txt"
        ch_dir = bdir / "02_chapters"
        st_dir = bdir / "03_structured"
        raw_dst.parent.mkdir(parents=True, exist_ok=True)
        ch_dir.mkdir(parents=True, exist_ok=True)
        st_dir.mkdir(parents=True, exist_ok=True)

        if not raw_dst.exists():
            shutil.copy2(raw_src, raw_dst)

        text = raw_src.read_bytes().decode("cp949")
        (bdir / f"{code}_utf8.txt").write_text(text, encoding="utf-8")
        lines = text.splitlines()

        splits = detect_splits(code, lines)
        # Clear any old md files if re-running
        for old in ch_dir.glob("*.md"):
            old.unlink()

        md_files: list[Path] = []
        for idx, (start, ch_title) in enumerate(splits, 1):
            end = splits[idx][0] if idx < len(splits) else len(lines)
            body = reflow_korean_lines(lines[start:end])
            fname = f"{idx:02d}_{sanitize_filename(ch_title)}.md"
            fp = ch_dir / fname
            fp.write_text(f"# {ch_title}\n\n{body}", encoding="utf-8")
            md_files.append(fp)

        html_out = bdir / f"{title}.html"
        pdf_out = bdir / f"{title}.pdf"
        build_readable_pdf(title, subtitle, md_files, html_out, pdf_out)
        print(f"[OK] {code} | {len(md_files):2d} MD chapters | PDF: {pdf_out.name} ({pdf_out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
