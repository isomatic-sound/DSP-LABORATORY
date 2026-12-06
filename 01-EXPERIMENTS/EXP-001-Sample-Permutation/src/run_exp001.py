"""Run EXP-001, export audio/analysis artifacts, and write a run record."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from analysis import histogram, normalized_autocorrelation, single_sided_spectrum, write_analysis_svg
from audio_io import read_float32_wav, write_float32_wav
from permutation import apply_permutation, generate_permutation, inverse_permutation
from validation import canonical_permutation_bytes, run_required_tests, sample_multiset_equal, sha256_bytes, sha256_file, statistical_summary

EXPERIMENT_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_RATE = 44100
INPUT_LENGTH = 44100
SEED = 999
STREAM = 54
OUTPUT_WAV_NAME = "permuted_440Hz_1s_float32.wav"
INPUT_FIXTURE_NAME = "input_440Hz_1s_float32.wav"


def make_reference_signal() -> np.ndarray:
    """Return x[n]=0.8*sin(2*pi*440*n/44100), cast once to float32."""
    n = np.arange(INPUT_LENGTH, dtype=np.float64)
    samples = 0.8 * np.sin(2.0 * np.pi * 440.0 * n / SAMPLE_RATE)
    return samples.astype(np.float32)


def _peak_spectrum(samples: np.ndarray) -> dict[str, float]:
    frequency, dbfs = single_sided_spectrum(samples, SAMPLE_RATE)
    if len(dbfs) > 1:
        index = int(np.argmax(dbfs[1:]) + 1)  # strongest non-DC bin
    else:
        index = 0
    return {"strongest_non_dc_frequency_hz": float(frequency[index]), "strongest_non_dc_level_dbfs": float(dbfs[index])}


def _autocorrelation_samples(samples: np.ndarray) -> dict[str, float]:
    values = normalized_autocorrelation(samples, max_lag=2048)
    wanted = (1, 2, 10, 100, 441, 2048)
    return {str(lag): float(values[lag]) for lag in wanted if lag < len(values)}


def _fixture_path() -> Path:
    return EXPERIMENT_ROOT / "fixtures" / INPUT_FIXTURE_NAME


def run_experiment(input_path: Path | None = None, output_dir: Path | None = None) -> dict:
    fixture = _fixture_path()
    if input_path is None:
        if not fixture.exists():
            fixture.parent.mkdir(parents=True, exist_ok=True)
            write_float32_wav(fixture, make_reference_signal(), SAMPLE_RATE)
        source_path = fixture
    else:
        source_path = input_path.resolve()
    output_root = EXPERIMENT_ROOT / "results" if output_dir is None else output_dir.resolve()
    output_root.mkdir(parents=True, exist_ok=True)

    original, sample_rate = read_float32_wav(source_path)
    if sample_rate != SAMPLE_RATE:
        raise ValueError(f"input sample rate must be {SAMPLE_RATE} Hz, got {sample_rate}")
    if len(original) != INPUT_LENGTH:
        raise ValueError(f"input must contain {INPUT_LENGTH} samples, got {len(original)}")
    if not np.isfinite(original).all():
        raise ValueError("input contains non-finite samples")

    permutation = generate_permutation(INPUT_LENGTH, seed=SEED, stream=STREAM)
    inverse = inverse_permutation(permutation)
    permuted = apply_permutation(original, permutation)
    reconstructed = permuted[np.asarray(inverse, dtype=np.int64)]
    tests = run_required_tests(original, permutation, permuted, inverse, reconstructed)

    if not sample_multiset_equal(original, permuted):
        raise AssertionError("sample preservation validation failed")
    if original.tobytes() != reconstructed.tobytes():
        raise AssertionError("inverse reconstruction validation failed")

    output_wav = output_root / OUTPUT_WAV_NAME
    permutation_file = output_root / "permutation_u32le.bin"
    analysis_file = output_root / "analysis.svg"
    record_file = output_root / "run_record.json"
    write_float32_wav(output_wav, permuted, SAMPLE_RATE)
    permutation_bytes = canonical_permutation_bytes(permutation)
    permutation_file.write_bytes(permutation_bytes)
    write_analysis_svg(analysis_file, original, permuted, SAMPLE_RATE)

    original_stats = statistical_summary(original)
    permuted_stats = statistical_summary(permuted)
    frequency, spectrum = single_sided_spectrum(original, SAMPLE_RATE)
    frequency_p, spectrum_p = single_sided_spectrum(permuted, SAMPLE_RATE)
    hist_x, hist_o = histogram(original)
    _hist_x_p, hist_p = histogram(permuted)
    record = {
        "EXPERIMENT_ID": "EXP-001",
        "EXPERIMENT_VERSION": "1.0.0",
        "GENERATED_UTC": datetime.now(timezone.utc).isoformat(),
        "SAMPLE_RATE": SAMPLE_RATE,
        "INPUT_LENGTH": INPUT_LENGTH,
        "INPUT_CHANNELS": 1,
        "INPUT_SAMPLE_FORMAT": "IEEE float32",
        "SEED": SEED,
        "PRNG": "PCG32 XSH-RR 64/32",
        "PRNG_STREAM": STREAM,
        "PRNG_MULTIPLIER": 6364136223846793005,
        "PRNG_INITIAL_INCREMENT": (STREAM << 1) | 1,
        "PRNG_INITIALIZATION": "state=0; increment=(stream<<1)|1; draw once; add seed modulo 2^64; draw once",
        "PRNG_OUTPUT": "oldstate; state=(oldstate*6364136223846793005+increment) mod 2^64; xorshifted=(((oldstate>>18)^oldstate)>>27) mod 2^32; rotation=oldstate>>59; output=rotate_right_32(xorshifted,rotation)",
        "BOUNDED_INTEGER_METHOD": "For exclusive bound b, threshold=(2^32 mod b); reject uint32 r while r<threshold; return r mod b. Fisher-Yates uses b=i+1, yielding j in [0,i].",
        "SHUFFLE_ALGORITHM": "Descending Fisher-Yates: initialize A[i]=i; for i=N-1 down to 1, draw j=randbelow(i+1), swap A[i],A[j].",
        "OUTPUT_MAPPING": "permuted[i] = original[permutation[i]]",
        "INTERPOLATION": "NONE",
        "NORMALIZATION": "NONE",
        "FILTERING": "NONE",
        "AMPLITUDE_MODIFICATION": "NONE",
        "INPUT_FILE": str(source_path.name),
        "INPUT_CHECKSUM_SHA256": sha256_file(source_path),
        "PERMUTATION_FILE": permutation_file.name,
        "PERMUTATION_ENCODING": "consecutive unsigned 32-bit indices, little-endian",
        "PERMUTATION_CHECKSUM_SHA256": sha256_bytes(permutation_bytes),
        "OUTPUT_FILE": output_wav.name,
        "OUTPUT_CHECKSUM_SHA256": sha256_file(output_wav),
        "ANALYSIS_FILE": analysis_file.name,
        "MIN_INPUT": original_stats["minimum"],
        "MAX_INPUT": original_stats["maximum"],
        "MEAN_INPUT": original_stats["mean"],
        "RMS_INPUT": original_stats["rms"],
        "VARIANCE_INPUT": original_stats["variance_population"],
        "MIN_OUTPUT": permuted_stats["minimum"],
        "MAX_OUTPUT": permuted_stats["maximum"],
        "MEAN_OUTPUT": permuted_stats["mean"],
        "RMS_OUTPUT": permuted_stats["rms"],
        "VARIANCE_OUTPUT": permuted_stats["variance_population"],
        "HISTOGRAM_COUNTS_IDENTICAL": bool(np.array_equal(hist_o, hist_p) and np.array_equal(hist_x, _hist_x_p)),
        "INVERSE_RECONSTRUCTION": "PASS: exact float32 byte-for-byte",
        "SAMPLE_PRESERVATION": "PASS: exact float32 bit-pattern multiset",
        "TEST_RESULTS": tests,
        "SPECTRUM_METHOD": "single-sided unwindowed 1-second FFT; amplitude normalized by sample count; displayed in dBFS",
        "ORIGINAL_STRONGEST_NON_DC_SPECTRAL_BIN": _peak_spectrum(original),
        "PERMUTED_STRONGEST_NON_DC_SPECTRAL_BIN": _peak_spectrum(permuted),
        "AUTOCORRELATION_METHOD": "mean-centered, non-circular linear autocorrelation via zero-padded FFT, normalized by lag 0",
        "ORIGINAL_NORMALIZED_AUTOCORRELATION": _autocorrelation_samples(original),
        "PERMUTED_NORMALIZED_AUTOCORRELATION": _autocorrelation_samples(permuted),
        "LISTENING_OBSERVATIONS": "Not performed; no listening result is claimed.",
        "KNOWN_LIMITATIONS": [
            "The specification did not supply an input audio file; a deterministic 1-second 440 Hz, amplitude-0.8 float32 sine fixture is used and archived.",
            "The permutation is single-channel only; stereo and multichannel behavior are outside EXP-001.",
            "The SVG analysis is a static view; waveform panel shows only the first 100 ms.",
            "The Python reference implementation is not a real-time audio callback or C++ port."
        ]
    }
    record_file.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the reproducible EXP-001 sample permutation experiment.")
    parser.add_argument("--input", type=Path, help="mono IEEE-float32 WAV with exactly 44,100 samples at 44.1 kHz")
    parser.add_argument("--output-dir", type=Path, help="artifact output directory (default: this experiment's artifacts folder)")
    args = parser.parse_args()
    record = run_experiment(args.input, args.output_dir)
    print(f"EXP-001 completed; input SHA-256: {record['INPUT_CHECKSUM_SHA256']}")
    print(f"Permutation SHA-256: {record['PERMUTATION_CHECKSUM_SHA256']}")
    print(f"Output WAV: {(EXPERIMENT_ROOT / 'results' / OUTPUT_WAV_NAME) if args.output_dir is None else args.output_dir.resolve() / OUTPUT_WAV_NAME}")
    print(f"Tests: {sum(t['status']=='PASS' for t in record['TEST_RESULTS'])}/{len(record['TEST_RESULTS'])} PASS")
    print(f"Run record: {(EXPERIMENT_ROOT / 'results' / 'run_record.json') if args.output_dir is None else args.output_dir.resolve() / 'run_record.json'}")
    return 0 if all(t["status"] == "PASS" for t in record["TEST_RESULTS"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
