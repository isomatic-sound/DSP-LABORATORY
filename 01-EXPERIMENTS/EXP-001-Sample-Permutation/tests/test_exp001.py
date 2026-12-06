"""EXP-001 unit tests for PCG32, permutation, exactness, and export."""

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "02-SHARED-RESOURCES" / "DSP-UTILITIES"))

from audio_io import read_float32_wav, write_float32_wav
from pcg32 import PCG32
from permutation import apply_permutation, generate_permutation, inverse_permutation, reconstruct_original, validate_permutation
from run_exp001 import INPUT_LENGTH, SAMPLE_RATE, make_reference_signal
from validation import canonical_permutation_bytes, sample_multiset_equal, statistical_summary


class ScriptedGenerator:
    def __init__(self, outputs):
        self.outputs = iter(outputs)
        self.calls = 0

    def next_uint32(self):
        self.calls += 1
        return next(self.outputs)


class EXP001Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples = make_reference_signal()
        cls.permutation = generate_permutation(INPUT_LENGTH, 999, 54)
        cls.permuted = apply_permutation(cls.samples, cls.permutation)

    def test_001_permutation_length(self):
        self.assertEqual(len(self.permutation), 44100)

    def test_002_index_range(self):
        self.assertTrue(all(0 <= value < 44100 for value in self.permutation))

    def test_003_unique_indices(self):
        self.assertEqual(len(set(self.permutation)), 44100)

    def test_004_deterministic_reproducibility(self):
        self.assertEqual(self.permutation, generate_permutation(44100, 999, 54))

    def test_005_different_seed(self):
        self.assertNotEqual(self.permutation, generate_permutation(44100, 1000, 54))

    def test_006_exact_sample_preservation(self):
        self.assertTrue(sample_multiset_equal(self.samples, self.permuted))
        expected = self.samples[np.asarray(self.permutation, dtype=np.int64)]
        self.assertEqual(expected.tobytes(), self.permuted.tobytes())

    def test_007_statistical_preservation(self):
        self.assertEqual(statistical_summary(self.samples), statistical_summary(self.permuted))

    def test_008_exact_inverse_reconstruction(self):
        inverse = inverse_permutation(self.permutation)
        restored = reconstruct_original(self.permuted, inverse)
        self.assertEqual(self.samples.tobytes(), restored.tobytes())

    def test_009_sequential_identity_values(self):
        source = np.arange(8, dtype=np.float32)
        permutation = generate_permutation(8, 999, 54)
        validate_permutation(permutation, 8)
        result = apply_permutation(source, permutation)
        self.assertEqual(sorted(result.tolist()), source.tolist())

    def test_010_edge_lengths(self):
        for length in (0, 1, 2, 44100):
            with self.subTest(length=length):
                permutation = generate_permutation(length, 999, 54)
                validate_permutation(permutation, length)
                source = np.arange(length, dtype=np.float32)
                result = apply_permutation(source, permutation)
                inverse = inverse_permutation(permutation)
                self.assertEqual(source.tobytes(), reconstruct_original(result, inverse).tobytes())

    def test_pcg32_xsh_rr_reference_vector(self):
        rng = PCG32(42, 54)
        expected = [0xA15C02B7, 0x7B47F409, 0xBA1D3330, 0x83D2F293, 0xBFA4784B, 0xCBED606E]
        self.assertEqual([rng.next_uint32() for _ in expected], expected)

    def test_bounded_generation_rejects_incomplete_low_bucket(self):
        rng = PCG32.__new__(PCG32)
        scripted = ScriptedGenerator([5, 17])  # for b=10, threshold=6; reject 5, accept 17
        rng.next_uint32 = scripted.next_uint32
        self.assertEqual(rng.bounded_uint(10), 7)
        self.assertEqual(scripted.calls, 2)

    def test_empty_and_invalid_bounds(self):
        with self.assertRaises(ValueError):
            PCG32(999).bounded_uint(0)
        with self.assertRaises(ValueError):
            generate_permutation(-1)
        with self.assertRaises(ValueError):
            validate_permutation([0, 0])

    def test_float32_wav_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "roundtrip.wav"
            write_float32_wav(path, self.permuted, SAMPLE_RATE)
            decoded, rate = read_float32_wav(path)
            self.assertEqual(rate, SAMPLE_RATE)
            self.assertEqual(decoded.tobytes(), self.permuted.tobytes())

    def test_canonical_permutation_encoding(self):
        self.assertEqual(canonical_permutation_bytes([0x01020304]), b"\x04\x03\x02\x01")


if __name__ == "__main__":
    unittest.main(verbosity=2)
