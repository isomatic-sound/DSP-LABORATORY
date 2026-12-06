from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable

import numpy as np

from audio_io import read_wav

_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


@dataclass(frozen=True)
class SourceRecording:
    recording_id: str
    file_reference: str
    samples: np.ndarray
    sample_rate: int
    channels: int
    source_encoding: str
    sha256: str

    @property
    def frame_count(self) -> int:
        return int(self.samples.shape[0])


@dataclass(frozen=True)
class AudioChunk:
    chunk_id: str
    recording_id: str
    file_reference: str
    chunk_index: int
    start_sample: int
    end_sample_exclusive: int
    sample_rate: int
    channels: int
    samples: np.ndarray

    @property
    def frame_count(self) -> int:
        return self.end_sample_exclusive - self.start_sample


def load_recording(recording_id: str, file_reference: str, path: str | Path) -> SourceRecording:
    if not _ID_PATTERN.fullmatch(recording_id):
        raise ValueError(f"invalid recording identifier {recording_id!r}")
    wav = read_wav(path)
    return SourceRecording(
        recording_id=recording_id,
        file_reference=file_reference,
        samples=wav.samples,
        sample_rate=wav.sample_rate,
        channels=wav.channels,
        source_encoding=wav.source_encoding,
        sha256=wav.sha256,
    )


def validate_compatible_recordings(recordings: Iterable[SourceRecording]) -> tuple[int, int]:
    recordings = list(recordings)
    if not recordings:
        raise ValueError("at least one source recording is required")
    ids = [recording.recording_id for recording in recordings]
    if len(ids) != len(set(ids)):
        raise ValueError("recording identifiers must be unique")
    sample_rates = {recording.sample_rate for recording in recordings}
    channels = {recording.channels for recording in recordings}
    if len(sample_rates) != 1:
        raise ValueError("all source recordings must use the same sample rate")
    if len(channels) != 1:
        raise ValueError("all source recordings must use the same channel count")
    for recording in recordings:
        if recording.samples.ndim != 2 or recording.samples.shape[1] != recording.channels:
            raise ValueError(f"invalid frame/channel shape for recording {recording.recording_id}")
        if not np.isfinite(recording.samples).all():
            raise ValueError(f"non-finite samples in recording {recording.recording_id}")
    return next(iter(sample_rates)), next(iter(channels))


def chunk_recordings(recordings: Iterable[SourceRecording], chunk_duration_samples: int) -> tuple[list[AudioChunk], list[dict]]:
    recordings = list(recordings)
    sample_rate, channels = validate_compatible_recordings(recordings)
    if not isinstance(chunk_duration_samples, int) or chunk_duration_samples <= 0:
        raise ValueError("chunk duration must be a positive integer sample count")
    chunks: list[AudioChunk] = []
    manifest: list[dict] = []
    for recording in recordings:
        complete_count, remainder = divmod(recording.frame_count, chunk_duration_samples)
        for chunk_index in range(complete_count):
            start = chunk_index * chunk_duration_samples
            end = start + chunk_duration_samples
            chunk_id = f"{recording.recording_id}/chunk-{chunk_index:06d}"
            chunks.append(AudioChunk(
                chunk_id=chunk_id,
                recording_id=recording.recording_id,
                file_reference=recording.file_reference,
                chunk_index=chunk_index,
                start_sample=start,
                end_sample_exclusive=end,
                sample_rate=sample_rate,
                channels=channels,
                samples=recording.samples[start:end].copy(),
            ))
        manifest.append({
            "recording_id": recording.recording_id,
            "source_file_reference": recording.file_reference,
            "sha256": recording.sha256,
            "source_encoding": recording.source_encoding,
            "sample_rate": recording.sample_rate,
            "channel_count": recording.channels,
            "source_frame_count": recording.frame_count,
            "chunk_count": complete_count,
            "discarded_trailing_samples": remainder,
        })
    return chunks, manifest
