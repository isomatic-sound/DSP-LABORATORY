"""Exact sample and statistical validation for EXP-001."""

import hashlib
import struct
from collections.abc import Sequence

import numpy as np


def canonical_float32_bits(samples: np.ndarray) -> np.ndarray:
    """Return sample bit patterns as little-endian uint32 words."""
    values = np.asarray(samples)
    if values.dtype != np.dtype(np.float32) or values.ndim != 1:
        raise TypeError("expected a one-dimensional float32 array")
    return values.astype("<f4", copy=False).view("<u4")


def sample_multiset_equal(original: np.ndarray, permuted: np.ndarray) -> bool:
    """Compare exact float32 bit-pattern multisets, including signed zero."""
    a = canonical_float32_bits(original)
    b = canonical_float32_bits(permuted)
    return len(a) == len(b) and np.array_equal(np.sort(a), np.sort(b))


def canonical_permutation_bytes(permutation: Sequence[int]) -> bytes:
    """Serialize indices canonically as consecutive little-endian uint32 values."""
    if any(not 0 <= int(index) <= 0xFFFFFFFF for index in permutation):
        raise ValueError("permutation indices must fit unsigned 32-bit values")
    if not permutation:
        return b""
    return struct.pack(f"<{len(permutation)}I", *(int(index) for index in permutation))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def statistical_summary(samples: np.ndarray, histogram_bins: int = 128) -> dict:
    """Calculate order-independent float64 statistics and raw histogram counts."""
    values = np.asarray(samples)
    if values.dtype != np.dtype(np.float32) or values.ndim != 1:
        raise TypeError("expected a one-dimensional float32 array")
    if len(values) == 0:
        raise ValueError("statistics require at least one sample")
    ordered = np.sort(values.astype(np.float64))
    mean = float(np.sum(ordered, dtype=np.float64) / len(ordered))
    rms = float(np.sqrt(np.sum(ordered * ordered, dtype=np.float64) / len(ordered)))
    variance = float(np.sum((ordered - mean) ** 2, dtype=np.float64) / len(ordered))
    minimum = float(ordered[0])
    maximum = float(ordered[-1])
    counts, edges = np.histogram(ordered, bins=histogram_bins, range=(minimum, maximum))
    hist_digest = sha256_bytes(struct.pack(f"<{len(counts)}Q", *(int(v) for v in counts)))
    return {
        "sample_count": int(len(values)),
        "minimum": minimum,
        "maximum": maximum,
        "mean": mean,
        "rms": rms,
        "variance_population": variance,
        "histogram_bins": histogram_bins,
        "histogram_counts_sha256_u64le": hist_digest,
    }

def run_required_tests(samples: np.ndarray, permutation=None, permuted=None, inverse=None, reconstructed=None) -> list[dict[str, str]]:
    """Execute the ten specification checks and return their actual outcomes."""
    from permutation import apply_permutation, generate_permutation, inverse_permutation, validate_permutation

    values = np.asarray(samples)
    p = generate_permutation(len(values), seed=999, stream=54) if permutation is None else permutation
    y = apply_permutation(values, p) if permuted is None else permuted
    inv = inverse_permutation(p) if inverse is None else inverse
    restored = y[np.asarray(inv, dtype=np.int64)] if reconstructed is None else reconstructed
    records: list[dict[str, str]] = []

    def execute(test_id: str, check) -> None:
        try:
            detail = check()
            records.append({"id": test_id, "status": "PASS", "detail": str(detail)})
        except Exception as exc:  # preserve failure details in the run record
            records.append({"id": test_id, "status": "FAIL", "detail": f"{type(exc).__name__}: {exc}"})

    execute("TEST-001", lambda: f"length={len(p)}" if len(p) == 44100 else (_ for _ in ()).throw(AssertionError("expected 44100 indices")))
    execute("TEST-002", lambda: "all indices in [0, 44100)" if all(0 <= int(i) < 44100 for i in p) else (_ for _ in ()).throw(AssertionError("index out of range")))
    execute("TEST-003", lambda: f"unique_indices={len(set(p))}" if len(set(p)) == 44100 else (_ for _ in ()).throw(AssertionError("indices are not unique")))
    execute("TEST-004", lambda: "same seed and stream produced identical arrays" if p == generate_permutation(44100, 999, 54) else (_ for _ in ()).throw(AssertionError("repeat permutation differs")))
    execute("TEST-005", lambda: "seed 999 differs from seed 1000" if p != generate_permutation(44100, 1000, 54) else (_ for _ in ()).throw(AssertionError("different seeds produced equal arrays")))
    execute("TEST-006", lambda: "exact float32 bit-pattern multiset preserved" if sample_multiset_equal(values, y) else (_ for _ in ()).throw(AssertionError("sample multiset changed")))
    execute("TEST-007", lambda: "min/max/mean/RMS/variance/histogram summary identical" if statistical_summary(values) == statistical_summary(y) else (_ for _ in ()).throw(AssertionError("statistical summaries differ")))
    execute("TEST-008", lambda: "inverse restored all float32 bytes exactly" if values.tobytes() == restored.tobytes() else (_ for _ in ()).throw(AssertionError("inverse reconstruction differs")))

    def identity_check():
        sequential = np.arange(8, dtype=np.float32)
        p8 = generate_permutation(8, 999, 54)
        rendered = apply_permutation(sequential, p8)
        validate_permutation(p8, 8)
        if not sample_multiset_equal(sequential, rendered):
            raise AssertionError("sequential values were lost or duplicated")
        return "permuted [0..7] retains every value exactly once"

    execute("TEST-009", identity_check)

    def edge_check():
        for n in (0, 1, 2, 44100):
            edge_p = generate_permutation(n, 999, 54)
            validate_permutation(edge_p, n)
            edge_x = np.arange(n, dtype=np.float32)
            edge_y = apply_permutation(edge_x, edge_p)
            edge_inv = inverse_permutation(edge_p)
            edge_xr = edge_y[np.asarray(edge_inv, dtype=np.int64)]
            if edge_x.tobytes() != edge_xr.tobytes():
                raise AssertionError(f"inverse reconstruction failed for N={n}")
        return "N=0, 1, 2, and 44100 all passed generation and inverse checks"

    execute("TEST-010", edge_check)
    return records
