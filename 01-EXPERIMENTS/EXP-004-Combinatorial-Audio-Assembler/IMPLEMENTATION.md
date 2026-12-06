# EXP-004 — Combinatorial Audio Assembler

Python reference implementation for the EXP-004 research specification in [README.md](README.md). This document describes implementation details; the research specification remains the authority for the research objective.

## Architecture

- [`../../02-SHARED-RESOURCES/DSP-UTILITIES/pcg32.py`](../../02-SHARED-RESOURCES/DSP-UTILITIES/pcg32.py): shared PCG32 XSH-RR 64/32 and unbiased bounded integers.
- `src/combinatorics.py`: combination/permutation counts, sampling without replacement, and playback shuffle.
- `src/audio_io.py`: RIFF/WAVE PCM and IEEE-float source reader plus float64 WAV writer.
- `src/chunks.py`: source validation, sample-frame segmentation, and recording manifest.
- `src/assembly.py`: exact concatenation of selected chunks.
- `src/metadata.py`: JSON sidecar generation.
- `src/run_exp004.py`: orchestration and command-line interface.
- `tests/test_exp004.py`: synthetic-only automated tests.
- `examples/run_synthetic_demo.py`: small end-to-end reproducibility demonstration.

## Mathematical and random algorithms

For a pool of `n` chunks and requested selection size `r`, the number of unordered selections is `C(n,r) = n!/(r!(n-r)!)`; the number of playback orders is `r!`. These counts are calculated with Python's exact integer `math.comb` and `math.perm`; the implementation does not enumerate the combination space.

Selection uses a partial Fisher–Yates procedure. Initialize `indices = [0, ..., n-1]`; for `i` from `0` through `r-1`, draw `j = i + bounded(n-i)`, swap `indices[i]` and `indices[j]`, and return the first `r` entries. This uses `O(n)` index storage and `r` bounded draws, and selects each size-`r` subset uniformly. The selected list is then copied and shuffled with descending Fisher–Yates: for `i = r-1` down to `1`, draw `j = bounded(i+1)` and swap positions `i` and `j`.

Both operations consume one continuous PCG32 stream: selection first, then playback shuffle. PCG32 uses a 64-bit state, multiplier `6364136223846793005`, and XSH-RR output. For seed `s` and stream `q` (default `54`), initialize `state=0`, set `increment=((q << 1) | 1) mod 2^64`, advance once, add `s` modulo `2^64`, then advance once more. Each output advances with `state=(oldstate*multiplier+increment) mod 2^64`; let `x=(((oldstate >> 18) xor oldstate) >> 27) mod 2^32`, `rot=oldstate >> 59`, and return `rotr32(x, rot)`. To produce an unbiased integer below `b` (`1 <= b <= 2^32`), set `threshold=2^32 mod b`, draw 32-bit values until `value >= threshold`, and return `value mod b`. The stream policy and algorithm version are recorded in each JSON sidecar.

## Audio behavior

Inputs must be uncompressed RIFF/WAVE PCM (8/16/24/32-bit) or IEEE float (32/64-bit), including WAVE_FORMAT_EXTENSIBLE with those subformats. PCM integers are decoded to float64 using conventional signed normalization; IEEE float32 widens exactly to float64 and float64 is retained. Files must have valid frame alignment, finite samples, positive rate/channel count, and matching sample rate and channel count across recordings. The implementation rejects compressed and RF64 files. Differing PCM bit depths are accepted because each format is explicitly decoded to the common float64 representation.

All internal boundaries are sample-frame counts. Each recording is split independently into full fixed-size chunks; an incomplete tail is discarded and reported in metadata. Chunks retain source ID, file reference, index, and half-open source sample interval. Output is a concatenation with no gain, normalization, fades, interpolation, or other processing. WAV output uses IEEE float64 to retain the decoded buffer values exactly. The adjacent JSON records source manifests and checksums, RNG/algorithm parameters, selected IDs, selection and playback orders, output format, frame count, duration, and output checksum.

## Run

Requires Python 3.10+ and NumPy (`python -m pip install -r ../../requirements.txt`). Run from this experiment directory:

```powershell
python src/run_exp004.py --source room-a=C:\audio\room-a.wav --source room-b=C:\audio\room-b.wav --seed 999 --chunk-samples 22050 --selection-count 8 --output C:\audio\exp004.wav
```

`--chunk-samples` is the exact chunk length in frames. The same seed, ordered source arguments, source bytes, parameters, and algorithm version reproduce the same output buffer. The output WAV and same-stem `.json` sidecar must not already exist; outputs are never overwritten.

Run the self-contained synthetic demonstration (it creates no external-input dependency):

```powershell
python examples/run_synthetic_demo.py --output results/synthetic-e2e/exp004-demo.wav
```

Run tests with:

```powershell
python -m unittest discover -s tests -v
```

All automated tests use in-memory data or temporary synthetic WAVs; no recordings are needed.

## Validation and limitations

Tests cover segmentation and tail discard, mathematical counts, unique selection, random permutations, same/different seeds, exact concatenation/sample preservation, PCM16 reading, float64 WAV round-trip, metadata, compatibility validation, and end-to-end WAV/metadata reproducibility. The synthetic demo also compares repeated-seed buffers and a different-seed buffer.

This reference version supports RIFF/WAVE rather than compressed formats or RF64, and emits float64 WAV rather than preserving the input integer encoding. It does not provide a GUI, audition controls, musical constraints, crossfades, or subjective listening analysis. Different seeds can produce the same output by chance; they are not guaranteed to differ for every input/pool. Future-research features in the specification remain unimplemented.
