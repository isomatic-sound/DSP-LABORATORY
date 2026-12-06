"""Automated mathematical, signal, visualization, and reproducibility tests."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis import analyze_examples, make_input_signal, make_test_signals, single_sided_amplitude
from run_exp005 import run_experiment
from waveshaper import (
    central_difference,
    quadratic_function,
    quadratic_integral_from_zero,
    sine_function,
    sine_integral_from_zero,
    trapezoidal_integral_from_zero,
)


class EXP005Tests(unittest.TestCase):
    def setUp(self):
        self.domain = np.linspace(-1.0, 1.0, 2001, dtype=np.float64)

    def test_01_analytical_examples_and_integral_anchor(self):
        points = np.array([-1.0, -0.25, 0.0, 0.5, 1.0])
        np.testing.assert_array_equal(sine_function(points), np.sin(points))
        np.testing.assert_array_equal(sine_integral_from_zero(points), 1.0 - np.cos(points))
        np.testing.assert_array_equal(quadratic_function(points), points**2)
        np.testing.assert_array_equal(quadratic_integral_from_zero(points), points**3 / 3.0)
        self.assertEqual(float(sine_integral_from_zero(np.array([0.0]))[0]), 0.0)
        self.assertEqual(float(quadratic_integral_from_zero(np.array([0.0]))[0]), 0.0)

    def test_02_trapezoidal_integration_matches_analytical_references(self):
        for function, reference in (
            (sine_function, sine_integral_from_zero),
            (quadratic_function, quadratic_integral_from_zero),
        ):
            estimate = trapezoidal_integral_from_zero(function, self.domain, 512)
            self.assertLess(float(np.max(np.abs(estimate - reference(self.domain)))), 2e-6)
            self.assertEqual(float(trapezoidal_integral_from_zero(function, np.array([0.0]), 512)[0]), 0.0)
        negative = trapezoidal_integral_from_zero(quadratic_function, np.array([-0.75]), 512)[0]
        self.assertLess(float(negative), 0.0)

    def test_03_central_difference_error_is_measured_against_analytic_derivatives(self):
        cases = (
            (sine_integral_from_zero, sine_function),
            (quadratic_integral_from_zero, quadratic_function),
        )
        for antiderivative, derivative in cases:
            estimate = central_difference(antiderivative, self.domain, 1e-4)
            self.assertLess(float(np.max(np.abs(estimate - derivative(self.domain)))), 4e-9)

    def test_04_invalid_numerical_parameters_are_rejected(self):
        for step in (0.0, -1e-4, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                central_difference(sine_integral_from_zero, self.domain, step)
        for panels in (0, -1):
            with self.assertRaises(ValueError):
                trapezoidal_integral_from_zero(sine_function, self.domain, panels)
        with np.errstate(over="ignore", invalid="ignore"):
            with self.assertRaises(OverflowError):
                analyze_examples(
                    input_signal=np.array([1e200]),
                    x_domain=self.domain,
                    derivative_step=1e-4,
                    integration_panels=512,
                )

    def test_05_outputs_use_identical_input_and_are_not_clamped(self):
        signal = np.array([-1.5, -0.5, 0.0, 0.5, 1.5], dtype=np.float64)
        renderings, _ = analyze_examples(
            input_signal=signal,
            x_domain=self.domain,
            derivative_step=1e-4,
            integration_panels=512,
        )
        for values in renderings.values():
            for mode in ("direct", "integral", "derivative"):
                self.assertEqual(values[mode].shape, signal.shape)
                self.assertTrue(np.isfinite(values[mode]).all())
        self.assertEqual(float(renderings["quadratic"]["direct"][0]), 2.25)
        self.assertLess(float(renderings["quadratic"]["integral"][0]), 0.0)

    def test_06_signal_and_spectrum_shapes_are_consistent(self):
        signal = make_input_signal(sample_rate=48000, frame_count=4096, frequency_hz=440.0, amplitude=0.8)
        frequencies, spectrum = single_sided_amplitude(signal, 48000)
        self.assertEqual(signal.shape, (4096,))
        self.assertEqual(frequencies.shape, (2049,))
        self.assertEqual(spectrum.shape, frequencies.shape)
        self.assertAlmostEqual(float(frequencies[-1]), 24000.0)

    def test_07_documented_synthetic_test_signal_set_is_reproducible(self):
        first = make_test_signals()
        second = make_test_signals()
        expected = {
            "sine_100hz",
            "sine_5000hz",
            "triangle_220hz",
            "sawtooth_220hz",
            "white_noise_pcg32_seed999_stream54",
        }
        self.assertEqual(set(first), expected)
        for name in expected:
            self.assertEqual(first[name].shape, (4096,))
            self.assertTrue(np.isfinite(first[name]).all())
            self.assertEqual(first[name].tobytes(), second[name].tobytes())

    def test_08_analysis_measurements_include_both_numerical_errors(self):
        signal = make_input_signal()
        renderings, measurements = analyze_examples(
            input_signal=signal,
            x_domain=self.domain,
            derivative_step=1e-4,
            integration_panels=512,
        )
        self.assertEqual(set(renderings), {"sine", "quadratic"})
        for result in measurements.values():
            self.assertIn("integration_domain_error", result)
            self.assertIn("derivative_domain_error", result)
            self.assertIn("integration_waveform_error", result)
            self.assertIn("derivative_waveform_error", result)
            self.assertEqual(result["integral_at_zero"], 0.0)

    def test_09_runner_generates_plots_measurements_and_repeatable_metadata(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first_dir = root / "first"
            second_dir = root / "second"
            options = {
                "derivative_step": 2e-4,
                "integration_panels": 128,
                "domain_min": -0.5,
                "domain_max": 0.5,
                "domain_points": 101,
            }
            first = run_experiment(first_dir, **options)
            second = run_experiment(second_dir, **options)
            self.assertEqual(first, second)
            self.assertEqual(first["parameters"]["differentiation_step"], 2e-4)
            self.assertEqual(first["parameters"]["integration_panels_per_endpoint"], 128)
            self.assertEqual(first["parameters"]["transfer_domain"], [-0.5, 0.5])
            expected = {
                "transfer-curves.svg",
                "waveform-comparisons.svg",
                "spectrum-comparisons.svg",
                "measurements.json",
                "run_record.json",
            }
            self.assertTrue(expected.issubset({path.name for path in first_dir.iterdir()}))
            self.assertEqual(first_dir.joinpath("measurements.json").read_bytes(), second_dir.joinpath("measurements.json").read_bytes())
            self.assertEqual(first_dir.joinpath("run_record.json").read_bytes(), second_dir.joinpath("run_record.json").read_bytes())
            ET.parse(first_dir / "transfer-curves.svg")
            ET.parse(first_dir / "waveform-comparisons.svg")
            ET.parse(first_dir / "spectrum-comparisons.svg")
            record = json.loads((first_dir / "measurements.json").read_text(encoding="utf-8"))
            self.assertEqual(record["experiment_id"], "EXP-005")
            self.assertEqual(record["parameters"]["integration_panels_per_endpoint"], 128)


if __name__ == "__main__":
    unittest.main(verbosity=2)
