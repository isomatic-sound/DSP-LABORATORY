# EXP-001 Implementation

Python reference implementation for the [Seed-Controlled Sample Permutation](README.md).

## Architecture

- [`../../02-SHARED-RESOURCES/DSP-UTILITIES/pcg32.py`](../../02-SHARED-RESOURCES/DSP-UTILITIES/pcg32.py) implements the shared PCG-XSH-RR 64/32 generator, seed/stream initialization, and unbiased bounded integers using rejection sampling.
- `src/permutation.py` contains descending Fisher–Yates, inverse generation, exact float32 rendering, and permutation checks.
- `src/audio_io.py` reads and writes mono IEEE-float32 WAV without converting the samples to integer PCM.
- `src/validation.py` checks exact sample bit patterns, statistics, canonical permutation bytes, hashes, and the ten experiment test cases.
- `src/analysis.py` computes the unwindowed FFT view, mean-centered linear autocorrelation, amplitude histogram, and SVG comparison sheet.
- `src/run_exp001.py` orchestrates the fixed seed-999/stream-54 run, renders audio, and writes a JSON run record.
- `tests/test_exp001.py` provides 15 executable unit tests.

## Run

```powershell
python -m pip install -r ../../requirements.txt
python -m unittest discover -s tests -v
python src/run_exp001.py
```

The runner defaults to the archived 44,100-sample float32 fixture in `fixtures/`. It accepts `--input` for a mono IEEE-float32 WAV with exactly 44,100 samples at 44.1 kHz, and `--output-dir` to select an artifact directory. Generated artifacts are in `results/` by default.

## Artifacts

- `fixtures/input_440Hz_1s_float32.wav`: deterministic single-channel input fixture.
- `results/permuted_440Hz_1s_float32.wav`: permuted output audio, IEEE float32 WAV.
- `results/permutation_u32le.bin`: 44,100 unsigned 32-bit indices in canonical little-endian order.
- `results/analysis.svg`: waveform, spectrum, amplitude distribution, and autocorrelation comparisons.
- `results/run_record.json`: exact parameters, checksums, statistics, spectrum/autocorrelation observations, and executed validation results.
- `results/test_results.txt`: captured output of the unit test run.

## Determinism and file format

The PRNG and bounded-integer algorithms are implemented in the shared [`pcg32.py`](../../02-SHARED-RESOURCES/DSP-UTILITIES/pcg32.py) and specified in the experiment record. The permutation checksum covers canonical little-endian uint32 indices. WAV checksums cover full RIFF files. The default fixture is archived so its exact float32 samples do not depend on the platform's sine implementation.

NumPy is the only external dependency. The SVG generator does not require Matplotlib or SciPy.
