"""12권([박영창]자평진전(子平眞詮).txt) 전처리, 챕터별 MD 분할 및 가독성 강화 PDF 생성."""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_SRC = ROOT / "raw" / "[박영창]자평진전(子平眞詮).txt"
BDIR = ROOT / "book_12"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_books_03_to_06 import build_readable_pdf, reflow_korean_lines, sanitize_filename  # noqa: E402


def main() -> None:
    raw_dst = BDIR / "01_raw" / "[박영창]자평진전(子平眞詮).txt"
    ch_dir = BDIR / "02_chapters"
    st_dir = BDIR / "03_structured"
    raw_dst.parent.mkdir(parents=True, exist_ok=True)
    ch_dir.mkdir(parents=True, exist_ok=True)
    st_dir.mkdir(parents=True, exist_ok=True)
    if not raw_dst.exists():
        shutil.copy2(RAW_SRC, raw_dst)

    text = RAW_SRC.read_bytes().decode("cp949", errors="replace")
    (BDIR / "book_12_utf8.txt").write_text(text, encoding="utf-8")
    lines = text.splitlines()

    splits: list[tuple[int, str]] = [(0, "역자 서문 및 일러두기 (자평진전 핵심 독법)")]
    for i, ln in enumerate(lines):
        s = ln.strip()
        if re.match(r"^제\s*\d+\s*장[\.\s]", s) and len(s) <= 55:
            splits.append((i, s))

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

    html_out = BDIR / "[박영창]자평진전(子平眞詮).html"
    pdf_out = BDIR / "[박영창]자평진전(子平眞詮).pdf"
    build_readable_pdf(
        "[박영창]자평진전(子平眞詮)",
        "제12권 · 심효첨 원저 · 서락오 평주 · 박영창 역주 (정통 월령 격국·상신론 고전)",
        md_files,
        html_out,
        pdf_out,
    )
    print(f"[OK] book_12 | {len(md_files)} MD chapters | PDF: {pdf_out.name} ({pdf_out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
