#!/usr/bin/env python3
"""Find and inventory local The Simpsons: Hit & Run game resources.

Searches one or more roots recursively. It never modifies or copies game assets.
Use --root for an extracted game directory or SIMPSONS_GAME_ROOT in the environment.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

RESOURCE_EXTENSIONS = {
    ".p3d", ".rcf", ".pak", ".dat", ".bnk", ".fsb",
    ".ttf", ".otf", ".txd", ".img", ".str",
}
IMPORTANT_NAMES = {
    "srr2.p3d", "srr2android.p3d", "srr2pc.p3d",
    "language.p3d", "scripts.rcf", "dialog.rcf",
}
KEYWORDS = ("srr2", "language", "font", "dialog", "script", "text", "bible")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def discover_roots(values: list[str]) -> list[Path]:
    candidates = list(values)
    env_root = os.environ.get("SIMPSONS_GAME_ROOT")
    if env_root:
        candidates.append(env_root)
    roots: list[Path] = []
    seen: set[str] = set()
    for value in candidates:
        path = Path(value).expanduser()
        if path.is_dir():
            resolved = str(path.resolve())
            if resolved not in seen:
                seen.add(resolved)
                roots.append(Path(resolved))
    return roots


def scan(roots: list[Path], with_hash: bool) -> list[dict]:
    found: list[dict] = []
    seen: set[str] = set()
    for root in roots:
        for current, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in {".git", ".gradle", "build", "__pycache__"}]
            for filename in files:
                path = Path(current, filename)
                suffix = path.suffix.lower()
                lower_name = filename.lower()
                if suffix not in RESOURCE_EXTENSIONS and not any(k in lower_name for k in KEYWORDS):
                    continue
                resolved = str(path.resolve())
                if resolved in seen:
                    continue
                seen.add(resolved)
                item = {
                    "name": filename,
                    "path": resolved,
                    "relative_to_root": str(path.relative_to(root)),
                    "size_bytes": path.stat().st_size,
                    "extension": suffix,
                    "priority": "high" if lower_name in IMPORTANT_NAMES or any(k in lower_name for k in KEYWORDS) else "normal",
                }
                if with_hash:
                    item["sha256"] = sha256_file(path)
                found.append(item)
    return sorted(found, key=lambda x: (x["priority"] != "high", x["relative_to_root"].lower()))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", default=[], help="Directory to search; can be repeated")
    parser.add_argument("--json", dest="json_path", help="Write inventory as JSON")
    parser.add_argument("--hash", action="store_true", help="Calculate SHA-256 for each result")
    args = parser.parse_args()

    roots = discover_roots(args.root)
    if not roots:
        parser.error("No valid search directory. Pass --root or set SIMPSONS_GAME_ROOT.")

    results = scan(roots, args.hash)
    report = {
        "roots": [str(p) for p in roots],
        "files_found": len(results),
        "resources": results,
        "note": "Read-only inventory; proprietary game assets are not copied into the repository.",
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_path:
        Path(args.json_path).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
