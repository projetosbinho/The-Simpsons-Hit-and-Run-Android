# PT-BR resource handling and repeatable build workflow

This workflow is specific to the separate Android PT-BR translation effort on branch `feature/pt-br-language`. Do not mix it with Valhall Native.

## Retrieval order — do not ask for repeat uploads

1. Search the user's existing ChatGPT Library for the exact asset or its latest version.
2. If found, use its file ID and materialize the existing bytes into the working container. Do not ask the user to upload it again.
3. Inspect the fork branch for source tools, manifests, docs, and any non-proprietary project data.
4. Only ask the user for a file if it is absent from both the Library and the accessible repository, and no other existing copy can be used.

## Existing tools — reuse before creating replacements

- `tools/find_game_resources.py`: recursive, read-only inventory of local game assets; optional SHA-256 JSON report.
- `tools/extract_textbible_strings.py`: heuristic UTF-16LE string extraction.
- `tools/compare_textbible.py`: structural TextBible parsing and comparison by actual hash key.
- `tools/normalize_ptbr_reference.py`: reversible suggestions for legacy PT-BR character repairs; review remains mandatory.
- `tools/patch_textbible.py`: applies only explicitly approved translations to a selected TextBible language chunk and verifies the rebuilt output.

Do not duplicate these tools without a demonstrated missing capability. Check their current branch versions before modifying them.

## Build and preservation rules

- Keep the original Carlox33 upstream repository intact; work only in the user's fork and translation branch.
- Do not commit or redistribute proprietary game assets (P3D, RCF, fonts, APK data).
- Never overwrite an original P3D or an earlier test build. Create versioned outputs (v2, v3, etc.).
- Preserve a cumulative approval list; do not silently promote pending catalog suggestions to approved.
- Before delivering a test file, verify source hashes, exact hash-to-string mappings, chunk IDs/order, all language chunks, output size, and SHA-256.
- Record what is structurally proven separately from what has actually been tested in the Android game.
- Preserve English dialogue audio for the current phase. Text localization and audio/dialogue localization are separate workstreams.

## Current handoff

See [PTBR_MENU_TEST_BUILD_02.md](PTBR_MENU_TEST_BUILD_02.md) for the v3 P3D test manifest and validation results.
