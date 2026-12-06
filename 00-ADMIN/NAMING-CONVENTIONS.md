# Naming Conventions

## Permanent experiment IDs

Assign each investigation one permanent, sequential `EXP-NNN` identifier. Do not recycle IDs or change an experiment's ID when its title changes. Use the ID in its folder name, document heading, source/result metadata, and catalog row.

## Legacy migration

The former `FS` identifiers are retired aliases. Existing documents were migrated as follows:

| Legacy ID | Permanent ID | Experiment |
|---|---|---|
| FS-001 | EXP-002 | The Four-Cusped Hypocycloid (Astroid) |
| FS-002 | EXP-003 | Sliding Vector Magnitude |
| EXP-001 | EXP-001 | Seed-Controlled Sample Permutation |

Legacy labels may appear in this migration table, historic changelog entries, or a record's explicit migration note. Active experiment IDs and links use only the permanent EXP identifiers.

## Status vocabulary

- **PROPOSED** — the research question is documented; implementation has not begun.
- **IN-PROGRESS** — implementation, measurement, analysis, or listening evaluation remains underway.
- **IMPLEMENTED** — an implementation exists; this does not imply validation or listening.
- **VALIDATED** — the documented computational validation criteria passed. Listening status must still be stated separately.
- **ARCHIVED** — inactive work retained for reference.

The catalog records research status and implementation status separately. Use the least advanced research status that accurately represents unresolved evidence; do not infer listening evaluation from code or tests.

## Paths and files

Use `01-EXPERIMENTS/EXP-NNN-Short-Name/` for an experiment. Keep experiment-specific research and materials there. Use `README.md` for the research record and `IMPLEMENTATION.md` for substantial implementation notes when keeping both separate avoids duplication. Keep generated outputs in `results/`, source fixtures in `fixtures/`, and actual listening observations in `listening-notes.md`. Do not create empty folders without a use.
