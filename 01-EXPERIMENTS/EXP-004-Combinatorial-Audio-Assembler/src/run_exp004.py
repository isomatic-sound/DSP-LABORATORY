"""EXP-004: deterministic chunk selection, ordering, assembly, and export."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Sequence

import numpy as np

from assembly import concatenate_chunks
from audio_io import write_float64_wav
from chunks import AudioChunk, SourceRecording, chunk_recordings, load_recording
from combinatorics import fisher_yates, select_unique_indices
from metadata import build_metadata
from pcg32 import PCG32, STREAM

ALGORITHM_VERSION = "1.0.0"


@dataclass(frozen=True)
class Composition:
    sample_rate: int
    channels: int
    chunk_duration_samples: int
    recordings: list[SourceRecording]
    source_manifest: list[dict]
    available_chunks: list[AudioChunk]
    selected_chunks: list[AudioChunk]
    playback_order: list[AudioChunk]
    samples: np.ndarray


def build_composition(recordings: Sequence[SourceRecording], seed: int, chunk_duration_samples: int, selection_count: int) -> Composition:
    recordings = list(recordings)
    chunks, manifest = chunk_recordings(recordings, chunk_duration_samples)
    if selection_count > len(chunks):
        raise ValueError(f"selection_count {selection_count} exceeds available chunk count {len(chunks)}")
    if not isinstance(seed, int) or not 0 <= seed < (1 << 64):
        raise ValueError("seed must be an unsigned 64-bit integer")
    sample_rate, channels = recordings[0].sample_rate, recordings[0].channels
    rng = PCG32(seed=seed, stream=STREAM)
    selected_indices = select_unique_indices(len(chunks), selection_count, rng)
    selected = [chunks[index] for index in selected_indices]
    ordered = fisher_yates(selected, rng)
    output = concatenate_chunks(ordered, chunk_duration_samples, sample_rate, channels)
    return Composition(sample_rate, channels, chunk_duration_samples, recordings, manifest, chunks, selected, ordered, output)


def run_experiment(
    sources: Sequence[tuple[str, str, str | Path]], *, seed: int,
    chunk_duration_samples: int, selection_count: int, output_path: str | Path,
) -> tuple[np.ndarray, dict, Path]:
    """Load source WAVs, build the composition, and create WAV plus JSON sidecar.

    Each source tuple is (recording_id, original_file_reference, local_path).
    Existing output or sidecar files are never overwritten.
    """
    if not sources:
        raise ValueError("provide at least one source recording")
    recordings = [load_recording(recording_id, reference, path) for recording_id, reference, path in sources]
    composition = build_composition(recordings, seed, chunk_duration_samples, selection_count)
    wav_path = Path(output_path)
    if wav_path.suffix.lower() != ".wav":
        raise ValueError("output path must end in .wav")
    metadata_path = wav_path.with_suffix(".json")
    if wav_path.exists() or metadata_path.exists():
        raise FileExistsError("refusing to overwrite an existing output WAV or metadata file")

    wav_sha256 = write_float64_wav(wav_path, composition.samples, composition.sample_rate)
    metadata = build_metadata(
        seed=seed,
        chunk_duration_samples=chunk_duration_samples,
        source_manifest=composition.source_manifest,
        available_chunk_count=len(composition.available_chunks),
        selection_order=composition.selected_chunks,
        playback_order=composition.playback_order,
        sample_rate=composition.sample_rate,
        channels=composition.channels,
        output_path=wav_path,
        output_frames=len(composition.samples),
        output_sha256=wav_sha256,
    )
    try:
        with metadata_path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(metadata, stream, indent=2, sort_keys=True)
            stream.write("\n")
    except Exception:
        wav_path.unlink(missing_ok=True)
        raise
    return composition.samples, metadata, metadata_path


def parse_source(value: str) -> tuple[str, str, Path]:
    recording_id, separator, path_text = value.partition("=")
    if not separator or not recording_id or not path_text:
        raise argparse.ArgumentTypeError("source must be RECORDING_ID=PATH")
    return recording_id, path_text, Path(path_text)


def main() -> int:
    parser = argparse.ArgumentParser(description="Assemble an EXP-004 composition from fixed-duration WAV chunks.")
    parser.add_argument("--source", action="append", type=parse_source, required=True, metavar="ID=PATH", help="source WAV; repeat for multiple recordings")
    parser.add_argument("--seed", type=int, default=999, help="unsigned 64-bit PCG32 seed (default: 999)")
    parser.add_argument("--chunk-samples", type=int, required=True, help="fixed chunk duration in sample frames")
    parser.add_argument("--selection-count", type=int, required=True, help="number of unique chunks to select")
    parser.add_argument("--output", type=Path, required=True, help="new output .wav path; matching .json metadata is created")
    args = parser.parse_args()
    samples, metadata, sidecar = run_experiment(
        args.source,
        seed=args.seed,
        chunk_duration_samples=args.chunk_samples,
        selection_count=args.selection_count,
        output_path=args.output,
    )
    print(f"EXP-004 wrote {len(samples)} frames at {metadata['output']['sample_rate']} Hz")
    print(f"Selected {metadata['parameters']['selection_count']} of {metadata['available_chunk_count']} chunks")
    print(f"WAV: {args.output}")
    print(f"Metadata: {sidecar}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
