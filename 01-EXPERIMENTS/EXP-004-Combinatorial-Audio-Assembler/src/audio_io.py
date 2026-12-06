"""RIFF/WAVE input decoding and IEEE-float64 output without audio processing."""

from dataclasses import dataclass
import hashlib
from pathlib import Path
import struct
import uuid

import numpy as np

PCM_GUID = uuid.UUID("00000001-0000-0010-8000-00aa00389b71")
FLOAT_GUID = uuid.UUID("00000003-0000-0010-8000-00aa00389b71")


@dataclass(frozen=True)
class WavData:
    samples: np.ndarray  # float64, shape (frames, channels)
    sample_rate: int
    channels: int
    source_encoding: str
    sha256: str


def _parse_wave_format(fmt: bytes):
    if len(fmt) < 16:
        raise ValueError("WAV fmt chunk is shorter than 16 bytes")
    audio_format, channels, sample_rate, byte_rate, block_align, bits = struct.unpack_from("<HHIIHH", fmt)
    extensible = audio_format == 0xFFFE
    if extensible:
        if len(fmt) < 40:
            raise ValueError("WAVE_FORMAT_EXTENSIBLE fmt chunk is incomplete")
        extension_size, valid_bits = struct.unpack_from("<HH", fmt, 16)
        if extension_size < 22:
            raise ValueError("WAVE_FORMAT_EXTENSIBLE extension is too short")
        subformat = uuid.UUID(bytes_le=fmt[24:40])
        if subformat == PCM_GUID:
            audio_format = 1
        elif subformat == FLOAT_GUID:
            audio_format = 3
        else:
            raise ValueError(f"unsupported WAVE_FORMAT_EXTENSIBLE subtype {subformat}")
        if valid_bits not in (0, bits):
            raise ValueError("valid bits must equal container bits for this implementation")
    if audio_format not in (1, 3):
        raise ValueError(f"unsupported WAV encoding code {audio_format}; use PCM or IEEE float")
    if channels < 1 or sample_rate < 1:
        raise ValueError("WAV must declare positive channel count and sample rate")
    if audio_format == 1 and bits not in (8, 16, 24, 32):
        raise ValueError("PCM WAV must use 8, 16, 24, or 32 bits per sample")
    if audio_format == 3 and bits not in (32, 64):
        raise ValueError("IEEE-float WAV must use 32 or 64 bits per sample")
    bytes_per_sample = bits // 8
    expected_align = channels * bytes_per_sample
    if block_align != expected_align or byte_rate != sample_rate * block_align:
        raise ValueError("WAV byte rate or block alignment is inconsistent")
    label = ("PCM" if audio_format == 1 else "IEEE float") + f" {bits}-bit" + (" extensible" if extensible else "")
    return audio_format, channels, sample_rate, block_align, bits, label


def _decode_samples(payload: bytes, audio_format: int, channels: int, bits: int) -> np.ndarray:
    if audio_format == 1 and bits == 8:
        values = np.frombuffer(payload, dtype=np.uint8).astype(np.int16)
        decoded = (values.astype(np.float64) - 128.0) / 128.0
    elif audio_format == 1 and bits == 16:
        values = np.frombuffer(payload, dtype="<i2").astype(np.float64)
        decoded = values / 32768.0
    elif audio_format == 1 and bits == 24:
        bytes_ = np.frombuffer(payload, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        values = bytes_[:, 0] | (bytes_[:, 1] << 8) | (bytes_[:, 2] << 16)
        negative = (values & 0x800000) != 0
        values[negative] -= 1 << 24
        decoded = values.astype(np.float64) / 8388608.0
    elif audio_format == 1 and bits == 32:
        values = np.frombuffer(payload, dtype="<i4").astype(np.float64)
        decoded = values / 2147483648.0
    elif bits == 32:
        decoded = np.frombuffer(payload, dtype="<f4").astype(np.float64)
    else:
        decoded = np.frombuffer(payload, dtype="<f8").astype(np.float64)
    if len(decoded) % channels:
        raise ValueError("WAV sample data does not contain complete frames")
    frames = decoded.reshape((-1, channels))
    if not np.isfinite(frames).all():
        raise ValueError("WAV contains non-finite audio samples")
    return frames.copy()


def read_wav(path: str | Path) -> WavData:
    """Read uncompressed RIFF/WAVE PCM or IEEE-float audio into float64.

    Integer PCM is decoded to its conventional normalized range [-1, 1).
    Float32 values widen exactly to float64; float64 values are retained.
    """
    path = Path(path)
    raw = path.read_bytes()
    if len(raw) < 12 or raw[:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError("source must be a RIFF/WAVE file")
    riff_end = struct.unpack_from("<I", raw, 4)[0] + 8
    if riff_end > len(raw) or riff_end < 12:
        raise ValueError("RIFF size is truncated or invalid")
    offset = 12
    fmt = None
    data_chunks = []
    while offset + 8 <= riff_end:
        chunk_id = raw[offset:offset + 4]
        chunk_size = struct.unpack_from("<I", raw, offset + 4)[0]
        start = offset + 8
        end = start + chunk_size
        if end > riff_end:
            raise ValueError("WAV chunk extends beyond RIFF boundary")
        if chunk_id == b"fmt ":
            fmt = raw[start:end]
        elif chunk_id == b"data":
            data_chunks.append(raw[start:end])
        offset = end + (chunk_size & 1)
    if fmt is None or not data_chunks:
        raise ValueError("WAV must contain fmt and data chunks")
    audio_format, channels, sample_rate, block_align, bits, label = _parse_wave_format(fmt)
    payload = b"".join(data_chunks)
    if len(payload) % block_align:
        raise ValueError("WAV data length is not frame-aligned")
    samples = _decode_samples(payload, audio_format, channels, bits)
    return WavData(samples, sample_rate, channels, label, hashlib.sha256(raw).hexdigest())


def encode_float64_wav(samples: np.ndarray, sample_rate: int) -> bytes:
    values = np.asarray(samples)
    if values.ndim != 2 or values.dtype != np.dtype(np.float64):
        raise TypeError("output samples must be a 2-D float64 array (frames, channels)")
    frames, channels = values.shape
    if sample_rate < 1 or channels < 1:
        raise ValueError("sample rate and channel count must be positive")
    if not np.isfinite(values).all():
        raise ValueError("output contains non-finite samples")
    payload = np.ascontiguousarray(values.astype("<f8", copy=False)).tobytes()
    fmt = struct.pack("<HHIIHH", 3, channels, sample_rate, sample_rate * channels * 8, channels * 8, 64)
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt
    chunks += b"data" + struct.pack("<I", len(payload)) + payload
    riff_size = 4 + len(chunks)
    if riff_size > 0xFFFFFFFF:
        raise ValueError("output exceeds RIFF/WAVE 32-bit size limit")
    return b"RIFF" + struct.pack("<I", riff_size) + b"WAVE" + chunks


def write_float64_wav(path: str | Path, samples: np.ndarray, sample_rate: int) -> str:
    """Write float64 WAV exclusively; refuse to overwrite an existing file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = encode_float64_wav(samples, sample_rate)
    with path.open("xb") as stream:
        stream.write(encoded)
    return hashlib.sha256(encoded).hexdigest()
