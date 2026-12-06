"""Synthetic-only automated tests for EXP-004."""

import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "02-SHARED-RESOURCES" / "DSP-UTILITIES"))

from assembly import concatenate_chunks
from audio_io import read_wav, write_float64_wav
from chunks import AudioChunk, SourceRecording, chunk_recordings, load_recording, validate_compatible_recordings
from combinatorics import combination_count, fisher_yates, permutation_count, select_unique_indices
from pcg32 import PCG32
from run_exp004 import build_composition, run_experiment


def make_recording(recording_id: str, samples: np.ndarray, sample_rate: int = 8000) -> SourceRecording:
    data = np.asarray(samples, dtype=np.float64)
    return SourceRecording(recording_id, f"{recording_id}.wav", data, sample_rate, data.shape[1], "synthetic float64", hashlib.sha256(data.tobytes()).hexdigest())


def write_pcm16_wav(path: Path, samples: np.ndarray, sample_rate: int) -> None:
    values = np.asarray(samples, dtype=np.int16)
    if values.ndim == 1:
        values = values[:, None]
    frames, channels = values.shape
    payload = values.astype("<i2", copy=False).tobytes()
    fmt = struct.pack("<HHIIHH", 1, channels, sample_rate, sample_rate * channels * 2, channels * 2, 16)
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(payload)) + payload
    path.write_bytes(b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks)


