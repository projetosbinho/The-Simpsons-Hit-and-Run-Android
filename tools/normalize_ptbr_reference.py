#!/usr/bin/env python3
"""Suggest reversible PT-BR character repairs in a TextBible comparison CSV.

This tool only writes a new review CSV. It never edits P3D files or applies
translation changes to game assets.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def normalize_legacy_ptbr(text: str) -> str:
    """Repair the known legacy substitutions found in the PC PT-BR TextBible."""
    replacements = {
        "ä": "ã",
        "Ä": "Ã",
        "ñ": "ô",
        "Ñ": "Ô",
        "ü": "â",
        "Ü": "Â",
        "ö": "õ",
        "Ö": "Õ",
    }
    result: list[str] = []
    for index, char in enumerate(text):
        if char == "ß":
            before = text[index - 1] if index else ""
            after = text[index + 1] if index + 1 < len(text) else ""
            uppercase = before.isupper() or after.isupper()
            result.append("Ç" if uppercase else "ç")
        else:
            result.append(replacements.get(char, char))
    return "".join(result)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV from compare_textbible.py")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--source-column",
        default="source_text",
        help="Column containing the Portuguese reference (default: source_text)",
    )
    args = parser.parse_args()

    with args.input.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or args.source_column not in reader.fieldnames:
            raise SystemExit(
                f"input CSV must contain column {args.source_column!r}"
            )
        original_fields = list(reader.fieldnames)
        rows = list(reader)

    output_fields = original_fields + [
        "suggested_ptbr",
        "legacy_characters_repaired",
        "editorial_review_required",
    ]
    repaired_count = 0
    with args.output.open("w", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=output_fields)
        writer.writeheader()
        for row in rows:
            original = row[args.source_column]
            suggestion = normalize_legacy_ptbr(original)
            changed = suggestion != original
            repaired_count += int(changed)
            row["suggested_ptbr"] = suggestion
            row["legacy_characters_repaired"] = changed
            # Even a character-level repair needs contextual editorial review.
            row["editorial_review_required"] = changed
            writer.writerow(row)

    print(
        f"Wrote {len(rows)} rows to {args.output}; "
        f"{repaired_count} rows received a character-level suggestion. "
        "Review every suggestion before using it in a game asset.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
