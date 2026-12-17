#!/usr/bin/env python3
"""
Book text extraction, UTF-8 conversion, cleanup, TOC detection, and chapter splitting.

Never modifies files in 01_raw/.

Usage:
    # Step 1 & 2: Extract/convert to UTF-8, clean, and detect TOC
    python 02_knowledge_base/process_book.py --book-dir 02_knowledge_base/book_01 --mode analyze

    # Step 3: Split into 02_chapters/*.md after TOC confirmation
    python 02_knowledge_base/process_book.py --book-dir 02_knowledge_base/book_01 --mode split --level part
    python 02_knowledge_base/process_book.py --book-dir 02_knowledge_base/book_01 --mode split --level chapter
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


BOX_CHARS = set("┌┐└┘├┤┬┴┼─│━┃┏┓┗┛┠┨┯┷┿")

PAGE_NUM_PATTERNS = [
    re.compile(r"^\s*[-─=·•\[\(]?\s*\d{1,4}\s*[-─=·•\]\)]?\s*$"),
    re.compile(r"^\s*(?:page|p\.?)\s*\d{1,4}\s*$", re.IGNORECASE),
    re.compile(r"^\s*\d{1,4}\s*/\s*\d{1,4}\s*$"),
]

# Patterns for structural headings (applied on cleaned lines)
PART_HEADER_RE = re.compile(
    r"^(제\s*\d+\s*부|第\s*[一二三四五六七八九十\d]+\s*部)\s*(.*)$"
)
FRONT_BACK_RE = re.compile(
    r"^(?:▶\s*)?(들어가는\s*말|머리말|서문|나가는\s*말|맺음말|후기|부록)\s*$"
)
CHAPTER_NUM_RE = re.compile(r"^(\d{1,2})\.\s+(.+)$")
# Special case like "1 干合 - 男女의 結合" (number without dot, followed by wide blank gap in raw)
CHAPTER_NODOT_RE = re.compile(r"^(\d{1,2})\s+([가-힣一-龥A-Za-z].+)$")
SUBSECTION_PAREN_RE = re.compile(r"^\((\d{1,2})\)\s+(.+)$")


@dataclass
class TocEntry:
    index: int
    level: str  # "front", "part", "chapter", "back"
    title: str
    part_title: str
    line_start: int  # 1-based line number in cleaned_utf8.txt
    line_end: int = 0
    char_count: int = 0


def detect_and_decode(raw_bytes: bytes) -> Tuple[str, str]:
    """Auto-detect UTF-8 / CP949 / EUC-KR / UTF-16 and return (text, encoding)."""
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        return raw_bytes.decode("utf-8-sig"), "utf-8-sig"
    if raw_bytes.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw_bytes.decode("utf-16"), "utf-16"

    for enc in ("utf-8", "cp949", "euc-kr"):
        try:
            return raw_bytes.decode(enc), enc
        except UnicodeDecodeError:
            continue

    # Fallback with replacement if mixed bytes exist
    return raw_bytes.decode("cp949", errors="replace"), "cp949 (with replacement)"


def extract_raw_text(raw_dir: Path) -> Tuple[Path, str, str]:
    """Read the first .docx or .txt file in 01_raw/ without modifying it."""
    candidates = sorted(
        p for p in raw_dir.iterdir()
        if p.is_file() and p.suffix.lower() in {".txt", ".docx"}
    )
    if not candidates:
        raise FileNotFoundError(f"No .txt or .docx files found in {raw_dir}")

    src_path = candidates[0]
    if src_path.suffix.lower() == ".docx":
        try:
            import docx  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "python-docx is required to read .docx files. "
                "Install it with: pip install python-docx"
            ) from exc
        document = docx.Document(str(src_path))
        paragraphs = [p.text for p in document.paragraphs]
        return src_path, "\n".join(paragraphs), "docx (UTF-8)"

    raw_bytes = src_path.read_bytes()
    text, enc = detect_and_decode(raw_bytes)
    return src_path, text, enc


def is_box_or_table_line(line: str) -> bool:
    return any(ch in BOX_CHARS for ch in line) or "\t" in line


def is_page_number_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    return any(pat.match(stripped) for pat in PAGE_NUM_PATTERNS)


def clean_text(raw_text: str) -> Tuple[str, dict, set]:
    """
    Clean page numbers, form feeds, trailing spaces, and excessive blank lines.
    Preserves alignment inside ASCII box tables and tab-aligned saju charts.

    Returns:
        cleaned_text: str
        stats: dict with cleanup metrics
        wide_gap_lines: set of 1-based line numbers in cleaned_text that originally
                        had >= 4 consecutive blank lines after them (strong heading cue).
    """
    raw_lines = raw_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    # First pass: record which raw lines are followed by >= 4 blank lines
    raw_wide_gap = set()
    i = 0
    while i < len(raw_lines):
        if raw_lines[i].strip():
            j = i + 1
            while j < len(raw_lines) and not raw_lines[j].strip():
                j += 1
            if j - (i + 1) >= 4:
                raw_wide_gap.add(i)
            i = j
        else:
            i += 1

    cleaned_lines: List[str] = []
    wide_gap_cleaned_lines: set[int] = set()
    removed_page_nums = 0
    collapsed_blank_lines = 0
    collapsed_space_lines = 0
    consecutive_blanks = 0

    for idx, line in enumerate(raw_lines):
        # Remove form feed characters
        line = line.replace("\x0c", "")

        if is_page_number_line(line):
            removed_page_nums += 1
            continue

        if not line.strip():
            consecutive_blanks += 1
            if consecutive_blanks <= 1:
                cleaned_lines.append("")
            else:
                collapsed_blank_lines += 1
            continue

        consecutive_blanks = 0

        if is_box_or_table_line(line):
            out_line = line.rstrip()
        else:
            stripped = line.strip()
            collapsed = re.sub(r" {2,}", " ", stripped)
            if collapsed != stripped:
                collapsed_space_lines += 1
            out_line = collapsed

        cleaned_lines.append(out_line)
        if idx in raw_wide_gap:
            wide_gap_cleaned_lines.add(len(cleaned_lines))  # 1-based

    # Trim leading/trailing blank lines
    while cleaned_lines and not cleaned_lines[0]:
        cleaned_lines.pop(0)
        wide_gap_cleaned_lines = {n - 1 for n in wide_gap_cleaned_lines if n > 1}
    while cleaned_lines and not cleaned_lines[-1]:
        cleaned_lines.pop()

    stats = {
        "raw_lines": len(raw_lines),
        "cleaned_lines": len(cleaned_lines),
        "removed_page_number_lines": removed_page_nums,
        "collapsed_blank_lines": collapsed_blank_lines,
        "collapsed_multispace_lines": collapsed_space_lines,
    }
    return "\n".join(cleaned_lines) + "\n", stats, wide_gap_cleaned_lines


def detect_toc(cleaned_text: str, wide_gap_lines: set[int]) -> List[TocEntry]:
    """
    Detect hierarchical TOC entries (front matter, parts, chapters, back matter).
    Avoids false positives from the front cover mini-TOC.
    """
    lines = cleaned_text.splitlines()
    entries: List[TocEntry] = []
    current_part = ""
    in_body = False

    # Helper to check if a line is the body's "들어가는 말" (not cover)
    for idx, line in enumerate(lines, start=1):
        s = line.strip()
        if not s:
            continue

        # 1. Front/Back matter headings (require wide gap cue or explicit ▶ marker)
        m_fb = FRONT_BACK_RE.match(s)
        if m_fb and (s.startswith("▶") or idx in wide_gap_lines or (idx + 2 <= len(lines) and (idx + 2) in wide_gap_lines)):
            title = m_fb.group(1)
            # Avoid duplicate "들어가는 말" right before "▶ 들어가는 말"
            if title == "들어가는 말" and not s.startswith("▶"):
                continue
            level = "front" if title in {"들어가는 말", "머리말", "서문"} else "back"
            in_body = True
            current_part = title
            entries.append(TocEntry(
                index=len(entries) + 1,
                level=level,
                title=title,
                part_title=title,
                line_start=idx,
            ))
            continue

        # 2. Part headers (e.g. "第一部 명식작성법")
        m_part = PART_HEADER_RE.match(s)
        if m_part and len(s) < 40:
            # Skip front-cover TOC list (adjacent lines are also part headers)
            prev_nonblank = ""
            for k in range(idx - 2, max(-1, idx - 5), -1):
                if lines[k].strip():
                    prev_nonblank = lines[k].strip()
                    break
            next_nonblank = ""
            for k in range(idx, min(len(lines), idx + 3)):
                if lines[k].strip():
                    next_nonblank = lines[k].strip()
                    break
            if (
                (PART_HEADER_RE.match(prev_nonblank) and not prev_nonblank.startswith(m_part.group(1)))
                or (PART_HEADER_RE.match(next_nonblank) and not next_nonblank.startswith(m_part.group(1)))
            ):
                continue
            # Also skip if it's the bare repeated "第一部" line immediately after "第一部 명식작성법"
            if not m_part.group(2).strip():
                continue

            in_body = True
            part_label = f"{m_part.group(1)} {m_part.group(2).strip()}".strip()
            current_part = part_label
            entries.append(TocEntry(
                index=len(entries) + 1,
                level="part",
                title=part_label,
                part_title=part_label,
                line_start=idx,
            ))
            continue

        if not in_body:
            continue

        # 3. Chapter headers ("1. ...", "2. ...", or "1 干合..." with wide gap)
        if idx in wide_gap_lines and len(s) < 60:
            m_ch = CHAPTER_NUM_RE.match(s)
            if m_ch:
                entries.append(TocEntry(
                    index=len(entries) + 1,
                    level="chapter",
                    title=s,
                    part_title=current_part,
                    line_start=idx,
                ))
                continue
            m_nodot = CHAPTER_NODOT_RE.match(s)
            if m_nodot:
                normalized = f"{m_nodot.group(1)}. {m_nodot.group(2)}"
                entries.append(TocEntry(
                    index=len(entries) + 1,
                    level="chapter",
                    title=normalized,
                    part_title=current_part,
                    line_start=idx,
                ))
                continue

    # Compute line_end and char_count for each entry
    total_lines = len(lines)
    for i, entry in enumerate(entries):
        if i + 1 < len(entries):
            entry.line_end = entries[i + 1].line_start - 1
        else:
            entry.line_end = total_lines
        chunk = "\n".join(lines[entry.line_start - 1 : entry.line_end])
        entry.char_count = len(chunk)

    return entries


def sanitize_filename(name: str) -> str:
    name = re.sub(r"[\\/:*?\"<>|]", "", name)
    name = re.sub(r"\s+", "_", name.strip())
    return name[:60]


def split_to_markdown(
    cleaned_text: str,
    entries: List[TocEntry],
    out_dir: Path,
    level: str = "part",
) -> List[Path]:
    """
    Split cleaned_text into .md files in out_dir.
    level='part': splits by top-level (front, part, back).
    level='chapter': splits by leaf chapters (front, part intro if substantial or part without chapters, chapters, back).
    """
    lines = cleaned_text.splitlines()
    out_dir.mkdir(parents=True, exist_ok=True)

    if level == "part":
        selected = [e for e in entries if e.level in {"front", "part", "back"}]
        ranges = []
        for seq, entry in enumerate(selected):
            start_line = entry.line_start
            end_line = (
                selected[seq + 1].line_start - 1
                if seq + 1 < len(selected)
                else len(lines)
            )
            ranges.append((entry, start_line, end_line))
    elif level == "chapter":
        ranges = []
        pending_part_start: Optional[int] = None
        for i, e in enumerate(entries):
            if e.level == "part":
                has_child = (i + 1 < len(entries) and entries[i + 1].level == "chapter")
                if has_child:
                    # Attach this part's intro lines to its first child chapter
                    pending_part_start = e.line_start
                    continue
            start_line = pending_part_start if pending_part_start is not None else e.line_start
            pending_part_start = None
            end_line = entries[i + 1].line_start - 1 if i + 1 < len(entries) else len(lines)
            ranges.append((e, start_line, end_line))
    else:
        raise ValueError(f"Unsupported split level: {level}")

    created: List[Path] = []
    for seq, (entry, start_line, end_line) in enumerate(ranges, start=1):
        body = "\n".join(lines[start_line - 1 : end_line]).strip()
        if entry.level == "chapter":
            prefix = sanitize_filename(entry.part_title.split()[0])
            fname = f"{seq:02d}_{prefix}_{sanitize_filename(entry.title)}.md"
            md_content = f"# {entry.part_title} - {entry.title}\n\n{body}\n"
        else:
            fname = f"{seq:02d}_{sanitize_filename(entry.title)}.md"
            md_content = f"# {entry.title}\n\n{body}\n"

        out_path = out_dir / fname
        out_path.write_text(md_content, encoding="utf-8")
        created.append(out_path)

    return created


def main() -> int:
    parser = argparse.ArgumentParser(description="Process raw saju book text.")
    parser.add_argument(
        "--book-dir",
        type=Path,
        default=Path("02_knowledge_base/book_01"),
        help="Path to book directory containing 01_raw/ and 02_chapters/",
    )
    parser.add_argument(
        "--mode",
        choices=("analyze", "split"),
        default="analyze",
        help="'analyze' converts/cleans & extracts TOC; 'split' writes 02_chapters/*.md",
    )
    parser.add_argument(
        "--level",
        choices=("part", "chapter"),
        default="part",
        help="Split granularity when --mode split is used (default: part)",
    )
    args = parser.parse_args()

    book_dir: Path = args.book_dir
    raw_dir = book_dir / "01_raw"
    chapters_dir = book_dir / "02_chapters"
    cleaned_path = book_dir / "cleaned_utf8.txt"
    toc_path = book_dir / "toc.json"

    if args.mode == "analyze":
        src_path, raw_text, encoding = extract_raw_text(raw_dir)
        cleaned_text, stats, wide_gap_lines = clean_text(raw_text)
        cleaned_path.write_text(cleaned_text, encoding="utf-8")

        entries = detect_toc(cleaned_text, wide_gap_lines)
        toc_data = {
            "source_file": str(src_path),
            "detected_encoding": encoding,
            "cleanup_stats": stats,
            "toc": [asdict(e) for e in entries],
        }
        toc_path.write_text(
            json.dumps(toc_data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        print(f"Source: {src_path.name}")
        print(f"Detected Encoding: {encoding} -> Saved UTF-8 to {cleaned_path}")
        print(f"Cleanup Stats: {json.dumps(stats, ensure_ascii=False)}")
        print(f"TOC saved to: {toc_path}")
        print("\n=== DETECTED TOC ===")
        for e in entries:
            indent = "  " if e.level == "chapter" else ""
            print(
                f"{e.index:02d}. [{e.level:7s}] {indent}{e.title} "
                f"(L{e.line_start}~L{e.line_end}, ~{e.char_count:,} chars)"
            )
        return 0

    if args.mode == "split":
        if not cleaned_path.exists() or not toc_path.exists():
            print("Error: Run --mode analyze first.", file=sys.stderr)
            return 1
        cleaned_text = cleaned_path.read_text(encoding="utf-8")
        toc_data = json.loads(toc_path.read_text(encoding="utf-8"))
        entries = [TocEntry(**item) for item in toc_data["toc"]]
        created = split_to_markdown(cleaned_text, entries, chapters_dir, level=args.level)
        print(f"Created {len(created)} markdown files in {chapters_dir}:")
        for p in created:
            print(f"  - {p.name}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
