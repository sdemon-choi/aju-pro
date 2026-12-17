"""1권([박주현]알기쉬운四柱유틸리티)과 2권([박주현]역학 입문)의 챕터 .md 원문 전체를
각각 책 이름의 PDF 파일로 변환하는 스크립트."""
from __future__ import annotations

import html
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHROME_EXE = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

BOOKS = [
    {
        "title": "[박주현]알기쉬운四柱유틸리티",
        "subtitle": "제1권 · 챕터별 Markdown 원문 합본 (총 27개 챕터)",
        "chapters_dir": ROOT / "book_01" / "02_chapters",
        "html_out": ROOT / "book_01" / "[박주현]알기쉬운四柱유틸리티.html",
        "pdf_out": ROOT / "book_01" / "[박주현]알기쉬운四柱유틸리티.pdf",
    },
    {
        "title": "[박주현]역학 입문",
        "subtitle": "제2권 · 초보자를 위한 역학 입문 (정현우 박사) · 챕터별 Markdown 원문 합본 (총 44개 챕터)",
        "chapters_dir": ROOT / "book_02" / "02_chapters",
        "html_out": ROOT / "book_02" / "[박주현]역학 입문.html",
        "pdf_out": ROOT / "book_02" / "[박주현]역학 입문.pdf",
    },
]

BOX_CHARS = set("┌┐└┘─│├┤┬┴┼═║╔╗╚╝╠╣╦╩╬")


def is_preformatted_line(line: str) -> bool:
    if any(ch in BOX_CHARS for ch in line):
        return True
    if line.startswith("```"):
        return True
    # Multiple internal spaces (column-aligned ASCII table)
    if re.search(r"\S\s{3,}\S", line):
        return True
    return False


def md_to_html_faithful(md_text: str) -> tuple[str, str]:
    """MD 파일 내용을 누락 없이 그대로 HTML로 변환. (첫 제목, 본문 HTML) 반환."""
    lines = md_text.splitlines()
    title = ""
    out: list[str] = []
    in_code = False
    pre_buf: list[str] = []
    para_buf: list[str] = []

    def flush_pre() -> None:
        if pre_buf:
            out.append('<pre class="ascii-block">' + html.escape("\n".join(pre_buf)) + "</pre>")
            pre_buf.clear()

    def flush_para() -> None:
        if para_buf:
            body = "<br/>".join(html.escape(x) for x in para_buf)
            out.append(f"<p>{body}</p>")
            para_buf.clear()

    for ln in lines:
        stripped = ln.strip()

        if stripped.startswith("```"):
            flush_para()
            if in_code:
                flush_pre()
                in_code = False
            else:
                in_code = True
            continue

        if in_code:
            pre_buf.append(ln)
            continue

        if not stripped:
            flush_pre()
            flush_para()
            continue

        # Headings
        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            flush_pre()
            flush_para()
            level = len(m.group(1))
            htxt = m.group(2).strip()
            if not title:
                title = htxt
            tag = f"h{min(level + 1, 5)}"
            out.append(f"<{tag} class='md-h{level}'>{html.escape(htxt)}</{tag}>")
            continue

        # Horizontal rule
        if re.match(r"^[-=*]{3,}$", stripped):
            flush_pre()
            flush_para()
            out.append("<hr class='md-hr'/>")
            continue

        # ASCII table / box drawing
        if is_preformatted_line(ln):
            flush_para()
            pre_buf.append(ln)
            continue

        # Regular text line (preserve exact text)
        flush_pre()
        para_buf.append(ln)

    flush_pre()
    flush_para()
    return title, "\n".join(out)


def build_book_pdf(cfg: dict) -> None:
    md_files = sorted(cfg["chapters_dir"].glob("*.md"))
    toc_rows: list[str] = []
    sections: list[str] = []

    for idx, fp in enumerate(md_files, 1):
        raw_md = fp.read_text(encoding="utf-8")
        ch_title, body_html = md_to_html_faithful(raw_md)
        display_title = ch_title or fp.stem
        toc_rows.append(
            f"<tr><td class='tc'>{idx:02d}</td><td>{html.escape(display_title)}</td>"
            f"<td class='fname'>{html.escape(fp.name)}</td></tr>"
        )
        sections.append(
            f"""
            <section class="chapter">
              <div class="chapter-meta">{idx:02d} / {len(md_files)} · {html.escape(fp.name)}</div>
              {body_html}
            </section>
            """
        )

    doc_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<title>{html.escape(cfg['title'])}</title>
