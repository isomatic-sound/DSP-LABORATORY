# EXP-001 — Seed-Controlled Sample Permutation

- **Experiment ID:** EXP-001
- **Status:** IN-PROGRESS
- **Implementation status:** Implemented; 15 unit tests and computational validations pass. Listening has not been performed.
- **Type:** Deterministic full sample reordering
- **Sample rate / length:** 44,100 Hz / 44,100 samples
- **Seed / stream:** 999 / 54
- **Algorithm:** PCG32 XSH-RR 64/32 with descending Fisher–Yates

## Objective and mathematical definition

Investigate how rearranging individual samples affects a finite discrete-time audio signal while preserving its exact sample multiset. For `x[n]`, `0 ≤ n < N`, let `π` be a bijection over `[0,N)`. The output-to-input mapping is

```text
y[i] = x[π(i)]
```

For this experiment, `N = 44,100`. No interpolation, filtering, normalization, or amplitude modification is applied.

## Input signal

The specification supplied no input file. The archived fixture is a deterministic mono, IEEE-float32, one-second 440 Hz sine:

```text
x[n] = float32(0.8 * sin(2π * 440 * n / 44100)), n = 0..44099
```

The sine is evaluated in float64 and cast once to float32. The fixture WAV is the byte-level source of truth; archiving it avoids relying on identical platform sine implementations. Every comparison uses this same input and its permuted output.

## Exact PRNG and bounded integer algorithm

The generator is PCG-XSH-RR 64/32. State arithmetic is modulo `2^64`; outputs are modulo `2^32`. Given seed `999`, stream `54`:

```text
state = 0
increment = (stream << 1) | 1 = 109
advance once
state = (state + seed) mod 2^64
advance once
```

For each output, retain `oldstate`, then update and transform:

```text
state = (oldstate * 6364136223846793005 + increment) mod 2^64
xorshifted = (((oldstate >> 18) XOR oldstate) >> 27) mod 2^32
rotation = oldstate >> 59
output = rotate_right_32(xorshifted, rotation)
rotate_right_32(v,r) = ((v >> r) | (v << ((-r) & 31))) mod 2^32
```

For an exclusive bound `b` (`1 ≤ b ≤ 2^32`), rejection sampling uses `threshold = 2^32 mod b`; draw uint32 `r` until `r ≥ threshold`, then return `r mod b`. This removes modulo bias. The unit suite checks the reference output vector for seed `42`, stream `54`, and explicitly exercises the rejection path.

## Shuffle, rendering, and inverse

Initialize `A = [0,1,...,N-1]`. For `i = N-1` down to `1`, draw `j = randbelow(i+1)` (so `j ∈ [0,i]`) and swap `A[i]` and `A[j]`. The array is the output-to-input mapping. Build `inverse[A[i]] = i`. Render `y[i] = x[A[i]]`; reconstruct `x[j] = y[inverse[j]]`.

## Implementation and execution

Code, tests, fixtures, and outputs are kept in this experiment directory. Components are separate: the shared [`pcg32.py`](../../02-SHARED-RESOURCES/DSP-UTILITIES/pcg32.py), `src/permutation.py`, `src/audio_io.py`, `src/validation.py`, `src/analysis.py`, and `src/run_exp001.py`; tests are in `tests/test_exp001.py`. NumPy is the only external dependency. The WAV writer emits mono IEEE float32; it does not quantize to integer PCM. See [implementation details](IMPLEMENTATION.md).

```powershell
python -m pip install -r ../../requirements.txt
python -m unittest discover -s tests -v
python src/run_exp001.py
```

The runner uses the archived fixture by default. `--input` accepts only finite mono IEEE-float32 WAV at 44.1 kHz with exactly 44,100 samples; `--output-dir` selects another output folder. The runner writes a JSON run record and executes the ten specification validations. Default results are written in `results/`.

## Exported artifacts and checksums

