#!/usr/bin/env python3
"""Apply only explicitly approved translations to a Scrooby TextBible P3D.

The patcher rebuilds the selected language's UTF-16 buffer and offsets by hash.
It never modifies the input file and refuses CSV rows not explicitly approved.
"""

from __future__ import annotations

import argparse
import csv
import struct
import sys
from pathlib import Path

P3D_MAGIC = b"P3D\xff"
ROOT_ID = 0x0001800D
LANGUAGE_ID = 0x0001800E


def read_c_string(buffer: bytes, offset: int) -> str:
    end = buffer.find(b"\0", offset)
    if end < 0:
        raise ValueError("unterminated P3D metadata string")
    return buffer[offset:end].decode("ascii", errors="strict")


def parse_asset(data: bytes, source: str) -> tuple[bytes, bytes, bytes, list[dict[str, object]]]:
    if len(data) < 42 or data[:4] != P3D_MAGIC:
        raise ValueError(f"{source}: invalid P3D header")
    if struct.unpack_from("<I", data, 8)[0] != len(data):
        raise ValueError(f"{source}: file size field does not match actual size")

    root_id, root_size, root_total = struct.unpack_from("<III", data, 12)
    if root_id != ROOT_ID or root_size < 12 or 12 + root_total != len(data):
        raise ValueError(f"{source}: invalid TextBible root chunk")

    root_payload = data[24 : 12 + root_size]
    if not root_payload:
        raise ValueError(f"{source}: missing TextBible metadata")
    name_len = root_payload[0]
    cursor = 1 + name_len
    if cursor + 5 > len(root_payload):
        raise ValueError(f"{source}: truncated TextBible metadata")
    language_count = struct.unpack_from("<I", root_payload, cursor)[0]
    cursor += 4
    language_len = root_payload[cursor]
    cursor += 1
    language_ids = root_payload[cursor : cursor + language_len].rstrip(b"\0").decode("ascii")
    if len(language_ids) != language_count:
        raise ValueError(f"{source}: invalid language ID list")

    chunks: list[dict[str, object]] = []
    offset = 12 + root_size
    end = 12 + root_total
    while offset < end:
        if offset + 12 > end:
            raise ValueError(f"{source}: truncated child chunk")
        chunk_id, chunk_size, chunk_total = struct.unpack_from("<III", data, offset)
        if chunk_id != LANGUAGE_ID or chunk_size != chunk_total:
            raise ValueError(f"{source}: unexpected or nested TextBible chunk")
        if chunk_size < 12 or offset + chunk_size > end:
            raise ValueError(f"{source}: invalid language chunk size")
        raw = data[offset : offset + chunk_size]
        name_len = raw[12]
        name_end = 13 + name_len
        if name_end + 13 > len(raw):
            raise ValueError(f"{source}: truncated language chunk metadata")
        resource_name = raw[13:name_end].rstrip(b"\0").decode("ascii")
        language = chr(raw[name_end])
        num, modulo, buffer_size = struct.unpack_from("<III", raw, name_end + 1)
        hashes_start = name_end + 13
        hashes_end = hashes_start + num * 4
        offsets_end = hashes_end + num * 4
        buffer_end = offsets_end + buffer_size
        if buffer_end != len(raw) or buffer_size % 2 or num == 0 or modulo == 0:
            raise ValueError(f"{source}: invalid arrays or UTF-16 buffer in {language}")
        hashes = struct.unpack_from(f"<{num}I", raw, hashes_start)
        offsets = struct.unpack_from(f"<{num}I", raw, hashes_end)
        string_buffer = raw[offsets_end:buffer_end]
        entries: dict[int, str] = {}
        for key, string_offset in zip(hashes, offsets):
            if key in entries or string_offset >= buffer_size or string_offset % 2:
                raise ValueError(f"{source}: duplicate hash or invalid offset in {language}")
            terminator = string_buffer.find(b"\0\0", string_offset)
            while terminator >= 0 and (terminator - string_offset) % 2:
                terminator = string_buffer.find(b"\0\0", terminator + 1)
            if terminator < 0:
                raise ValueError(f"{source}: unterminated text for hash 0x{key:08X}")
            entries[key] = string_buffer[string_offset:terminator].decode("utf-16le")

        chunks.append(
            {
                "language": language,
                "resource_name": resource_name,
                "raw": raw,
                "num": num,
                "modulo": modulo,
                "hashes": hashes,
                "offsets": offsets,
                "entries": entries,
                "hashes_start": hashes_start,
                "hashes_end": hashes_end,
                "offsets_end": offsets_end,
                "buffer_size_pos": name_end + 9,
            }
        )
        offset += chunk_size

    if offset != end or {c["language"] for c in chunks} != set(language_ids):
        raise ValueError(f"{source}: language chunks do not match root language list")
    return data[:12], data[12:24], data[24 : 12 + root_size], chunks


