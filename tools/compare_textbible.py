#!/usr/bin/env python3
"""Compare Scrooby TextBible languages by their real hash keys (read-only)."""

from __future__ import annotations

import argparse
import csv
import json
import struct
import sys
from pathlib import Path

P3D_MAGIC = b"P3D\xff"
TEXTBIBLE_ROOT_ID = 0x0001800D
TEXTBIBLE_LANGUAGE_ID = 0x0001800E


def read_textbible(path: Path) -> dict[str, dict[str, object]]:
    data = path.read_bytes()
    if len(data) < 42 or data[:4] != P3D_MAGIC:
        raise ValueError(f"{path}: invalid P3D magic or truncated file")

    declared_size = struct.unpack_from("<I", data, 8)[0]
    if declared_size != len(data):
        raise ValueError(
            f"{path}: header declares {declared_size} bytes, found {len(data)}"
        )

    root_id, root_size, root_total = struct.unpack_from("<III", data, 12)
    if root_id != TEXTBIBLE_ROOT_ID or root_size < 12:
        raise ValueError(f"{path}: unexpected TextBible root chunk")
    if 12 + root_total != len(data):
        raise ValueError(f"{path}: inconsistent root chunk size")

    # The root payload contains the bible name, language count and ID string.
    root_payload = data[24 : 12 + root_size]
    if not root_payload:
        raise ValueError(f"{path}: missing TextBible root metadata")
    bible_name_len = root_payload[0]
    cursor = 1 + bible_name_len
    if cursor + 4 > len(root_payload):
        raise ValueError(f"{path}: truncated TextBible root metadata")
    num_languages = struct.unpack_from("<I", root_payload, cursor)[0]
    cursor += 4
    language_string_len = root_payload[cursor]
    cursor += 1
    language_ids = root_payload[cursor : cursor + language_string_len].rstrip(b"\\0").decode(
        "ascii", errors="strict"
    )
    if len(language_ids) != num_languages:
        raise ValueError(
            f"{path}: language count {num_languages} does not match IDs {language_ids!r}"
        )

    chunks: dict[str, dict[str, object]] = {}
    offset = 12 + root_size
    end = 12 + root_total
    while offset < end:
        if offset + 12 > end:
            raise ValueError(f"{path}: truncated language chunk header at 0x{offset:x}")
        chunk_id, chunk_size, chunk_total = struct.unpack_from("<III", data, offset)
        if chunk_id != TEXTBIBLE_LANGUAGE_ID:
            raise ValueError(
                f"{path}: unexpected child chunk ID 0x{chunk_id:08x} at 0x{offset:x}"
            )
        if chunk_size < 12 or chunk_total != chunk_size or offset + chunk_size > end:
            raise ValueError(f"{path}: invalid language chunk size at 0x{offset:x}")

        raw = data[offset : offset + chunk_size]
        name_length = raw[12]
        name_end = 13 + name_length
        if name_end + 13 > len(raw):
            raise ValueError(f"{path}: truncated language metadata at 0x{offset:x}")
        resource_name = raw[13:name_end].rstrip(b"\0").decode("ascii", errors="strict")
        language_id = chr(raw[name_end])
        num_strings, modulo, buffer_size = struct.unpack_from("<III", raw, name_end + 1)

        arrays_start = name_end + 13
        hashes_end = arrays_start + num_strings * 4
        offsets_end = hashes_end + num_strings * 4
        buffer_end = offsets_end + buffer_size
        if buffer_end != len(raw):
            raise ValueError(
                f"{path}: language {language_id} data lengths do not match chunk size"
            )
        if num_strings == 0 or modulo == 0 or buffer_size % 2:
            raise ValueError(f"{path}: invalid language metadata for {language_id}")

        hashes = struct.unpack_from(f"<{num_strings}I", raw, arrays_start)
        string_offsets = struct.unpack_from(f"<{num_strings}I", raw, hashes_end)
        string_buffer = raw[offsets_end:buffer_end]

        entries: dict[int, dict[str, object]] = {}
        for hash_key, string_offset in zip(hashes, string_offsets):
            if string_offset >= buffer_size or string_offset % 2:
                raise ValueError(
                    f"{path}: invalid string offset {string_offset} for hash {hash_key}"
                )
            if hash_key in entries:
                raise ValueError(f"{path}: duplicate hash key {hash_key} in {language_id}")
            terminator = string_buffer.find(b"\0\0", string_offset)
            if terminator < 0:
                raise ValueError(
                    f"{path}: unterminated UTF-16 string for hash {hash_key}"
                )
            # UTF-16 terminators must be found on a 2-byte boundary.
            while (terminator - string_offset) % 2:
                terminator = string_buffer.find(b"\0\0", terminator + 1)
                if terminator < 0:
                    raise ValueError(
                        f"{path}: unterminated UTF-16 string for hash {hash_key}"
                    )
            text = string_buffer[string_offset:terminator].decode(
                "utf-16le", errors="strict"
            )
            entries[hash_key] = {
                "offset": string_offset,
                "text": text,
            }

        chunks[language_id] = {
            "resource_name": resource_name,
            "num_strings": num_strings,
            "modulo": modulo,
            "buffer_size": buffer_size,
            "entries": entries,
        }
        offset += chunk_size

    if offset != end:
        raise ValueError(f"{path}: child chunks do not end at declared boundary")
    if set(chunks) != set(language_ids):
        raise ValueError(
            f"{path}: root language IDs {language_ids!r} do not match chunks {sorted(chunks)!r}"
        )
    return chunks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="Target P3D, e.g. Android TextBible")
    parser.add_argument("source", type=Path, help="Reference P3D, e.g. PC TextBible")
    parser.add_argument("--target-language", default="E")
    parser.add_argument("--source-language", default="E")
    parser.add_argument("--format", choices=("csv", "json"), default="csv")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if len(args.target_language) != 1 or len(args.source_language) != 1:
        parser.error("language IDs must be one character")

    target_chunks = read_textbible(args.target)
    source_chunks = read_textbible(args.source)
    if args.target_language not in target_chunks:
        raise SystemExit(f"{args.target}: language {args.target_language!r} not found")
    if args.source_language not in source_chunks:
        raise SystemExit(f"{args.source}: language {args.source_language!r} not found")

    target = target_chunks[args.target_language]
    source = source_chunks[args.source_language]
    if target["modulo"] != source["modulo"]:
        raise SystemExit(
            f"hash modulo mismatch: target={target['modulo']}, source={source['modulo']}"
        )

    target_entries = target["entries"]
    source_entries = source["entries"]
    shared = sorted(set(target_entries) & set(source_entries))
    missing_source = sorted(set(target_entries) - set(source_entries))
    missing_target = sorted(set(source_entries) - set(target_entries))
    rows = []
    for hash_key in shared:
        left = target_entries[hash_key]
        right = source_entries[hash_key]
        rows.append(
            {
                "hash": f"0x{hash_key:08X}",
                "target_language": args.target_language,
                "target_offset": f"0x{left['offset']:X}",
                "target_text": left["text"],
                "source_language": args.source_language,
                "source_offset": f"0x{right['offset']:X}",
                "source_text": right["text"],
                "same_text": left["text"] == right["text"],
            }
        )

    stream = (
        args.output.open("w", encoding="utf-8-sig", newline="")
        if args.output
        else sys.stdout
    )
    try:
        if args.format == "json":
            json.dump(
                {
                    "target": str(args.target),
                    "source": str(args.source),
                    "target_language": args.target_language,
                    "source_language": args.source_language,
                    "target_count": len(target_entries),
                    "source_count": len(source_entries),
                    "shared_hashes": len(shared),
                    "missing_in_source": missing_source,
                    "missing_in_target": missing_target,
                    "rows": rows,
                },
                stream,
                ensure_ascii=False,
                indent=2,
            )
            stream.write("\n")
        else:
            writer = csv.DictWriter(
                stream,
                fieldnames=(
                    "hash",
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

    identical = sum(row["same_text"] for row in rows)
    print(
        f"Compared by hash: {len(shared)} shared keys; {identical} identical texts; "
        f"{len(shared) - identical} changed texts; "
        f"{len(missing_source)} missing in source; {len(missing_target)} missing in target.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
