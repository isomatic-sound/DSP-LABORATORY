"""Minimal deterministic IEEE float32 mono WAV read/write helpers."""

from pathlib import Path
import struct

import numpy as np


_FORMAT_FLOAT = 3


def write_float32_wav(path: str | Path, samples: np.ndarray, sample_rate: int) -> None:
    """Write a mono IEEE-float WAV with no metadata or sample processing."""
    values = np.asarray(samples)
    if values.ndim != 1 or values.dtype != np.dtype(np.float32):
        raise TypeError("WAV output requires a one-dimensional float32 array")
    if sample_rate <= 0:
        raise ValueError("sample rate must be positive")
    payload = values.astype("<f4", copy=False).tobytes(order="C")
    fmt = struct.pack("<HHIIHH", _FORMAT_FLOAT, 1, sample_rate, sample_rate * 4, 4, 32)
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt
    chunks += b"data" + struct.pack("<I", len(payload)) + payload
    riff_size = 4 + len(chunks)
    Path(path).write_bytes(b"RIFF" + struct.pack("<I", riff_size) + b"WAVE" + chunks)


def read_float32_wav(path: str | Path) -> tuple[np.ndarray, int]:
    """Read a mono IEEE-float WAV and return float32 samples and sample rate."""
    blob = Path(path).read_bytes()
    if len(blob) < 12 or blob[:4] != b"RIFF" or blob[8:12] != b"WAVE":
        raise ValueError("file is not a RIFF/WAVE file")
    offset = 12
    fmt = None
    payload = None
    while offset + 8 <= len(blob):
        chunk_id = blob[offset:offset + 4]
        chunk_size = struct.unpack_from("<I", blob, offset + 4)[0]
        start = offset + 8
        end = start + chunk_size
        if end > len(blob):
            raise ValueError("truncated WAV chunk")
        if chunk_id == b"fmt ":
            if chunk_size < 16:
                raise ValueError("invalid WAV format chunk")
            fmt = struct.unpack_from("<HHIIHH", blob, start)
        elif chunk_id == b"data":
            payload = blob[start:end]
        offset = end + (chunk_size & 1)

    if fmt is None or payload is None:
        raise ValueError("WAV is missing a format or data chunk")
    audio_format, channels, sample_rate, _byte_rate, block_align, bits_per_sample = fmt
    if (audio_format, channels, block_align, bits_per_sample) != (_FORMAT_FLOAT, 1, 4, 32):
        raise ValueError("WAV must be mono IEEE float32")
    if len(payload) % 4:
        raise ValueError("float32 WAV data size is not sample-aligned")
    return np.frombuffer(payload, dtype="<f4").astype(np.float32, copy=True), sample_rate
