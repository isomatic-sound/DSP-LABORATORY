# DSP Laboratory — Implementation Prompt Template

## Purpose

This document defines the standard instructions for AI coding assistants implementing DSP Laboratory experiments.

The goal is to translate documented research into reproducible, understandable implementations without replacing the research process or inventing experimental results.

The experiment specification remains the primary source of truth.

---

# 1. Experiment identification

- Experiment ID: EXP-NNN
- Experiment title: [TITLE]
- Experiment directory: [DIRECTORY]
- Experiment specification: [PATH TO README.md]
- Implementation target: [JUCE / C++ / Python / Arduino / Daisy / Other]
- Implementation environment: [ENVIRONMENT]

Before proceeding, verify the experiment ID and directory against the repository's current experiment catalog.

Do not assume that an experiment ID is available merely because it appears unused in a previous conversation.

# 2. Repository inspection

Before making changes:

1. Inspect the current repository structure.
2. Read `00-ADMIN/EXPERIMENT-TEMPLATE.md`.
3. Read this implementation template.
4. Read the complete experiment specification.
5. Inspect relevant shared DSP utilities and mathematical references.
6. Identify existing implementations that may be reusable.
7. Follow established naming conventions and directory organization.

Do not reorganize the repository or modify unrelated experiments.

# 3. Research requirements

Use the experiment specification as the authoritative description of the research.

Extract and identify:

- Research objective.
- Mathematical foundation.
- Hypothesis.
- Algorithms to investigate.
- Required inputs and outputs.
- Parameters.
- Expected measurements.
- Validation procedures.
- Edge cases.
- Implementation constraints.

Do not introduce additional algorithms or features unless they are necessary for the specified experiment.

If the specification contains an ambiguity that materially affects implementation, identify it before making assumptions.

# 4. Implementation principles

The purpose of implementation is to investigate and validate the experiment.

Follow these principles:

1. Prefer understandable implementations over unnecessary abstraction.
2. Preserve the mathematical meaning of the original algorithms.
3. Make important parameters accessible and documented.
4. Keep algorithms separate from visualization and interface code.
5. Avoid unnecessary dependencies.
6. Document numerical approximations and their limitations.
7. Handle invalid inputs, numerical instability, and edge cases explicitly.
8. Do not silently clamp, normalize, filter, or otherwise alter results unless specified.
9. Keep the implementation as small as reasonably possible.
10. Make the implementation reproducible.

Do not turn a research experiment into a finished commercial-style audio plugin unless explicitly requested.

# 5. Mathematical and DSP validation

Where applicable:

- Verify equations against their mathematical definitions.
- Compare analytical and numerical results.
- Test boundary conditions.
- Check for NaN and infinity.
- Check numerical precision and overflow.
- Verify deterministic behavior where applicable.
- Document sample-rate dependencies.
- Document buffer sizes and processing assumptions.
- Verify that output matches the intended algorithm.

Do not claim mathematical correctness simply because code compiles.

# 6. Visualization and measurement

Use the visualization and measurement tools appropriate to the experiment.

Where applicable, provide:

- Input and output waveforms.
- Transfer curves.
- Oscilloscope visualization.
- Frequency spectrum.
- Parameter measurements.
- Numerical error measurements.
- Processing logs.

Visualization must represent actual computed results.

Do not generate illustrative or fabricated measurements and present them as experimental data.

If a requested visualization cannot be implemented in the target environment, document the limitation.

# 7. Hardware and environment constraints

Follow the experiment's specified implementation target.

Consider:

- Available CPU resources.
- Available memory.
- Audio sample rate.
- Buffer size.
- Available libraries.
- Compiler and build-system availability.
- Hardware input/output limitations.
- Operating-system limitations.

Do not assume that a desktop implementation can be transferred directly to embedded hardware.

Keep hardware-specific code separate from reusable DSP algorithms whenever practical.

# 8. Testing

Perform the tests defined in the experiment specification.

For each test, report:

- What was tested.
- How it was tested.
- Expected behavior.
- Actual behavior.
- Pass/fail status.
- Any known limitations.

Distinguish between:

- Mathematical validation.
- Computational validation.
- Audio signal validation.
- Subjective listening observations.

Never invent listening observations. Actual listening evaluation must be performed separately.

If a test cannot be executed, report that it was not executed.

# 9. Documentation

Document the implementation within the experiment directory.

Include, as applicable:

- Implementation overview.
- Mathematical equations.
- Algorithm descriptions.
- Build instructions.
- Execution instructions.
- Parameters.
- Dependencies.
- Test procedures.
- Results.
- Known limitations.
- Future research opportunities.

Keep documentation consistent with the experiment's actual implementation state.

Do not mark an experiment as validated or completed unless the required work has actually been performed.

# 10. Shared resources

If an algorithm or utility is reusable across experiments:

1. Determine whether an equivalent shared utility already exists.
2. Avoid unnecessary duplication.
3. Consider adding genuinely reusable functionality to `02-SHARED-RESOURCES/DSP-UTILITIES`.
4. Document dependencies between the experiment and shared resources.
5. Do not move experiment-specific research into shared resources merely for organizational convenience.

Shared utilities should contain reusable functionality, not replace individual experiment records.

# 11. Git and repository safety

Before finishing:

- Inspect all modified files.
- Confirm that no unrelated files were changed.
- Confirm that the experiment catalog is consistent.
- Check documentation links and paths.
- Report all created, modified, and deleted files.

Do not commit or push changes unless explicitly instructed.

Never delete or overwrite existing research without explicit authorization.

# 12. Final implementation report

When implementation work is complete, provide a report containing:

### Experiment identification
- Assigned experiment ID.
- Experiment title.
- Experiment directory.

### Files
- Files created.
- Files modified.
- Files deleted, if explicitly authorized.

### Implementation
- Algorithms implemented.
- Mathematical methods used.
- Dependencies introduced.
- Target environment.

### Validation
- Tests executed.
- Test results.
- Numerical accuracy.
- Known issues.
- Tests not executed.

### Research status
- Implementation status.
- Validation status.
- Outstanding work.
- Recommended next steps.

### Repository status
- Whether the experiment catalog was updated.
- Whether changes were committed.
- Whether changes were pushed.

---

# 13. Experiment-specific implementation instructions

The following section contains instructions unique to the current experiment.

[INSERT EXPERIMENT-SPECIFIC IMPLEMENTATION INSTRUCTIONS HERE]

These instructions may specify:

- Additional algorithms.
- Special mathematical requirements.
- Specific input signals.
- Required output formats.
- Visualization requirements.
- Hardware-specific behavior.
- Additional testing procedures.

Experiment-specific instructions must not contradict the research specification without explicitly documenting the reason.

---

# 14. Execution mode

Select the requested mode when preparing the implementation instructions.

- **Documentation only:** Prepare or improve experiment documentation without implementing algorithms.
- **Reference implementation:** Build a minimal implementation for mathematical and computational validation.
- **DSP implementation:** Implement the algorithm in the specified DSP environment.
- **Hardware implementation:** Adapt and implement the algorithm for the specified hardware.
- **Full experiment:** Implement, visualize, measure, validate, and document the experiment.

If no mode is specified, follow the experiment's requirements and choose the smallest implementation that can answer its research questions.