Input/output WAV checksums cover each complete RIFF file. The permutation checksum covers its canonical 44,100 little-endian uint32 indices (176,400 bytes). SHA-256 values from the validated run:

| Artifact | Relative path | SHA-256 |
|---|---|---|
| Input | `fixtures/input_440Hz_1s_float32.wav` | `e5a9ea027d5e8de3fcf7bfa8faa3a6de83d52772366e7bf0f4269d0ad87a2302` |
| Permutation | `results/permutation_u32le.bin` | `6da28e46a0192f95c925a8b7f3d9274ef94d008b17c5c1b50963efba70b4caa9` |
| Permuted audio | `results/permuted_440Hz_1s_float32.wav` | `faa8db910d79bc304f6f2c251bc47efe9617831d6ada9c1681211386948298f0` |

`results/analysis.svg` plots both waveforms (first 100 ms), their full-record unwindowed spectra, the shared 128-bin amplitude distributions, and mean-centered linear autocorrelations through lag 2,048. `results/run_record.json` holds all parameters, checksums, statistics, analysis details, and test statuses. `results/test_results.txt` preserves the unit-test output.

## Executed tests

The ten specification tests all passed in the run record: length, range, uniqueness, repeated-seed reproducibility, different-seed result, exact sample preservation, min/max/mean/RMS/variance/histogram preservation, byte-exact inverse reconstruction, sequential values `[0..7]`, and edge lengths `N=0,1,2,44100`.

The independent unit suite also passed all 15 tests (`Ran 15 tests ... OK`), including a PCG reference vector, rejection-sampling behavior, invalid bounds and permutations, canonical byte encoding, and float32 WAV round-trip. Repeated full runs produced identical input, permutation, output-WAV, and SVG checksums. The SVG parsed as well-formed XML.

## Measured results and research observations

Exact float32 sample bit patterns, sample count, extrema, mean, RMS, variance, and histogram were preserved; inverse reconstruction matched every original byte. For this one-second sine fixture:

| Measurement | Original | Permuted |
|---|---:|---:|
| Minimum / maximum | -0.7999997735 / 0.7999997735 | -0.7999997735 / 0.7999997735 |
| Mean | 4.124692525e-17 | 4.124692525e-17 |
| RMS | 0.5656854243 | 0.5656854243 |
| Population variance | 0.3199999993 | 0.3199999993 |
| Strongest non-DC FFT bin | 440 Hz, -1.9382 dBFS | 10,932 Hz, -35.5190 dBFS |
| Normalized autocorrelation, lag 1 | 0.9980356644 | 0.0092161675 |
| Normalized autocorrelation, lag 100 | 0.9976260147 | 0.0031585863 |

The FFT is unwindowed over the one-second record; single-sided amplitude is divided by sample count and displayed in dBFS. Autocorrelation is mean-centered, linear (zero-padded FFT), and normalized by lag zero. These are analysis conventions only and do not modify the audio. The observed spectrum and temporal-correlation changes apply to this fixture and seed. **Listening:** not performed; no perceptual result is claimed.

## Known limitations and open questions

- No supplied musical or speech recording was available; results use the archived synthetic test tone.
- Only a single-channel, whole-buffer Python reference is implemented. Streaming, stereo, real-time callback integration, and a C++ port remain outside this implementation.
- The SVG is static; the waveform panel displays the first 100 ms.
- Listening review remains open. How do other seeds and input amplitude distributions affect texture? Does any source pitch remain identifiable? What descriptors correlate with later listening observations? How does the same permutation compare across unrelated signals?
- Block, partial, multichannel, replacement, recursive, repeated-pass, and constrained permutations remain separate future experiments and are not implemented.

## References

- User-provided EXP-001 specification (2026-12-05).
- Melissa E. O'Neill, [Using the Minimal C Implementation](https://www.pcg-random.org/using-pcg-c-basic.html), PCG initialization, output, and bounded generation.
- Melissa E. O'Neill, [PCG Library minimal implementation](https://www.pcg-random.org/download.html).