def load_approved_csv(path: Path, hash_column: str, text_column: str, approved_column: str) -> dict[int, str]:
    approved: dict[int, str] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {hash_column, text_column, approved_column}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(
                f"{path}: CSV must contain columns {sorted(required)}"
            )
        for line, row in enumerate(reader, start=2):
            flag = row[approved_column].strip().lower()
            if flag not in {"true", "yes", "1", "approved"}:
                continue
            try:
                key = int(row[hash_column].strip(), 0)
            except ValueError as exc:
                raise ValueError(f"{path}:{line}: invalid hash key") from exc
            text = row[text_column]
            if "\0" in text:
                raise ValueError(f"{path}:{line}: translation contains NUL")
            if key in approved:
                raise ValueError(f"{path}:{line}: duplicate approved hash 0x{key:08X}")
            approved[key] = text
    if not approved:
        raise ValueError(f"{path}: no rows are explicitly approved")
    return approved


def rebuild_chunk(chunk: dict[str, object], translations: dict[int, str]) -> bytes:
    raw = chunk["raw"]
    entries = chunk["entries"]
    hashes = chunk["hashes"]
    if not set(translations).issubset(entries):
        unknown = sorted(set(translations) - set(entries))
        raise ValueError(f"translation CSV contains unknown hashes: {unknown[:8]}")

    new_buffer = bytearray()
    new_offsets: list[int] = []
    for key in hashes:
        text = translations.get(key, entries[key])
        encoded = text.encode("utf-16le", errors="strict") + b"\0\0"
        if len(new_buffer) > 0xFFFFFFFF - len(encoded):
            raise ValueError("rebuilt TextBible buffer exceeds 32-bit size")
        new_offsets.append(len(new_buffer))
        new_buffer.extend(encoded)

    prefix = bytearray(raw[: chunk["hashes_start"]])
    struct.pack_into("<I", prefix, chunk["buffer_size_pos"], len(new_buffer))
    hash_blob = raw[chunk["hashes_start"] : chunk["hashes_end"]]
    offset_blob = struct.pack(f"<{len(new_offsets)}I", *new_offsets)
    new_size = len(prefix) + len(hash_blob) + len(offset_blob) + len(new_buffer)
    header = bytearray(raw[:12])
    struct.pack_into("<II", header, 4, new_size, new_size)
    return bytes(header + prefix[12:] + hash_blob + offset_blob + new_buffer)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Original P3D TextBible")
    parser.add_argument("translations", type=Path, help="CSV containing approved translations")
    parser.add_argument("--output", type=Path, required=True, help="New P3D output path")
    parser.add_argument("--language", default="E", help="Target language chunk (default: E)")
    parser.add_argument("--hash-column", default="hash_key")
    parser.add_argument("--text-column", default="suggested_ptbr")
    parser.add_argument("--approved-column", default="approved")
    args = parser.parse_args()

    if args.output.resolve() == args.input.resolve():
        raise SystemExit("output path must differ from input path")

    approved = load_approved_csv(
        args.translations, args.hash_column, args.text_column, args.approved_column
    )
    file_header, root_header, root_metadata, chunks = parse_asset(
        args.input.read_bytes(), str(args.input)
    )
    selected = [chunk for chunk in chunks if chunk["language"] == args.language]
    if len(selected) != 1:
        raise SystemExit(f"target language {args.language!r} not found uniquely")
    target = selected[0]
    rebuilt_chunks = []
    for chunk in chunks:
        if chunk is target:
            rebuilt_chunks.append(rebuild_chunk(chunk, approved))
        else:
            rebuilt_chunks.append(chunk["raw"])

    body = b"".join(rebuilt_chunks)
    new_size = len(file_header) + len(root_header) + len(root_metadata) + len(body)
    new_file_header = bytearray(file_header)
    struct.pack_into("<I", new_file_header, 8, new_size)
    new_root_header = bytearray(root_header)
    struct.pack_into("<I", new_root_header, 8, new_size - 12)
    output_data = bytes(new_file_header) + bytes(new_root_header) + root_metadata + body

    # Re-parse the output and verify every approved string and every hash key.
    _, _, _, verified_chunks = parse_asset(output_data, str(args.output))
    verified = next(c for c in verified_chunks if c["language"] == args.language)
    for key, text in approved.items():
        if verified["entries"].get(key) != text:
            raise ValueError(f"post-write verification failed for hash 0x{key:08X}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(output_data)
    print(
        f"Wrote {args.output} ({len(output_data)} bytes); "
        f"applied {len(approved)} approved strings to language {args.language}.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
