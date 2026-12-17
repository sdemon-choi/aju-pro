"""7권(알기쉬운 용신분석.docx) 및 8권(왕초보사주학-입문편.docx) 전처리, MD 분할 및 가독성 강화 PDF 생성."""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "raw"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_books_03_to_06 import build_readable_pdf, sanitize_filename  # noqa: E402

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def read_docx_paragraphs(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    return ["".join(t.text or "" for t in p.findall(".//w:t", NS)).rstrip() for p in root.findall(".//w:p", NS)]


def clean_docx_chunk(paras: list[str]) -> str:
    out: list[str] = []
    blank = 0
    for p in paras:
        s = p.strip()
        if not s:
            blank += 1
            if blank <= 1 and out:
                out.append("")
            continue
        blank = 0
        out.append(s)
    return "\n\n".join(x for x in out if x != "").strip() + "\n"


def split_book_07(paras: list[str]) -> list[tuple[int, str]]:
    """알기쉬운 용신분석: 제1부(1~7) · 제2부(1~3) · 제3부(1~3) · 제4부(1~5) · 제5부(1~4)."""
    splits: list[tuple[int, str]] = [(0, "들어가는 말 (서문)")]
    cur_part = ""
    for i, ln in enumerate(paras):
        if i < 45:
            continue
        s = ln.strip()
        if re.match(r"^第\s*[一二三四五]\s*部$", s):
            cur_part = s.replace(" ", "")
            nxt = next((paras[k].strip() for k in range(i + 1, min(i + 5, len(paras))) if paras[k].strip()), "")
            splits.append((i, f"{cur_part} {nxt}".strip()))
        elif re.match(r"^[1-7]\.\s*[가-힣一-龥]", s) and len(s) <= 32:
            # Avoid sub-items inside 제3부 실전 사례 (P2500~P3127)
            if cur_part == "第三部" and 2500 <= i <= 3125:
                continue
            prefix = f"{cur_part} " if cur_part else ""
            splits.append((i, f"{prefix}{s}"))
    # Merge tiny consecutive splits (< 12 paragraphs)
    merged: list[tuple[int, str]] = []
    for pos, title in splits:
        if merged and (pos - merged[-1][0]) < 12:
            merged[-1] = (merged[-1][0], f"{merged[-1][1]} - {title}")
        else:
            merged.append((pos, title))
    return merged


def split_book_08(paras: list[str]) -> list[tuple[int, str]]:
    """왕초보사주학-입문편: '...번째 이야기 - ...' 또는 강의 구분 기준 분할."""
    splits: list[tuple[int, str]] = [(0, "첫번째 이야기 - 음양론 입문")]
    for i, ln in enumerate(paras):
        if i < 30:
            continue
        s = ln.strip()
        if len(s) <= 45 and re.search(r"(번째\s*이야기|제\s*\d+\s*[강장부]|^\d+\.\s*[가-힣一-龥])", s):
            if "번째" in s or re.match(r"^제\s*\d+\s*[강장부]", s):
                splits.append((i, s))
    merged: list[tuple[int, str]] = []
    for pos, title in splits:
        if merged and (pos - merged[-1][0]) < 15:
            continue
        merged.append((pos, title))
    return merged


def process_one(code: str, raw_name: str, pdf_title: str, subtitle: str, splitter) -> None:
    src = RAW_DIR / raw_name
    bdir = ROOT / code
    raw_dst = bdir / "01_raw" / raw_name
    ch_dir = bdir / "02_chapters"
    st_dir = bdir / "03_structured"
    raw_dst.parent.mkdir(parents=True, exist_ok=True)
    ch_dir.mkdir(parents=True, exist_ok=True)
    st_dir.mkdir(parents=True, exist_ok=True)
    if not raw_dst.exists():
        shutil.copy2(src, raw_dst)

    paras = read_docx_paragraphs(src)
    (bdir / f"{code}_utf8.txt").write_text("\n".join(paras), encoding="utf-8")

    splits = splitter(paras)
    for old in ch_dir.glob("*.md"):
        old.unlink()

    md_files: list[Path] = []
    for idx, (start, ch_title) in enumerate(splits, 1):
        end = splits[idx][0] if idx < len(splits) else len(paras)
        body = clean_docx_chunk(paras[start:end])
        fname = f"{idx:02d}_{sanitize_filename(ch_title)}.md"
        fp = ch_dir / fname
        fp.write_text(f"# {ch_title}\n\n{body}", encoding="utf-8")
        md_files.append(fp)

    html_out = bdir / f"{pdf_title}.html"
    pdf_out = bdir / f"{pdf_title}.pdf"
    build_readable_pdf(pdf_title, subtitle, md_files, html_out, pdf_out)
    print(f"[OK] {code} | {len(md_files):2d} MD chapters | PDF: {pdf_out.name} ({pdf_out.stat().st_size:,} bytes)")


def main() -> None:
    process_one(
        "book_07",
        "알기쉬운 용신분석.docx",
        "[박주현]알기쉬운 용신분석",
        "제7권 · 제4권 알기쉬운 사주시스템 (용신분석 · 21대 용신격 · 실전 대입 · 고전격국론)",
        split_book_07,
    )
    process_one(
        "book_08",
        "왕초보사주학-입문편.docx",
        "[박주현]왕초보사주학-입문편",
        "제8권 · 왕초보사주학 입문편 (음양오행·간지·십성·명리 기초 강의)",
        split_book_08,
    )


if __name__ == "__main__":
    main()
