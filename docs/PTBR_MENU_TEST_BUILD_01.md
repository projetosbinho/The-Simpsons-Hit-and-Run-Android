# PT-BR menu smoke test — build 01

Status: **NOT VALIDATED — do not install this file in the game.**

This document previously described a locally generated P3D output, 39 applied strings, a 653,588-byte size, and a SHA-256 value. Those claims were written without a reproducible build artifact and structural audit being retained in the project. They must not be treated as verified build results.

## What is currently verified

- The Library contains the original `srr2android.p3d` (653,434 bytes).
- The Library also contains an earlier file named `srr2android_menu_ptbr_test.p3d` (653,434 bytes).
- These two Library files have the same length but differ in 34 byte positions. This alone does not establish which strings changed or whether the test is valid.
- The file downloaded to the user's Galaxy A22 reports 653,588 bytes, starts with the P3D signature `P3D\xff`, and reports SHA-256 `8216a9a6061b7e80d668942830abea29769f23fad51ac45b74b9f7ba3bb146fa`. The downloaded file's bytes have not yet been independently inspected in the build environment.

## Required before any device test

1. Obtain the exact downloaded `srr2android_menu_ptbr_test_v2.p3d` bytes in the project workspace.
2. Parse the P3D root and every TextBible LANGUAGE chunk.
3. Compare all language chunks against the original by language ID and string hash.
4. Enumerate every changed string and verify its UTF-16 text, offsets, counts, and chunk/file sizes.
5. Confirm that non-target chunks are unchanged and that the original file was not modified.
6. Only then issue a new validation report and decide whether a backed-up in-game resource replacement is appropriate.

## Safety

Do not replace any game resource or APK with this file until the checks above pass. A valid P3D signature and matching file hash/size metadata are not proof that the internal TextBible data is correct. The file has not been confirmed working on the Samsung Galaxy A22.
