#!/usr/bin/env python3
"""
Merge per-chapter structured JSON files in <book_dir>/03_structured/*.json
into a single <book_dir>/<book_id>_merged.json file with unique card IDs
and preserved chapter/source metadata.

Usage:
    python 02_knowledge_base/merge_cards.py --book-dir 02_knowledge_base/book_01 --prefix book01
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def merge_book(book_dir: Path, prefix: str) -> Path:
    structured_dir = book_dir / "03_structured"
    json_files = sorted(structured_dir.glob("*.json"))
    if not json_files:
        raise FileNotFoundError(f"No JSON files found in {structured_dir}")

    merged_cards = []
    source_book = ""
    cat_counts: Counter[str] = Counter()
    keys_by_cat: dict[str, list[str]] = defaultdict(list)
    seen_keys_by_cat: dict[str, set[str]] = defaultdict(set)
    all_target_keys: list[str] = []
    seen_all_keys: set[str] = set()

    seq = 0
    for jf in json_files:
        data = json.loads(jf.read_text(encoding="utf-8"))
        meta = data.get("book_meta", {})
        if not source_book:
            source_book = meta.get("source_book", "")
        chapter = meta.get("chapter", jf.stem)

        for card in data.get("cards", []):
            seq += 1
            card_id = f"{prefix}_{seq:03d}"
            merged_card = {
                "id": card_id,
                "source_book": meta.get("source_book", source_book),
                "source_file": jf.name,
                "chapter": chapter,
                "category": card["category"],
                "target_key": card["target_key"],
                "condition": card["condition"],
                "domains": card["domains"],
                "core_meaning": card["core_meaning"],
                "strengths": card["strengths"],
                "cautions": card["cautions"],
                "modern_advice": card["modern_advice"],
            }
            merged_cards.append(merged_card)

            cat = card["category"]
            tk = card["target_key"]
            cat_counts[cat] += 1
            if tk not in seen_keys_by_cat[cat]:
                seen_keys_by_cat[cat].add(tk)
                keys_by_cat[cat].append(tk)
            if tk not in seen_all_keys:
                seen_all_keys.add(tk)
                all_target_keys.append(tk)

    out_path = book_dir / f"{book_dir.name}_merged.json"
    output = {
        "book_meta": {
            "book_id": book_dir.name,
            "source_book": source_book,
            "total_chapters": len(json_files),
            "total_cards": len(merged_cards),
            "category_counts": dict(cat_counts),
        },
        "cards": merged_cards,
    }
    out_path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Merged {len(json_files)} files -> {out_path}")
    print(f"Total cards: {len(merged_cards)} (IDs: {prefix}_001 ~ {prefix}_{len(merged_cards):03d})")
    print("\n=== CATEGORY COUNTS ===")
    for cat, cnt in sorted(cat_counts.items(), key=lambda x: (-x[1], x[0])):
        print(f"  {cat}: {cnt}")

    print(f"\n=== UNIQUE TARGET_KEYS ({len(all_target_keys)} total) ===")
    for cat in sorted(keys_by_cat.keys()):
        print(f"  [{cat}] ({len(keys_by_cat[cat])}): {', '.join(keys_by_cat[cat])}")

    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Merge structured chapter JSONs.")
    parser.add_argument(
        "--book-dir",
        type=Path,
        default=Path("02_knowledge_base/book_01"),
    )
    parser.add_argument(
        "--prefix",
        type=str,
        default="book01",
    )
    args = parser.parse_args()
    merge_book(args.book_dir, args.prefix)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
