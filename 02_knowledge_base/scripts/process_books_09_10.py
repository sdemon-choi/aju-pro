"""9권(녹현사주.docx) 및 10권(녹현실례.docx) 전처리, MD 분할 및 가독성 강화 PDF 생성."""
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
from process_books_03_to_06 import build_readable_pdf, reflow_korean_lines, sanitize_filename  # noqa: E402

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def read_docx_paragraphs(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    return ["".join(t.text or "" for t in p.findall(".//w:t", NS)).rstrip() for p in root.findall(".//w:p", NS)]


def split_book_09(paras: list[str]) -> list[tuple[int, str]]:
    """녹현사주: 녹현방정식 이론 + 격국 공식 + 실전 Q&A (약 400문단 단위 청크)."""
    splits: list[tuple[int, str]] = [(0, "제1부 녹현방정식 - 인간역학·사회역학 용신론")]
    qa_start = None
    for i, ln in enumerate(paras):
        s = ln.strip()
        if s.startswith("1. 관인 상생격"):
            splits.append((i, "제2부 녹현 격국·용신 공식"))
        elif qa_start is None and s.startswith("[질문]"):
            qa_start = i
            splits.append((i, "제3부 실전 상담 Q&A 사례 (1)"))
            break
    if qa_start is not None:
        # Add a midpoint split in Q&A if long
        q_indices = [i for i in range(qa_start + 350, len(paras)) if paras[i].strip().startswith("[질문]")]
        last = qa_start
        part_no = 2
        for qi in q_indices:
            if qi - last >= 450:
                splits.append((qi, f"제3부 실전 상담 Q&A 사례 ({part_no})"))
                last = qi
                part_no += 1
    return splits


def split_book_10(paras: list[str]) -> list[tuple[int, str]]:
    """녹현실례: 실전 Q&A 상담 사례집을 약 450문단 단위로 깔끔히 분할 (사례 경계 존중)."""
    splits: list[tuple[int, str]] = [(0, "녹현실례 임상 사례집 (1)")]
    boundaries = [
        i for i, ln in enumerate(paras)
        if i > 100 and re.match(r"^(#\d+|\[질문\]|\[문의\]|\[재질문)", ln.strip())
    ]
    last = 0
    part_no = 2
    for bi in boundaries:
        if bi - last >= 450:
            splits.append((bi, f"녹현실례 임상 사례집 ({part_no})"))
            last = bi
            part_no += 1
    return splits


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
        body = reflow_korean_lines(paras[start:end])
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
        "book_09",
        "녹현사주.docx",
        "녹현사주",
        "제9권 · 녹현 이세진 선생의 녹현방정식 (인간역학·사회역학 용신론 & 실전 Q&A)",
        split_book_09,
    )
    process_one(
        "book_10",
        "녹현실례.docx",
        "녹현실례",
        "제10권 · 녹현 이세진 선생의 실전 사주 상담 임상 사례집 (궁합·진로·관운·결혼·대운)",
        split_book_10,
    )


if __name__ == "__main__":
    main()
