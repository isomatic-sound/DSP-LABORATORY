# DSP Laboratory

A research workspace for mathematical objects, audio experiments, digital instruments, and their measured or heard outcomes. The laboratory preserves successful, unsuccessful, and inconclusive work.

## Research approach

Experiments begin with a mathematical definition and a testable question. Hypotheses, established properties, implemented behavior, computational measurements, and listening observations are recorded separately. Code passing tests does not establish a perceptual result; listening notes describe only material actually auditioned.

## Navigate the repository

- [Master experiment catalog](00-ADMIN/EXPERIMENT-CATALOG.md) — authoritative list, status, and implementation state for every experiment.
- [Research methodology](00-ADMIN/RESEARCH-METHODOLOGY.md) — evidence and experiment workflow.
- [Experiment template](00-ADMIN/EXPERIMENT-TEMPLATE.md) — reusable document structure.
- [Implementation prompt template](00-ADMIN/IMPLEMENTATION-PROMPT-TEMPLATE.md) — standard instructions for implementing experiments.
- [Naming conventions](00-ADMIN/NAMING-CONVENTIONS.md) — permanent IDs and the legacy FS migration.
- [Shared mathematical references](02-SHARED-RESOURCES/MATHEMATICAL-REFERENCES/README.md).
- [Shared DSP utilities](02-SHARED-RESOURCES/DSP-UTILITIES/README.md).
- [Archive](03-ARCHIVE/README.md) — inactive scaffolds and archived material.
- [Changelog](CHANGELOG.md) — repository history.

## Experiment IDs and layout

Every experiment has one permanent `EXP-NNN` identifier. Its directory under `01-EXPERIMENTS/` contains its research record, implementation documentation and source where present, tests, fixtures, results, and listening notes. Shared resources belong under `02-SHARED-RESOURCES/`; administrative guidance belongs under `00-ADMIN/`.

## Start a new experiment

1. Read the methodology and naming conventions.
2. Assign the next unused `EXP-NNN` ID and create one experiment directory.
3. Start from the experiment template; record the research question and hypothesis before implementation.
4. Add code, tests, fixtures, results, and listening notes only as they exist.
5. Update the master catalog and changelog, keeping implementation, validation, and listening status distinct.

See the [catalog](00-ADMIN/EXPERIMENT-CATALOG.md) for current work. A shared [NumPy dependency manifest](requirements.txt) supports the existing Python references.