class EXP004Tests(unittest.TestCase):
    def test_01_chunk_generation_and_tail_discard(self):
        source = make_recording("take-a", np.arange(22, dtype=np.float64).reshape(11, 2))
        chunks, manifest = chunk_recordings([source], 4)
        self.assertEqual([chunk.start_sample for chunk in chunks], [0, 4])
        self.assertEqual([chunk.end_sample_exclusive for chunk in chunks], [4, 8])
        self.assertEqual(chunks[1].samples.tolist(), source.samples[4:8].tolist())
        self.assertEqual(manifest[0]["discarded_trailing_samples"], 3)
        self.assertEqual(manifest[0]["chunk_count"], 2)
        self.assertEqual(chunks[0].chunk_id, "take-a/chunk-000000")

    def test_02_combinations_and_permutations_for_known_values(self):
        self.assertEqual(combination_count(5, 2), 10)
        self.assertEqual(permutation_count(5, 3), 60)
        self.assertEqual(permutation_count(3, 3), 6)
        with self.assertRaises(ValueError):
            combination_count(2, 3)

    def test_03_selection_without_replacement_and_bounds(self):
        selected = select_unique_indices(20, 12, PCG32(999))
        self.assertEqual(len(selected), 12)
        self.assertEqual(len(set(selected)), 12)
        self.assertTrue(all(0 <= i < 20 for i in selected))
        self.assertEqual(select_unique_indices(0, 0, PCG32(1)), [])
        with self.assertRaises(ValueError):
            select_unique_indices(2, 3, PCG32(999))

    def test_04_fisher_yates_is_a_valid_permutation(self):
        items = list(range(24))
        shuffled = fisher_yates(items, PCG32(999))
        self.assertEqual(sorted(shuffled), items)
        self.assertEqual(len(set(shuffled)), len(items))
        self.assertEqual(fisher_yates([], PCG32(1)), [])
        self.assertEqual(fisher_yates([7], PCG32(1)), [7])

    def test_05_same_seed_reproduces_selection_and_order(self):
        def choose(seed):
            rng = PCG32(seed)
            selected = select_unique_indices(32, 10, rng)
            return selected, fisher_yates(selected, rng)
        self.assertEqual(choose(999), choose(999))

    def test_06_different_seed_changes_selection_or_order(self):
        def choose(seed):
            rng = PCG32(seed)
            selected = select_unique_indices(32, 10, rng)
            return selected, fisher_yates(selected, rng)
        self.assertNotEqual(choose(999), choose(1000))

    def test_07_audio_concatenation_follows_playback_order(self):
        source = make_recording("r", np.arange(24, dtype=np.float64).reshape(12, 2))
        chunks, _ = chunk_recordings([source], 4)
        playback = [chunks[2], chunks[0], chunks[1]]
        result = concatenate_chunks(playback, 4, 8000, 2)
        expected = np.concatenate([chunk.samples for chunk in playback], axis=0)
        self.assertEqual(result.shape, (12, 2))
        self.assertEqual(result.tobytes(), expected.tobytes())

    def test_08_sample_values_are_preserved_exactly(self):
        values = np.array([[0.0, -0.0], [0.125, -0.25], [0.75, -1.0], [1.0, 0.5]], dtype=np.float64)
        source = make_recording("signed", values)
        chunks, _ = chunk_recordings([source], 2)
        playback = [chunks[1], chunks[0]]
        result = concatenate_chunks(playback, 2, 8000, 2)
        expected = np.concatenate([chunk.samples for chunk in playback], axis=0)
        self.assertEqual(result.tobytes(), expected.tobytes())
        self.assertEqual(sorted(result.view(np.uint64).ravel().tolist()), sorted(expected.view(np.uint64).ravel().tolist()))

    def test_09_float64_wav_export_and_reload(self):
        values = np.array([[0.0, -0.0], [0.125, -0.25], [0.75, -1.0]], dtype=np.float64)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "assembled.wav"
            digest = write_float64_wav(path, values, 22050)
            loaded = read_wav(path)
            self.assertEqual(len(digest), 64)
            self.assertEqual(loaded.sample_rate, 22050)
            self.assertEqual(loaded.channels, 2)
            self.assertEqual(loaded.samples.tobytes(), values.tobytes())
            self.assertEqual(path.read_bytes()[20:22], struct.pack("<H", 3))

    def test_10_metadata_generation_contains_required_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            sources = []
            for name, offset in (("a", 0.0), ("b", 10.0)):
                samples = (np.arange(16, dtype=np.float64) + offset).reshape(8, 2) / 32.0
                path = base / f"{name}.wav"
                write_float64_wav(path, samples, 8000)
                sources.append((name, str(path), path))
            output = base / "render.wav"
            result, metadata, sidecar = run_experiment(sources, seed=999, chunk_duration_samples=2, selection_count=3, output_path=output)
            required = {"experiment_identifier", "random_seed", "algorithm_version", "source_file_references", "source_recording_manifest", "chunk_duration_samples", "available_chunk_count", "selection_count", "selected_chunk_identifiers", "final_playback_order", "output"}
            self.assertTrue(required.issubset(metadata.keys()))
            self.assertEqual(metadata["experiment_identifier"], "EXP-004")
            self.assertEqual(metadata["parameters"]["selection_count"], 3)
            self.assertEqual(metadata["output"]["frame_count"], 6)
            self.assertEqual(len(metadata["final_playback_order"]), 3)
            self.assertEqual(json.loads(sidecar.read_text(encoding="utf-8")), metadata)
            self.assertEqual(read_wav(output).samples.tobytes(), result.tobytes())

    def test_11_pcm16_source_reader_and_explicit_decode(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pcm.wav"
            pcm = np.array([[-32768, 0], [16384, 32767]], dtype=np.int16)
            write_pcm16_wav(path, pcm, 16000)
            recording = load_recording("pcm", "pcm.wav", path)
            expected = pcm.astype(np.float64) / 32768.0
            self.assertEqual(recording.samples.tobytes(), expected.tobytes())
            self.assertEqual(recording.source_encoding, "PCM 16-bit")

    def test_12_reject_incompatible_rate_or_channels(self):
        mono = make_recording("mono", np.zeros((4, 1), dtype=np.float64), 8000)
        stereo = make_recording("stereo", np.zeros((4, 2), dtype=np.float64), 8000)
        wrong_rate = make_recording("rate", np.zeros((4, 1), dtype=np.float64), 16000)
        with self.assertRaises(ValueError):
            validate_compatible_recordings([mono, stereo])
        with self.assertRaises(ValueError):
            validate_compatible_recordings([mono, wrong_rate])

    def test_13_end_to_end_reproducibility_and_other_seed(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            time = np.arange(800, dtype=np.float64) / 8000.0
            source_data = [
                np.column_stack((0.2 * np.sin(2*np.pi*440*time), 0.1 * np.cos(2*np.pi*220*time))),
                np.column_stack((0.15 * np.sin(2*np.pi*330*time), 0.12 * np.cos(2*np.pi*550*time))),
            ]
            sources = []
            for name, data in zip(("tone-a", "tone-b"), source_data):
                path = base / f"{name}.wav"
                write_float64_wav(path, data.astype(np.float64), 8000)
                sources.append((name, str(path), path))
            first = run_experiment(sources, seed=999, chunk_duration_samples=200, selection_count=5, output_path=base / "first.wav")
            repeat = run_experiment(sources, seed=999, chunk_duration_samples=200, selection_count=5, output_path=base / "repeat.wav")
            different = run_experiment(sources, seed=1000, chunk_duration_samples=200, selection_count=5, output_path=base / "different.wav")
            self.assertEqual(first[0].tobytes(), repeat[0].tobytes())
            self.assertEqual(first[1]["selected_chunk_identifiers"], repeat[1]["selected_chunk_identifiers"])
            self.assertEqual(first[1]["final_playback_order"], repeat[1]["final_playback_order"])
            self.assertNotEqual(first[0].tobytes(), different[0].tobytes())
            self.assertEqual(len(first[0]), 1000)
            self.assertEqual(read_wav(base / "first.wav").samples.tobytes(), first[0].tobytes())
            self.assertTrue((base / "first.json").exists())

    def test_14_seed_range_and_recording_id_validation(self):
        with self.assertRaises(ValueError):
            PCG32(-1)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.wav"
            write_float64_wav(path, np.zeros((4, 1), dtype=np.float64), 8000)
            with self.assertRaises(ValueError):
                load_recording("bad id", "source.wav", path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
