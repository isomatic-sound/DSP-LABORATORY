"""Generate a reproducible synthetic EXP-004 render and verification record."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from audio_io import write_float64_wav
from run_exp004 import run_experiment


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True, help="new WAV path; a JSON sidecar is also written")
    args = parser.parse_args()
    output = args.output
    if output.exists() or output.with_suffix(".json").exists():
        raise FileExistsError("demo refuses to overwrite the WAV or JSON sidecar")

    sample_rate = 8000
    time = np.arange(1600, dtype=np.float64) / sample_rate
    signals = {
        "demo-tone-a": np.column_stack((0.25 * np.sin(2*np.pi*220*time), 0.2 * np.cos(2*np.pi*330*time))),
        "demo-tone-b": np.column_stack((0.18 * np.sin(2*np.pi*440*time), 0.22 * np.cos(2*np.pi*550*time))),
    }

    with tempfile.TemporaryDirectory(prefix="exp004-synthetic-") as temporary:
        source_specs = []
        for recording_id, samples in signals.items():
            source_path = Path(temporary) / f"{recording_id}.wav"
            write_float64_wav(source_path, samples, sample_rate)
            source_specs.append((recording_id, source_path.name, source_path))

        first, metadata, sidecar = run_experiment(
            source_specs, seed=999, chunk_duration_samples=400,
            selection_count=6, output_path=output,
        )
        replay_path = Path(temporary) / "replay.wav"
        alternate_path = Path(temporary) / "seed1000.wav"
        replay, _, _ = run_experiment(
            source_specs, seed=999, chunk_duration_samples=400,
            selection_count=6, output_path=replay_path,
        )
        alternate, _, _ = run_experiment(
            source_specs, seed=1000, chunk_duration_samples=400,
            selection_count=6, output_path=alternate_path,
        )

    if first.tobytes() != replay.tobytes():
        raise AssertionError("same-seed replay differed")
    if first.tobytes() == alternate.tobytes():
        raise AssertionError("the demonstration's alternate seed did not change this output")

    record = {
        "experiment_identifier": "EXP-004",
        "synthetic_input_only": True,
        "same_seed_buffer_sha256": hashlib.sha256(first.tobytes()).hexdigest(),
        "same_seed_replay_matches": True,
        "alternate_seed": 1000,
        "alternate_seed_buffer_differs": True,
        "output_wav": output.name,
        "output_metadata": sidecar.name,
        "output_metadata_sha256": hashlib.sha256(sidecar.read_bytes()).hexdigest(),
        "output_sample_sha256": metadata["output"]["sha256"],
        "frame_count": len(first),
        "sample_rate": sample_rate,
        "channel_count": 2,
    }
    record_path = output.with_name(output.stem + "-verification.json")
    if record_path.exists():
        raise FileExistsError(f"refusing to overwrite {record_path}")
    record_path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
