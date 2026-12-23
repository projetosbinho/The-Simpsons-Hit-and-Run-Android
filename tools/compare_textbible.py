#!/usr/bin/env python3
"""Compare candidate UTF-16LE strings between two P3D TextBible resources.

This is a read-only research tool. It does not modify either game asset and
does not assume that candidate-string ordinal is a permanent TextBible key.
"""

from __future__ import annotations

import argparse
import csv
import json
import struct
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

P3D_MAGIC = b"P3D\xff"
TEXTBIBLE_ROOT_ID = 0x0001800D


@dataclass
class Chunk:
    language: str
    path: str
    offset: int
    size: int
    strings: list[dict[str, object]]


def is_text_unit(value: int) -> bool:
    if value in (0x0009, 0x000A, 0x000D):
        return True
    if value < 0x0020 or 0xD800 <= value <= 0xDFFF or value == 0xFFFF:
        return False
    if value > 0x024F and not (0x2000 <= value <= 0x206F):
        return False
    return unicodedata.category(chr(value))[0] in {"L", "N", "P", "S", "Z", "M"}


def scan_utf16le(data: bytes, min_length: int = 2) -> list[dict[str, object]]:
    found: list[dict[str, object]] = []
    i = 0
    while i + 1 < len(data):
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
        if (
            len(chars) >= min_length
            and i + 1 < len(data)
            and data[i : i + 2] == b"\0\0"
        ):
            found.append(
                {
                    "offset": start,
                    "length_chars": len(chars),
                    "text": "".join(chars),
                }
            )
            i += 2
        else:
            i = start + 2
    return found


def read_textbible(path: Path, min_length: int = 2) -> list[Chunk]:
    data = path.read_bytes()
    if len(data) < 42 or data[:4] != P3D_MAGIC:
        raise ValueError(f"{path}: invalid P3D magic or truncated file")

    declared_size = struct.unpack_from("<I", data, 8)[0]
    if declared_size != len(data):
        raise ValueError(
            f"{path}: header declares {declared_size} bytes, found {len(data)}"
        )

    root_id, root_size, root_total = struct.unpack_from("<III", data, 12)
    if root_id != TEXTBIBLE_ROOT_ID:
        raise ValueError(f"{path}: unexpected root chunk ID 0x{root_id:08x}")
    if root_size < 12 or 12 + root_total != len(data):
        raise ValueError(f"{path}: inconsistent root chunk sizes")

    chunks: list[Chunk] = []
    offset = 12 + root_size
    end = 12 + root_total
    while offset < end:
        if offset + 12 > end:
            raise ValueError(f"{path}: truncated child chunk header at 0x{offset:x}")
        chunk_id, chunk_size, chunk_total = struct.unpack_from("<III", data, offset)
        if chunk_id != 0x0001800E:
            raise ValueError(f"{path}: unexpected language chunk ID 0x{chunk_id:08x}")
        if chunk_size < 12 or chunk_total != chunk_size or offset + chunk_size > end:
            raise ValueError(f"{path}: invalid child chunk size at 0x{offset:x}")
        raw = data[offset : offset + chunk_size]
        name_length = raw[12]
        name_end = 13 + name_length
        if name_end >= len(raw):
            raise ValueError(f"{path}: invalid TextBible chunk name at 0x{offset:x}")
        name = raw[13:name_end].rstrip(b"\0").decode("ascii", errors="replace")
        language = chr(raw[name_end])
        chunks.append(
            Chunk(
                language=language,
                path=name,
                offset=offset,
                size=chunk_size,
                strings=scan_utf16le(raw, min_length),
            )
        )
        offset += chunk_size

    if offset != end:
        raise ValueError(f"{path}: child chunks do not end at the declared boundary")
    return chunks


def select_chunk(chunks: list[Chunk], language: str, path: Path) -> Chunk:
    matches = [chunk for chunk in chunks if chunk.language.upper() == language.upper()]
    if len(matches) != 1:
        available = ", ".join(chunk.language for chunk in chunks)
        raise ValueError(
            f"{path}: expected one language {language!r}, found {len(matches)}; "
            f"available: {available}"
        )
    return matches[0]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="Target P3D, e.g. Android TextBible")
    parser.add_argument("source", type=Path, help="Reference P3D, e.g. localized PC TextBible")
    parser.add_argument("--target-language", default="E")
    parser.add_argument("--source-language", default="E")
    parser.add_argument("--min-length", type=int, default=2)
    parser.add_argument("--format", choices=("csv", "json"), default="csv")
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--allow-count-mismatch",
        action="store_true",
        help="Compare only the shared ordinal range when candidate counts differ",
    )
    args = parser.parse_args()

    if len(args.target_language) != 1 or len(args.source_language) != 1:
        parser.error("language IDs must be one character")
    if args.min_length < 1:
        parser.error("--min-length must be at least 1")

    target_chunks = read_textbible(args.target, args.min_length)
    source_chunks = read_textbible(args.source, args.min_length)
    target = select_chunk(target_chunks, args.target_language, args.target)
    source = select_chunk(source_chunks, args.source_language, args.source)

    if len(target.strings) != len(source.strings) and not args.allow_count_mismatch:
        raise SystemExit(
            f"candidate count mismatch: target={len(target.strings)}, "
            f"source={len(source.strings)}; use --allow-count-mismatch only "
            "for exploratory comparison"
        )

    count = min(len(target.strings), len(source.strings))
    rows = []
    for index in range(count):
        left = target.strings[index]
        right = source.strings[index]
        rows.append(
            {
                "ordinal": index,
                "target_language": target.language,
                "target_offset": left["offset"],
                "target_text": left["text"],
                "source_language": source.language,
                "source_offset": right["offset"],
                "source_text": right["text"],
                "same_text": left["text"] == right["text"],
            }
        )

    stream = (
        args.output.open("w", encoding="utf-8", newline="")
        if args.output
        else sys.stdout
    )
    try:
        if args.format == "json":
            json.dump(rows, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        else:
            writer = csv.DictWriter(
                stream,
                fieldnames=(
                    "ordinal",
                    "target_language",
                    "target_offset",
                    "target_text",
                    "source_language",
                    "source_offset",
                    "source_text",
                    "same_text",
                ),
            )
            writer.writeheader()
            writer.writerows(rows)
    finally:
        if args.output:
            stream.close()

    same = sum(bool(row["same_text"]) for row in rows)
    print(
        f"Compared {count} candidate pairs; {same} identical, {count - same} different. "
        "Ordinal alignment is heuristic and must be validated before patching.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
