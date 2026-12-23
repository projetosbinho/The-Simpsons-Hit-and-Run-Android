# PT-BR menu smoke test — build 01

Status: **Library test asset structurally audited; not device-tested. The separately downloaded `srr2android_menu_ptbr_test_v2.p3d` is not yet audited.**

## Audited Library files

- Original: `srr2android.p3d`
  - Size: 653,434 bytes
  - SHA-256: `5e83b1b4509cdad1685a87b5f2e128e01d6135b62ff7b44775f01536bd99507d`
- Test asset: `srr2android_menu_ptbr_test.p3d`
  - Size: 653,434 bytes
  - SHA-256: `5799b7a7491376b016d107d241492906eb1a75847fda24fbb6b5f78a348cd24c`

## Structural audit

Both files parse as P3D TextBible assets. They contain the same five language chunks (E, F, G, I, S), each with 1,705 entries. Hash keys and entry counts remain consistent.

Compared by string hash, the Library test asset changes exactly six entries:
- Chunk E: `0x000FB21B` LOAD GAME → CARREGAR
- Chunk E: `0x00122396` OPTIONS → OPÇÕES
- Chunk E: `0x00127061` OPTIONS → OPÇÕES
- Chunk E: `0x0023A9D6` NEW GAME → INICIAR
- Chunk F: `0x00122396` OPTIONS → OPÇÕES
- Chunk F: `0x00127061` OPTIONS → OPÇÕES

Chunks G, I, and S are byte-identical to the original. The original asset was not modified.

## Important distinction: downloaded v2 file

The file downloaded to the user's Galaxy A22 was reported by the device as 653,588 bytes, with P3D signature `P3D\xff` and SHA-256 `8216a9a6061b7e80d668942830abea29769f23fad51ac45b74b9f7ba3bb146fa`. Its exact bytes are not currently available in the project workspace, so its internal chunks and strings have **not** been audited. Do not assume it is identical to the Library test asset described above.

## Translation approval status

The organized 1,705-entry catalog currently has zero entries marked as approved. The six strings above are observed changes in the existing Library test asset, not evidence that a full menu translation has been reviewed or approved.

## Device test status and safety

No P3D test has been confirmed working on the Samsung Galaxy A22. Do not replace any game resource with the downloaded v2 file. First obtain and audit its exact bytes, then identify the resource-loading path and prepare a backup-based test. A valid P3D signature alone is not proof of correct internal content or game compatibility.
