#!/usr/bin/env python3
"""Create a copy of a p3dmakefont Unicode list with PT-BR codepoints added.

The input is the whitespace/comma-separated hexadecimal format consumed by
p3dmakefont -u. The input is never modified.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DEFAULT_REQUIRED = "áàãâéêíóôõúçÁÀÃÂÉÊÍÓÔÕÚÇ"
TOKEN_SPLIT = re.compile(r"[\s,]+")


def parse_codepoints(text: str) -> set[int]:
    result: set[int] = set()
    for token in TOKEN_SPLIT.split(text.strip()):
        if not token:
            continue
        if not re.fullmatch(r"[0-9a-fA-F]+", token):
            raise ValueError(
                f"invalid token {token!r}; p3dmakefont -u expects hexadecimal values"
            )
        value = int(token, 16)
        if value > 0xFFFF:
            raise ValueError(f"codepoint {token!r} exceeds the 16-bit font range")
        result.add(value)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="existing srr2.X Unicode list")
    parser.add_argument(
        "--output", required=True, type=Path,
        help="new merged list path; the input file is never overwritten",
    )
    parser.add_argument(
        "--required", default=DEFAULT_REQUIRED,
        help="characters to add (default: PT-BR accented letters and cedilla)",
    )
    args = parser.parse_args()

    if not args.input.is_file():
        parser.error(f"input file not found: {args.input}")
    if args.input.resolve() == args.output.resolve():
        parser.error("output must differ from input; source list is preserved")

    try:
        original = args.input.read_text(encoding="ascii")
        existing = parse_codepoints(original)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    required = {ord(char) for char in args.required}
    missing = sorted(required - existing)
    merged = original
    if missing:
        if merged and not merged.endswith(("\n", "\r")):
            merged += "\n"
        merged += "".join(f"{code:04X}\n" for code in missing)

    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(merged, encoding="ascii", newline="\n")
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Input preservado: {args.input}")
    print(f"Lista nova: {args.output}")
    print(f"Codepoints já existentes: {len(existing)}")
    print(f"Codepoints PT-BR adicionados: {len(missing)}")
    if missing:
        print("Adicionados: " + " ".join(f"{code:04X}" for code in missing))
    else:
        print("Nenhum codepoint adicional era necessário.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
