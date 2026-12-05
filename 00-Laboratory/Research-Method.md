# Research Method

## From discovery to experiment

1. Record the mathematical object and a reliable source.
2. Explain its properties and identify candidate audio roles.
3. State a testable hypothesis before implementation.
4. Derive normalization, mapping, or signal-path equations explicitly.
5. Implement the smallest useful prototype and record its exact behavior.
6. Test with repeatable signals and measurements; listen and record actual observations separately.
7. Summarize results, limitations, and next questions. Preserve inconclusive outcomes.

## Evidence labels

- **Hypothesis:** a proposed effect or outcome that has not been tested.
- **Mathematical property:** a result derived from definitions or supported by a cited source.
- **Implemented behavior:** what preserved code computes, verified as specified.
- **Measured result:** output from a documented measurement procedure.
- **Listening observation:** a human listening report with playback conditions where practical.

Do not promote a hypothesis to a result without evidence. Keep analytic expectations distinct from measured spectra and listening reports.

## Prototype practice

Prefer deterministic offline harnesses and small command-line experiments before a full plugin interface. Record sample rate, test signal, level, mapping, blend, oversampling, and analysis settings. Preserve seeds and input assets when randomness is involved. Document the measurement method behind clipping or aliasing conclusions.
