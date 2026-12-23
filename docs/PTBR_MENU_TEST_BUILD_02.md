# PT-BR menu test — build 02 (P3D v3)

Status: **P3D v3 generated and structurally validated; Android visual test pending.**

## Inputs

- Android baseline: `srr2android.p3d`
  - Size: 653,434 bytes
  - SHA-256: `5e83b1b4509cdad1685a87b5f2e128e01d6135b62ff7b44775f01536bd99507d`
- Previous test: `srr2android_menu_ptbr_test_v2.p3d`
  - Size: 653,588 bytes
  - SHA-256: `8216a9a6061b7e80d668942830abea29769f23fad51ac45b74b9f7ba3bb146fa`
- Existing approved translations: 39 rows.
- New approved menu strings: 2 rows, resolved against the actual Android TextBible hashes.

## New strings in v3

| Hash | Exact source string | PT-BR |
|---|---|---|
| `0x000AA83E` | `SCRAP BOOK` | ÁLBUM DE RECORDAÇÕES |
| `0x002469E0` | `BONUS GAME` | JOGO BÔNUS |

Note: the actual TextBible label is `SCRAP BOOK` (two words), not `SCRAPBOOK`.

## Output and validation

- Output: `srr2android_menu_ptbr_test_v3.p3d`
- Size: 653,608 bytes
- SHA-256: `c27ea37e3494570355271bd04ea5a7e3b89b835e4c1f6ff24d5f9e8584d0ede9`
- Cumulative approved translation count: 41.
- Exactly 41 English (E) entries differ from the original Android baseline; all match the cumulative approved list.
- All hash keys, language IDs, entry counts, and P3D chunk boundaries were validated after writing.
- French (F), German (G), Italian (I), and Spanish (S) chunks remain byte-identical to v2 and to the original baseline.
- A direct rebuild from the original Android baseline using the same 41 approved entries produced byte-for-byte the same v3 (reproducibility check).
- The v2 source file and original baseline were not modified.

## Important limitations

- The A22 test of v2 did not visibly show the expected translated strings. V3 does not claim to fix that runtime/resource-loading issue; it adds the two menu translations while preserving the 39 prior changes.
- The font/glyph issue for Portuguese accents (including Ç, Õ and Ô) is not fixed by this P3D build.
- This is not a complete PT-BR translation and does not add a Portuguese language chunk or change the game's language selector.
- No audio, dialogue files, or voice assets were changed. Original English voices remain the scope.

## Repeatable project workflow

For subsequent test builds, do not request a re-upload of assets already available in the user's ChatGPT Library or repository fork.

1. Check the existing Library for the latest Android baseline, previous test P3D, approval CSV, and catalogs; use the existing file IDs and materialize the exact version needed.
2. Inspect the fork branch `feature/pt-br-language` for existing tools before writing new ones. Reuse:
   - `tools/find_game_resources.py`
   - `tools/extract_textbible_strings.py`
   - `tools/compare_textbible.py`
   - `tools/normalize_ptbr_reference.py`
   - `tools/patch_textbible.py`
3. Extend the cumulative approval CSV only with explicitly accepted translations and verified hash keys.
4. Build a new versioned P3D output; never overwrite the original, v2, or an earlier test.
5. Re-parse and validate the output, verify every approved hash/text pair, compare all language chunks, and calculate SHA-256.
6. Keep proprietary P3D/RCF/font assets out of Git. Commit only source tools, review data that is safe to publish, and documentation/manifests.
7. Ask the user for an asset only if it is genuinely absent from both the Library and the accessible fork; do not ask for an already stored file.

The Android game resource path previously confirmed for the A22 is:
`/storage/emulated/0/Android/data/com.c4rlox.simpsons/files/art/frontend/scrooby2/resource/txtbible/srr2.p3d`.
