"""Reproducible JSON sidecar generation for EXP-004 renders."""

from pathlib import Path
from typing import Sequence

from chunks import AudioChunk

ALGORITHM_VERSION = "1.0.0"
EXPERIMENT_ID = "EXP-004"
PCG_STREAM = 54


def _chunk_record(chunk: AudioChunk) -> dict:
    return {
        "chunk_id": chunk.chunk_id,
        "recording_id": chunk.recording_id,
        "source_file_reference": chunk.file_reference,
        "chunk_index": chunk.chunk_index,
        "source_start_sample": chunk.start_sample,
        "source_end_sample_exclusive": chunk.end_sample_exclusive,
        "duration_samples": chunk.frame_count,
    }


def build_metadata(
    *, seed: int, chunk_duration_samples: int, source_manifest: list[dict],
    available_chunk_count: int, selection_order: Sequence[AudioChunk],
    playback_order: Sequence[AudioChunk], sample_rate: int, channels: int,
    output_path: str | Path, output_frames: int, output_sha256: str,
) -> dict:
    expected_frames = len(playback_order) * chunk_duration_samples
    if output_frames != expected_frames:
        raise ValueError("output duration does not equal selection_count * chunk_duration_samples")
    return {
        "experiment_identifier": EXPERIMENT_ID,
        "algorithm_version": ALGORITHM_VERSION,
        "random_seed": seed,
        "random_generator": {
            "name": "PCG32 XSH-RR 64/32",
            "stream": PCG_STREAM,
            "selection_and_ordering_policy": "One generator instance: partial Fisher-Yates selection first, descending Fisher-Yates playback shuffle second.",
        },
        "parameters": {
            "chunk_duration_samples": chunk_duration_samples,
            "selection_count": len(selection_order),
            "selection_mode": "uniform without replacement",
            "ordering_mode": "descending Fisher-Yates",
            "crossfade": False,
        },
        "source_file_references": [item["source_file_reference"] for item in source_manifest],
        "source_recording_manifest": source_manifest,
        "chunk_duration_samples": chunk_duration_samples,
        "available_chunk_count": available_chunk_count,
        "selection_count": len(selection_order),
        "selected_chunk_identifiers": [chunk.chunk_id for chunk in selection_order],
        "selection_order": [_chunk_record(chunk) for chunk in selection_order],
        "final_playback_order": [_chunk_record(chunk) for chunk in playback_order],
        "output": {
            "audio_file": Path(output_path).name,
            "sample_rate": sample_rate,
            "channel_count": channels,
            "frame_count": output_frames,
            "duration_samples": output_frames,
            "duration_seconds": output_frames / sample_rate,
            "encoding": "IEEE float64 WAV",
            "sha256": output_sha256,
        },
    }
