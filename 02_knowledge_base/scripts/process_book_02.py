"""Book 2 ([박주현]역학 입문.txt / 초보자를 위한 역학 입문) 전처리 및 챕터별 MD 분할 스크립트."""
from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_SRC = ROOT / "raw" / "[박주현]역학 입문.txt"
BOOK_DIR = ROOT / "book_02"
RAW_DST = BOOK_DIR / "01_raw" / "[박주현]역학 입문.txt"
UTF8_OUT = BOOK_DIR / "book_02_utf8.txt"
CHAPTERS_DIR = BOOK_DIR / "02_chapters"
STRUCTURED_DIR = BOOK_DIR / "03_structured"


def sanitize_filename(title: str) -> str:
    s = title.replace("제목 :", "").replace("제목:", "").strip()
    s = s.replace("[역학 입문]", "").strip()
    s = re.sub(r"\[([^\]]+)\]", r"\1_", s)
    s = re.sub(r'[<>:"/\\|?*]', "", s)
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_.")
    return s[:70]


def clean_body(lines: list[str]) -> str:
    cleaned: list[str] = []
    blank_run = 0
    for ln in lines:
        # Remove BBS page marker like "nr 1-45" at line end
        ln = re.sub(r"nr\s+\d+-\d+\s*$", "", ln).rstrip()
        if not ln.strip():
            blank_run += 1
            if blank_run <= 1:
                cleaned.append("")
            continue
        blank_run = 0
        # Preserve ASCII box/table lines; normalize common 6-8 space paragraph indent
        stripped = ln.lstrip()
        if any(ch in ln for ch in ("┌", "┐", "└", "┘", "─", "│", "├", "┤", "┬", "┴", "┼")):
            cleaned.append(ln)
        elif re.match(r"^\s*-{5,}\s*$", ln):
            cleaned.append("---")
        else:
            cleaned.append(stripped)
    return "\n".join(cleaned).strip() + "\n"


def main() -> None:
    RAW_DST.parent.mkdir(parents=True, exist_ok=True)
    CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
    STRUCTURED_DIR.mkdir(parents=True, exist_ok=True)

    if not RAW_DST.exists():
        shutil.copy2(RAW_SRC, RAW_DST)

    text = RAW_SRC.read_bytes().decode("cp949")
    UTF8_OUT.write_text(text, encoding="utf-8")

    lines = text.splitlines()
    header_indices = [i for i, ln in enumerate(lines) if ln.strip().startswith("제목")]

    print(f"Found {len(header_indices)} sections.")
    for idx, start in enumerate(header_indices, 1):
        end = header_indices[idx] if idx < len(header_indices) else len(lines)
        raw_header = lines[start].strip()
        title = raw_header.replace("제목 :", "").replace("제목:", "").strip()
        fname = f"{idx:02d}_{sanitize_filename(raw_header)}.md"
        body = clean_body(lines[start + 1 : end])
        md_content = f"# {title}\n\n{body}"
        (CHAPTERS_DIR / fname).write_text(md_content, encoding="utf-8")
        print(f"  [{idx:02d}] {fname} ({len(md_content):,} chars)")


if __name__ == "__main__":
    main()
