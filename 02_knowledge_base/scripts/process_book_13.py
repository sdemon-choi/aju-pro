"""13권([백영관]사주정설.txt) 전처리, 챕터별 MD 분할 및 가독성 강화 PDF 생성."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_SRC = ROOT / "raw" / "[백영관]사주정설.txt"
BDIR = ROOT / "book_13"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_books_03_to_06 import build_readable_pdf, reflow_korean_lines, sanitize_filename  # noqa: E402

# Exact 0-based start lines verified from body
SPLITS: list[tuple[int, str]] = [
    (0, "목차 및 서문"),
    (242, "제1편 제1장 서론"),
    (468, "제1편 제2장 사주를 정하는 법"),
    (783, "제1편 제3장 오행"),
    (847, "제1편 제4장 제합 및 제살"),
    (1324, "제2편 제1장 육신 및 십이운성"),
    (2065, "제2편 제2장 용신 및 격국"),
    (3066, "제2편 제3장 간명비법"),
    (3614, "제3편 제1장 육친"),
    (4374, "제3편 제2장 빈부"),
    (4602, "제3편 제3장 관록"),
    (4784, "제3편 제4장 직업 및 출신"),
    (5048, "제3편 제5장 수요 및 질병"),
    (5282, "제3편 제6장 성격"),
    (5477, "제3편 제7장 여자의 운명"),
    (5821, "제3편 제8장 행운 및 기타"),
    (6052, "제3편 제9장 실제감정"),
]


def main() -> None:
    raw_dst = BDIR / "01_raw" / "[백영관]사주정설.txt"
    ch_dir = BDIR / "02_chapters"
    st_dir = BDIR / "03_structured"
    raw_dst.parent.mkdir(parents=True, exist_ok=True)
    ch_dir.mkdir(parents=True, exist_ok=True)
    st_dir.mkdir(parents=True, exist_ok=True)
    if not raw_dst.exists():
        shutil.copy2(RAW_SRC, raw_dst)

    text = RAW_SRC.read_bytes().decode("cp949")
    (BDIR / "book_13_utf8.txt").write_text(text, encoding="utf-8")
    lines = text.splitlines()

    for old in ch_dir.glob("*.md"):
        old.unlink()

    md_files: list[Path] = []
    for idx, (start, ch_title) in enumerate(SPLITS, 1):
        end = SPLITS[idx][0] if idx < len(SPLITS) else len(lines)
        body = reflow_korean_lines(lines[start:end]) if idx > 1 else "\n".join(l.strip() for l in lines[start:end] if l.strip()) + "\n"
        fname = f"{idx:02d}_{sanitize_filename(ch_title)}.md"
        fp = ch_dir / fname
        fp.write_text(f"# {ch_title}\n\n{body}", encoding="utf-8")
        md_files.append(fp)

    html_out = BDIR / "[백영관]사주정설.html"
    pdf_out = BDIR / "[백영관]사주정설.pdf"
    build_readable_pdf(
        "[백영관]사주정설",
        "제13권 · 백영관 저 · 명문당 (한국 사주명리학 3대 명저 — 입문·원리·간명비법·응용·실제감정)",
        md_files,
        html_out,
        pdf_out,
    )
    print(f"[OK] book_13 | {len(md_files)} MD chapters | PDF: {pdf_out.name} ({pdf_out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
