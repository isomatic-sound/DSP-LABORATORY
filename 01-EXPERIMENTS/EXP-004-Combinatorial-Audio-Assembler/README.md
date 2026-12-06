# EXP-004: Combinatorial Audio Assembler

**DSP Laboratory | Research Experiment 004**

- **Status:** IN-PROGRESS
- **Implementation:** Python reference implemented; synthetic computational tests pass. Real recordings and listening evaluation remain pending.
- **Category:** Generative Audio / Combinatorics / Stochastic Systems
- **Primary concepts:** Combinations, permutations, pseudorandom number generation, sample-level audio manipulation

---

## 1. Research Objective

Investigate whether combinatorial mathematics and seeded pseudorandom selection can be used to automatically construct unique audio compositions from a pool of source recordings.

The experiment takes multiple recordings, divides them into smaller sample-level audio chunks, selects a subset of those chunks, arranges them into a sequence, and concatenates them into a new audio composition.

Each experiment run uses a random seed to determine its selections and arrangement.

Different seeds should produce different compositions. Identical seeds, inputs, and parameters must reproduce identical results.

The objective is to create an automated system for discovering unexpected audio material without manually composing every arrangement.

## 2. Mathematical Foundation

### 2.1 Combinations

Combinations determine which audio chunks are selected from the available pool.

The number of possible selections of r elements from n elements is:

C(n,r) = n! / (r!(n-r)!)

For example, selecting 8 chunks from a pool of 100 produces:

C(100,8) = 186,087,894,300 possible selections.

The order of selection does not matter when calculating combinations.

### 2.2 Permutations

After selecting a subset, permutations determine the playback order.

The number of possible arrangements of r selected elements is:

P(r,r) = r!

For 8 selected chunks:

8! = 40,320 possible arrangements.

### 2.3 Combined Possibilities

The total number of possible ordered selections is:

nPr = n! / (n-r)!

This represents the combined selection and ordering space.

The implementation must not enumerate every possible combination or permutation. It should generate one reproducible selection and arrangement using a seeded pseudorandom number generator.

## 3. Input Material

The system accepts a collection of source audio recordings.

Each recording is independently divided into smaller audio segments.

Every segment retains metadata identifying:

- Original recording.
- Original sample position.
- Segment index.
- Segment duration in samples.
- Sample rate.
- Channel count.

The segments are collected into one shared pool.

The first implementation should support fixed-duration segmentation, with the duration specified in samples or milliseconds.

For incomplete final segments, discard the remainder in the initial implementation.

All source recordings must use a compatible sample rate and channel configuration. Do not silently reinterpret sample data.

## 4. Processing Pipeline

1. Load source recordings.
2. Validate audio format and compatibility.
3. Divide recordings into fixed-duration chunks.
4. Assign each chunk a unique identifier.
5. Combine all chunks into a shared selection pool.
6. Use the seed to select r unique chunks without replacement.
7. Randomly permute the selected chunks.
8. Concatenate the chunks into a single output buffer.
9. Export the resulting composition.
10. Save experiment metadata for reproducibility.

## 5. Parameters

| Parameter | Description |
|---|---|
| Random Seed | Determines reproducible random decisions |
| Source Recordings | Input audio files |
| Chunk Duration | Length of each segment |
| Selection Count | Number of chunks selected |
| Selection Mode | Random selection without replacement |
| Ordering Mode | Random permutation |
| Crossfade | Optional transition processing, initially disabled |
| Output Format | WAV |
| Output Filename | Generated composition identifier |

Parameters must be adjustable without modifying source code.

## 6. Randomness and Reproducibility

Use a deterministic pseudorandom number generator with an explicitly recorded seed.

Use an unbiased sampling algorithm to select chunks without replacement.

Use the Fisher-Yates shuffle algorithm to determine playback order.

The following must always hold:

- Identical seed, source recordings, parameters, and algorithm version produce identical output.
- Different seeds can produce different selections and arrangements.
- No chunk may be selected more than once in a single run.
- Selection and ordering must be independently testable.
- The random number generator must not depend on system time or nondeterministic external state.

The seed must be saved with every experiment result.

## 7. Audio Construction

The initial implementation concatenates selected chunks directly.

Do not introduce normalization, compression, filtering, time stretching, pitch shifting, or other audio processing in the baseline experiment.

Preserve the original sample values.

The output duration should equal:

T = r × L

Where:

- T = total output duration in samples.
- r = number of selected chunks.
- L = samples per chunk.

Optional crossfading may be explored in a later iteration.

## 8. Experimental Questions

1. How does changing the selection count affect the resulting compositions?
2. How does chunk duration affect perceived musical continuity?
3. How different are outputs generated from neighboring seeds?
4. How frequently do different seeds produce the same selection?
5. How does the number of source recordings affect compositional diversity?
6. What happens when source recordings have very different sonic characteristics?
7. Can constraints on source representation create more interesting results?
8. How does random ordering affect perceived rhythm and structure?

## 9. Test Requirements

### Mathematical Tests

- Verify combination counts for small known values.
- Verify permutation counts for small known values.
- Verify that selection never contains duplicate chunk identifiers.
- Verify that selection count never exceeds pool size.

### Randomness Tests

- Same seed produces the same selection.
- Same seed produces the same permutation.
- Different seeds can produce different results.
- Fisher-Yates produces valid permutations without duplicate or missing elements.

### Audio Tests

- Correct output sample count.
- Correct output sample rate.
- Correct channel count.
- Correct chunk boundaries.
- Correct source sample values.
- Correct WAV export and reload.

### Reproducibility Tests

Run the same experiment twice using identical inputs and settings. Compare the resulting audio buffers sample by sample.

They must match exactly.

## 10. Output and Documentation

Each run should produce:

- Rendered WAV file.
- Seed.
- Source recording manifest.
- Chunk duration.
- Total available chunks.
- Selection count.
- Selected chunk identifiers.
- Final playback order.
- Algorithm version.
- Experiment parameters.

Results should be stored in the DSP Laboratory results directory.

## 11. Future Research

The following are deliberately outside the initial implementation:

- Randomized chunk boundaries.
- Variable chunk durations.
- Reverse playback.
- Random silence insertion.
- Random gain.
- Overlapping segments.
- Crossfades.
- Multiple simultaneous audio streams.
- Source-specific selection constraints.
- Weighted probability distributions.
- Recursive assembly.
- Hierarchical combinations.
- Multi-stage permutation systems.

Each could become an independent experiment or an extension of this one.

## 12. Research Principle

The system should generate material rather than attempt to make musical decisions on behalf of the researcher.

The algorithm determines the arrangement. The researcher listens, evaluates, documents, and discovers.

The experiment is successful when its outputs are reproducible, mathematically valid, and capable of generating interesting audio material from ordinary source recordings.

## Implementation documentation

See [IMPLEMENTATION.md](IMPLEMENTATION.md) for architecture, supported WAV formats, execution instructions, test results, and limitations. The research specification above remains the authority for experiment scope.
