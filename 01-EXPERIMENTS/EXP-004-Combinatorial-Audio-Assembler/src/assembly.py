"""Concatenate selected fixed-size chunks without sample processing."""

import numpy as np

from chunks import AudioChunk


def concatenate_chunks(chunks: list[AudioChunk], chunk_duration_samples: int, sample_rate: int, channels: int) -> np.ndarray:
    if chunk_duration_samples < 1 or sample_rate < 1 or channels < 1:
        raise ValueError("chunk duration, sample rate, and channel count must be positive")
    if not chunks:
        return np.empty((0, channels), dtype=np.float64)
    blocks = []
    for chunk in chunks:
        if chunk.sample_rate != sample_rate or chunk.channels != channels:
            raise ValueError("selected chunks have incompatible audio formats")
        if chunk.samples.dtype != np.dtype(np.float64):
            raise TypeError("chunk samples must be float64 decoded source values")
        if chunk.samples.shape != (chunk_duration_samples, channels):
            raise ValueError("selected chunk does not match the fixed chunk duration")
        blocks.append(chunk.samples)
    return np.concatenate(blocks, axis=0)
