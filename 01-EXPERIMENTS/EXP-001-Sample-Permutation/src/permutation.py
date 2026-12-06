"""Permutation generation, inversion, and exact sample reordering."""

from collections.abc import Sequence
from pathlib import Path
import sys

import numpy as np

# Keep this experiment directly runnable while sharing the canonical PRNG.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "02-SHARED-RESOURCES" / "DSP-UTILITIES"))
from pcg32 import PCG32


def generate_permutation(length: int, seed: int = 999, stream: int = 54) -> list[int]:
    """Build a descending Fisher-Yates output-to-input index permutation."""
    if length < 0:
        raise ValueError("length cannot be negative")
    if length > (1 << 32):
        raise ValueError("PCG32 bounded generation supports at most 2**32 indices")

    indices = list(range(length))
    rng = PCG32(seed=seed, stream=stream)
    for i in range(length - 1, 0, -1):
        j = rng.bounded_uint(i + 1)  # exclusive bound i+1 gives j in [0, i]
        indices[i], indices[j] = indices[j], indices[i]
    return indices


def validate_permutation(permutation: Sequence[int], length: int | None = None) -> None:
    """Raise ValueError unless values form a bijection over range(len(p))."""
    n = len(permutation) if length is None else length
    if len(permutation) != n:
        raise ValueError(f"permutation length {len(permutation)} does not match {n}")
    if any(not isinstance(value, (int, np.integer)) for value in permutation):
        raise ValueError("permutation indices must be integers")
    if any(value < 0 or value >= n for value in permutation):
        raise ValueError("permutation index is outside the valid range")
    if len(set(int(value) for value in permutation)) != n:
        raise ValueError("permutation indices must be unique")


def inverse_permutation(permutation: Sequence[int]) -> list[int]:
    """Return inv such that inv[permutation[i]] == i."""
    validate_permutation(permutation)
    inverse = [0] * len(permutation)
    for output_index, input_index in enumerate(permutation):
        inverse[int(input_index)] = output_index
    return inverse


def apply_permutation(samples: np.ndarray, permutation: Sequence[int]) -> np.ndarray:
    """Return samples[permutation] without changing the float32 sample values."""
    values = np.asarray(samples)
    if values.ndim != 1:
        raise ValueError("input must be a single-channel one-dimensional array")
    if values.dtype != np.dtype(np.float32):
        raise TypeError("input samples must be float32")
    validate_permutation(permutation, len(values))
    if not np.isfinite(values).all():
        raise ValueError("input samples must be finite float32 values")
    indices = np.asarray(permutation, dtype=np.int64)
    return values[indices].copy()


def reconstruct_original(permuted: np.ndarray, inverse: Sequence[int]) -> np.ndarray:
    """Restore x from y where y[i]=x[p[i]], using inverse[p[i]]=i."""
    values = np.asarray(permuted)
    if values.ndim != 1:
        raise ValueError("permuted input must be one-dimensional")
    validate_permutation(inverse, len(values))
    return values[np.asarray(inverse, dtype=np.int64)].copy()
