"""11권(명리신론-홍정.docx) 전처리, 챕터별 MD 분할 및 가독성 강화 PDF 생성."""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_SRC = ROOT / "raw" / "명리신론-홍정.docx"
BDIR = ROOT / "book_11"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_books_03_to_06 import build_readable_pdf, reflow_korean_lines, sanitize_filename  # noqa: E402

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def read_docx_paragraphs(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    return ["".join(t.text or "" for t in p.findall(".//w:t", NS)).rstrip() for p in root.findall(".//w:p", NS)]


def main() -> None:
    raw_dst = BDIR / "01_raw" / "명리신론-홍정.docx"
    ch_dir = BDIR / "02_chapters"
    st_dir = BDIR / "03_structured"
    raw_dst.parent.mkdir(parents=True, exist_ok=True)
    ch_dir.mkdir(parents=True, exist_ok=True)
    st_dir.mkdir(parents=True, exist_ok=True)
    if not raw_dst.exists():
        shutil.copy2(RAW_SRC, raw_dst)

    paras = read_docx_paragraphs(RAW_SRC)
    (BDIR / "book_11_utf8.txt").write_text("\n".join(paras), encoding="utf-8")

    # Detect exact body chapter boundaries (after TOC P348)
    splits: list[tuple[int, str]] = [(0, "목차")]
    part_names = {
        348: "제1부",
        1233: "제2부",
        3416: "제3부",
        4856: "제4부",
    }
    cur_part = "제1부"
    for i in range(340, len(paras)):
        if i >= 4856:
            cur_part = "제4부"
        elif i >= 3416:
            cur_part = "제3부"
        elif i >= 1233:
            cur_part = "제2부"
        s = paras[i].strip()
        if len(s) <= 45 and re.match(r"^(제\s*\d+\s*부|제\s*\d+\s*장)", s):
            if s.startswith("제 4 부"):
                splits.append((i, s))
            elif s.startswith("제") and "장" in s:
                nxt = next((paras[k].strip() for k in range(i + 1, min(i + 4, len(paras))) if paras[k].strip()), "")
                title = f"{cur_part} {s}" if len(s) >= 6 else f"{cur_part} {s} {nxt[:28]}".strip()
                splits.append((i, title))

    for old in ch_dir.glob("*.md"):
        old.unlink()

    md_files: list[Path] = []
    for idx, (start, ch_title) in enumerate(splits, 1):
        end = splits[idx][0] if idx < len(splits) else len(paras)
        body = reflow_korean_lines(paras[start:end]) if idx > 1 else "\n".join(p.strip() for p in paras[start:end] if p.strip()) + "\n"
        fname = f"{idx:02d}_{sanitize_filename(ch_title)}.md"
        fp = ch_dir / fname
        fp.write_text(f"# {ch_title}\n\n{body}", encoding="utf-8")
        md_files.append(fp)

    html_out = BDIR / "명리신론-홍정.html"
    pdf_out = BDIR / "명리신론-홍정.pdf"
    build_readable_pdf(
        "명리신론-홍정",
        "제11권 · 사주기초론 · 33대 신살론 · 격용론 · 사주원리론 · 실전 간명론",
        md_files,
        html_out,
        pdf_out,
    )
    print(f"[OK] book_11 | {len(md_files)} MD chapters | PDF: {pdf_out.name} ({pdf_out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
