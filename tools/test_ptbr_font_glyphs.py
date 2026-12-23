#!/usr/bin/env python3
"""Inspect Pure3D texture-font glyph coverage for Brazilian Portuguese.

The tool is read-only. It accepts a .p3d font resource or the generated
code/font/defaultfont.h header (which embeds the default P3D font as \xNN bytes).
It reports glyphs by Unicode code point and exits non-zero when required PT-BR
characters are absent.

No third-party Python packages are required.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

DATA_FILE = 0xFF443350
DATA_FILE_COMPRESSED = 0x5A443350
TEXTURE_FONT = 0x00022000
TEXTURE_GLYPH_LIST = 0x00022001

# Portuguese letters used by the project's PT-BR text, including uppercase.
DEFAULT_REQUIRED = "áàãâéêíóôõúçÁÀÃÂÉÊÍÓÔÕÚÇ"


@dataclass
class Chunk:
    chunk_id: int
    start: int
    data_length: int
    chunk_length: int

    @property
    def data_start(self) -> int:
        return self.start + self.data_length

    @property
    def end(self) -> int:
        return self.start + self.chunk_length


def chunks(data: bytes, start: int, end: int) -> Iterator[Chunk]:
    """Yield sibling P3D chunks; chunk headers are three little-endian u32s."""
    pos = start
    while pos + 12 <= end:
        chunk_id, data_length, chunk_length = struct.unpack_from("<III", data, pos)
        if data_length < 12 or chunk_length < data_length:
            raise ValueError(f"Invalid P3D chunk lengths at offset 0x{pos:X}")
        chunk_end = pos + chunk_length
        if chunk_end > end or chunk_end <= pos:
            raise ValueError(f"P3D chunk at 0x{pos:X} extends beyond its parent")
        yield Chunk(chunk_id, pos, data_length, chunk_length)
        pos = chunk_end
    if pos != end and any(data[pos:end]):
        raise ValueError(f"Unparsed non-zero bytes at offset 0x{pos:X}")


def walk_chunks(data: bytes, start: int, end: int) -> Iterator[Chunk]:
    for chunk in chunks(data, start, end):
        yield chunk
        if chunk.data_start < chunk.end:
            yield from walk_chunks(data, chunk.data_start, chunk.end)


def read_pstring(data: bytes, offset: int, limit: int) -> tuple[str, int]:
    if offset >= limit:
        raise ValueError("Missing P3D Pascal string")
    size = data[offset]
    offset += 1
    if offset + size > limit:
        raise ValueError("P3D Pascal string exceeds chunk")
    raw = data[offset:offset + size]
    return raw.decode("latin-1").rstrip("\\x00"), offset + size


def font_name(data: bytes, chunk: Chunk) -> str:
    # tTextureFontLoader reads: version, name PString, shader PString,
    # four floats, then texture count before nested chunks.
    pos = chunk.start + 12
    if pos + 4 > chunk.data_start:
        return "(nome não disponível)"
    pos += 4
    try:
        name, _ = read_pstring(data, pos, chunk.data_start)
        return name
    except ValueError:
        return "(nome não disponível)"


def parse_texture_font(data: bytes, chunk: Chunk) -> dict:
    name = font_name(data, chunk)
    glyphs: set[int] = set()
    glyph_lists = 0

    for child in chunks(data, chunk.data_start, chunk.end):
        if child.chunk_id != TEXTURE_GLYPH_LIST:
            continue
        glyph_lists += 1
        pos = child.start + 12
        if pos + 4 > child.end:
            raise ValueError(f"Truncated glyph list in font {name!r}")
        count = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        record_size = 40  # texture index + 8 floats + 32-bit character code
        if count > 100000 or pos + count * record_size > child.end:
            raise ValueError(f"Invalid glyph count ({count}) in font {name!r}")
        for _ in range(count):
            code = struct.unpack_from("<I", data, pos + 36)[0]
            glyphs.add(code & 0xFFFF)
            pos += record_size

    return {
        "font_name": name,
        "glyph_count": len(glyphs),
        "glyphs": glyphs,
        "glyph_lists": glyph_lists,
    }


def parse_p3d(data: bytes) -> list[dict]:
    if len(data) < 12:
        raise ValueError("File is too small to be a P3D resource")
    root_id = struct.unpack_from("<I", data, 0)[0]
    if root_id == DATA_FILE_COMPRESSED:
        raise ValueError(
            "Compressed P3D wrapper detected. Decompress it with the project's "
            "Pure3D tools before running this test."
        )
    if root_id != DATA_FILE:
        raise ValueError(f"Not a standard P3D DATA_FILE (magic 0x{root_id:08X})")

    _, root_data_length, root_chunk_length = struct.unpack_from("<III", data, 0)
    if root_data_length < 12 or root_chunk_length > len(data):
        raise ValueError("Invalid P3D root chunk")
    result = []
    for item in walk_chunks(data, root_data_length, root_chunk_length):
        if item.chunk_id == TEXTURE_FONT:
            result.append(parse_texture_font(data, item))
    if not result:
        raise ValueError("No Pure3D TEXTURE_FONT chunks found in this file")
    return result


def extract_embedded_p3d(header: str) -> bytes:
    # bin2h emits byte strings as C escapes, e.g. "\x50\x33\x44..."
    values = re.findall(r"\\x([0-9a-fA-F]{2})", header)
    if not values:
        raise ValueError("No embedded \\xNN byte array found in header")
    return bytes(int(value, 16) for value in values)


def inspect_file(path: Path) -> list[dict]:
    raw = path.read_bytes()
    if path.suffix.lower() == ".h":
        raw = extract_embedded_p3d(raw.decode("utf-8", errors="replace"))
    return parse_p3d(raw)


def describe(path: Path, fonts: list[dict], required: str, as_json: bool) -> bool:
    wanted = sorted({ord(char) for char in required})
    reports = []
    all_ok = True

    for font in fonts:
        glyphs = font["glyphs"]
        missing = [code for code in wanted if code not in glyphs]
        all_ok = all_ok and not missing
        reports.append({
            "file": str(path),
            "font_name": font["font_name"],
            "glyph_count": font["glyph_count"],
            "glyph_lists": font["glyph_lists"],
            "required": [
                {"character": chr(code), "codepoint": f"U+{code:04X}",
                 "present": code in glyphs}
                for code in wanted
            ],
            "missing": [
                {"character": chr(code), "codepoint": f"U+{code:04X}"}
                for code in missing
            ],
        })

    if as_json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        for report in reports:
            print(f"\nArquivo: {report['file']}")
            print(f"Fonte P3D: {report['font_name']}")
            print(f"Glifos encontrados: {report['glyph_count']}")
            print("Cobertura PT-BR:")
            for item in report["required"]:
                status = "OK" if item["present"] else "AUSENTE"
                print(f"  {item['character']}  {item['codepoint']}  {status}")
            if report["missing"]:
                missing = " ".join(x["character"] for x in report["missing"])
                print(f"FALTANDO: {missing}")
            else:
                print("Cobertura completa para a lista solicitada.")
    return all_ok


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Testa glifos PT-BR em fontes Pure3D (.p3d ou defaultfont.h)."
    )
    parser.add_argument(
        "input", type=Path,
        help="Arquivo .p3d de fonte ou code/font/defaultfont.h"
    )
    parser.add_argument(
        "--required", default=DEFAULT_REQUIRED,
        help="Caracteres a verificar (padrão: acentos e cedilha PT-BR)"
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Imprime o relatório em JSON"
    )
    args = parser.parse_args()

    if not args.input.exists():
        print(f"Caminho não encontrado: {args.input}", file=sys.stderr)
        return 2

    if args.input.is_dir():
        candidates = sorted(args.input.rglob("*.p3d"))
        candidates += sorted(args.input.rglob("defaultfont.h"))
        if not candidates:
            print("Nenhum .p3d ou defaultfont.h encontrado.", file=sys.stderr)
            return 2
    else:
        candidates = [args.input]

    overall_ok = True
    found_any_font = False
    for candidate in candidates:
        try:
            fonts = inspect_file(candidate)
            found_any_font = True
            if not describe(candidate, fonts, args.required, args.json):
                overall_ok = False
        except (OSError, UnicodeError, ValueError, struct.error) as exc:
            print(f"IGNORADO {candidate}: {exc}", file=sys.stderr)
    if not found_any_font:
        return 2
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
