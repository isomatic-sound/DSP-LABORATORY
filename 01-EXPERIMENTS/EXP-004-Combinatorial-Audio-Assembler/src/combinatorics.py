"""Combination counts, without-replacement index selection, and permutation."""

from math import comb, perm
from pathlib import Path
import sys
from typing import Sequence, TypeVar

# Keep the experiment CLI directly runnable with the shared canonical PRNG.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "02-SHARED-RESOURCES" / "DSP-UTILITIES"))
from pcg32 import PCG32

T = TypeVar("T")


def combination_count(n: int, r: int) -> int:
    if not isinstance(n, int) or not isinstance(r, int) or n < 0 or r < 0 or r > n:
        raise ValueError("require integers with 0 <= r <= n")
    return comb(n, r)


def permutation_count(n: int, r: int) -> int:
    if not isinstance(n, int) or not isinstance(r, int) or n < 0 or r < 0 or r > n:
        raise ValueError("require integers with 0 <= r <= n")
    return perm(n, r)


def select_unique_indices(pool_size: int, selection_count: int, rng: PCG32) -> list[int]:
    """Select r distinct pool indices by a partial Fisher-Yates selection.

    Only r random draws are used; the combination space is never enumerated.
    The returned order is selection order. The caller separately shuffles it
    for playback order using the same continuing RNG stream.
    """
    if not isinstance(pool_size, int) or pool_size < 0:
        raise ValueError("pool_size must be a non-negative integer")
    if not isinstance(selection_count, int) or not 0 <= selection_count <= pool_size:
        raise ValueError("selection_count must be in [0, pool_size]")
    indices = list(range(pool_size))
    for i in range(selection_count):
        j = i + rng.bounded_uint(pool_size - i)
        indices[i], indices[j] = indices[j], indices[i]
    return indices[:selection_count]


def fisher_yates(items: Sequence[T], rng: PCG32) -> list[T]:
    """Return a shuffled copy using descending Fisher-Yates."""
    result = list(items)
    for i in range(len(result) - 1, 0, -1):
        j = rng.bounded_uint(i + 1)
        result[i], result[j] = result[j], result[i]
    return result
