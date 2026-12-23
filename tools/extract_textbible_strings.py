#!/usr/bin/env python3
"""Extract candidate UTF-16LE text strings from a P3D resource (read-only)."""

from __future__ import annotations

import argparse
import csv
import json
import sys
import unicodedata
from pathlib import Path


def is_text_unit(value: int) -> bool:
    if value in (0x0009, 0x000A, 0x000D):
        return True
    if value < 0x0020 or 0xD800 <= value <= 0xDFFF or value == 0xFFFF:
        return False
    # These TextBible assets use Western European text. Restrict candidates
    # to Basic Latin, Latin-1, Latin Extended, and common punctuation so
    # arbitrary binary words are not misreported as CJK-looking text.
    if value > 0x024F and not (0x2000 <= value <= 0x206F):
        return False
    category = unicodedata.category(chr(value))
    return category[0] in {"L", "N", "P", "S", "Z", "M"}


def extract(data: bytes, min_length: int = 2) -> list[dict[str, object]]:
    found: list[dict[str, object]] = []
    i = 0
    limit = len(data) - 1
    while i < limit:
        # UTF-16LE strings are expected at even byte offsets in these assets.
        if i & 1:
            i += 1
            continue
        start = i
        chars: list[str] = []
        while i + 1 < len(data):
            unit = data[i] | (data[i + 1] << 8)
            if unit == 0 or not is_text_unit(unit):
                break
            chars.append(chr(unit))
            i += 2
        if len(chars) >= min_length and i + 1 < len(data) and data[i:i + 2] == b"\0\0":
            found.append({
                "offset": start,
                "length_chars": len(chars),
                "text": "".join(chars),
            })
            i += 2
        else:
            i = start + 2
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="P3D/TextBible file")
    parser.add_argument("--min-length", type=int, default=2)
    parser.add_argument("--format", choices=("csv", "json"), default="csv")
    parser.add_argument("--output", type=Path, help="Output file; defaults to stdout")
    args = parser.parse_args()
    if args.min_length < 1:
        parser.error("--min-length must be at least 1")

    records = extract(args.input.read_bytes(), args.min_length)
    stream = args.output.open("w", encoding="utf-8", newline="") if args.output else sys.stdout
    try:
        if args.format == "json":
            json.dump(records, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        else:
            writer = csv.DictWriter(stream, fieldnames=("offset", "length_chars", "text"))
            writer.writeheader()
            writer.writerows(records)
    finally:
        if args.output:
            stream.close()
    print(f"Extracted {len(records)} candidate strings from {args.input}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