<style>
  @page {{
    size: A4;
    margin: 17mm 15mm 17mm 15mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Malgun Gothic", "맑은 고딕", sans-serif;
    color: #1e293b;
    font-size: 9.6pt;
    line-height: 1.65;
    margin: 0;
  }}
  .cover {{
    min-height: 235mm;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background: linear-gradient(145deg, #0f172a 0%, #1e293b 55%, #0f766e 100%);
    color: #ffffff;
    border-radius: 14px;
    padding: 46px 40px;
    page-break-after: always;
  }}
  .cover-eyebrow {{
    font-size: 9.5pt;
    letter-spacing: 1.6px;
    color: #99f6e4;
    font-weight: 700;
    margin-bottom: 14px;
  }}
  .cover h1 {{
    font-size: 26pt;
    margin: 0 0 14px 0;
    line-height: 1.3;
  }}
  .cover p {{
    font-size: 11pt;
    color: #e2e8f0;
    margin: 0;
  }}
  .cover-foot {{
    margin-top: 38px;
    font-size: 9pt;
    color: #cbd5e1;
    border-top: 1px solid rgba(255,255,255,0.22);
    padding-top: 14px;
  }}

  .toc-page {{ page-break-after: always; }}
  .toc-title {{
    font-size: 15pt;
    color: #0f172a;
    border-left: 4px solid #0f766e;
    padding-left: 10px;
    margin: 0 0 12px 0;
  }}
  table.toc {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.4pt;
  }}
  table.toc th, table.toc td {{
    border: 1px solid #cbd5e1;
    padding: 4px 7px;
  }}
  table.toc th {{
    background: #f1f5f9;
    text-align: left;
  }}
  .tc {{ text-align: center; width: 34px; font-weight: 700; color: #0f766e; }}
  .fname {{ color: #64748b; font-family: Consolas, monospace; font-size: 7.4pt; }}

  .chapter {{
    page-break-before: always;
  }}
  .chapter-meta {{
    font-size: 7.8pt;
    color: #64748b;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 3px;
    margin-bottom: 10px;
    font-family: Consolas, "Malgun Gothic", monospace;
  }}
  .md-h1 {{
    font-size: 14pt;
    color: #0f172a;
    background: #f1f5f9;
    border-left: 4px solid #1d4ed8;
    padding: 7px 11px;
    border-radius: 4px;
    margin: 0 0 12px 0;
    page-break-after: avoid;
  }}
  .md-h2 {{
    font-size: 11.5pt;
    color: #1e3a8a;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 3px;
    margin: 14px 0 8px 0;
    page-break-after: avoid;
  }}
  .md-h3, .md-h4 {{
    font-size: 10.2pt;
    color: #0f766e;
    margin: 11px 0 6px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 8px 0;
    word-break: keep-all;
  }}
  .md-hr {{
    border: 0;
    border-top: 1px dashed #cbd5e1;
    margin: 10px 0;
  }}
  pre.ascii-block {{
    font-family: "D2Coding", "GulimChe", "DotumChe", Consolas, monospace;
    font-size: 8.2pt;
    line-height: 1.4;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 10px;
    margin: 8px 0;
    white-space: pre-wrap;
    overflow-wrap: break-word;
    page-break-inside: avoid;
  }}
</style>
</head>
<body>
  <div class="cover">
    <div class="cover-eyebrow">SAJU ORIGINAL TEXT ARCHIVE · MARKDOWN TO PDF</div>
    <h1>{html.escape(cfg['title'])}</h1>
    <p>{html.escape(cfg['subtitle'])}</p>
    <div class="cover-foot">분할된 챕터별 Markdown(.md) 원문을 누락 없이 그대로 수록한 전자책 PDF입니다. (총 {len(md_files)}개 챕터)</div>
  </div>

  <div class="toc-page">
    <h2 class="toc-title">목차 (총 {len(md_files)}개 챕터)</h2>
    <table class="toc">
      <thead><tr><th class="tc">No</th><th>챕터 제목</th><th>원본 MD 파일</th></tr></thead>
      <tbody>{"".join(toc_rows)}</tbody>
    </table>
  </div>

  {"".join(sections)}
</body>
</html>
"""
    cfg["html_out"].write_text(doc_html, encoding="utf-8")
    cmd = [
        str(CHROME_EXE),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={cfg['pdf_out']}",
        cfg["html_out"].as_uri(),
    ]
    subprocess.run(cmd, check=True, timeout=90)
    print(f"[OK] {cfg['pdf_out']} ({cfg['pdf_out'].stat().st_size:,} bytes, {len(md_files)} chapters)")


def main() -> None:
    for cfg in BOOKS:
        build_book_pdf(cfg)


if __name__ == "__main__":
    main()
