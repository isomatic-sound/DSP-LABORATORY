# Changelog

## 2026-12-06 — EXP-005 reference implementation and administrative template

- Added the full EXP-005 research record and a small numerical reference with transfer, waveform, and spectrum plots plus error measurements.
- Ran 9 computational tests successfully; no listening result is claimed.
- Added the reusable implementation prompt template and linked it from the repository entry point.

## 2026-12-06 — Repository reorganized for permanent experiment IDs

- Consolidated experiment status and implementation links in `00-ADMIN/EXPERIMENT-CATALOG.md`.
- Migrated legacy FS-001 → EXP-002 (Astroid) and FS-002 → EXP-003 (Sliding Vector Magnitude); EXP-001 and EXP-004 retain their IDs.
- Moved experiment-specific research, implementations, tests, fixtures, and results together; archived the unassigned JUCE signal-generator scaffold.
- Consolidated PCG32 in shared DSP utilities and merged the identical NumPy dependency manifests; removed redundant indexes after moving their unique information into the catalog.

## 2026-12-05 — EXP-004 Python reference implemented

- Added deterministic chunk selection, Fisher–Yates ordering, sample-preserving assembly, WAV and JSON metadata export, synthetic end-to-end demo, and automated tests.
- Kept the research record's future-research features out of scope; no listening or subjective results are claimed.

## 2026-12-05 — EXP-001 Python reference implemented

- Added the seeded PCG32/Fisher–Yates sample permutation, inverse mapping, exact validation, float32 WAV export, and SVG analysis.
- Recorded checksums, measurements, ten specification checks, and research limitations.

## 2026-12-05 — Legacy FS-002 documented (now EXP-003)

- Added the Sliding Vector Magnitude research proposal under its former FS-002 identifier; the current permanent ID is EXP-003.
- At that time no implementation, measurements, or listening results were claimed.

## 2026-12-05 — Laboratory established

- Created the project structure and foundational research documentation.
- Added reusable experiment template and the Astroid experiment record under its former FS-001 identifier; the current permanent ID is EXP-002.
- Initialized the local Git repository and recorded the foundational baseline.
