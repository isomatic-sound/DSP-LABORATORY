"""Deterministic signal generation, three-mode rendering, and measurements."""

import numpy as np
from pathlib import Path
import sys

from waveshaper import EXAMPLES, central_difference, trapezoidal_integral_from_zero

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "02-SHARED-RESOURCES" / "DSP-UTILITIES"))
from pcg32 import PCG32


def make_input_signal(
    sample_rate: int = 48000,
    frame_count: int = 4096,
    frequency_hz: float = 440.0,
    amplitude: float = 0.8,
) -> np.ndarray:
    if sample_rate <= 0 or frame_count <= 0:
        raise ValueError("sample rate and frame count must be positive")
    if not np.isfinite(frequency_hz) or not 0.0 < frequency_hz < sample_rate / 2:
        raise ValueError("frequency must be finite and below Nyquist")
    if not np.isfinite(amplitude):
        raise ValueError("amplitude must be finite")
    times = np.arange(frame_count, dtype=np.float64) / sample_rate
    return amplitude * np.sin(2.0 * np.pi * frequency_hz * times)


def make_test_signals(
    sample_rate: int = 48000, frame_count: int = 4096, amplitude: float = 0.8
) -> dict[str, np.ndarray]:
    """Return deterministic signals corresponding to the research plan."""
    if sample_rate <= 0 or frame_count <= 0 or not np.isfinite(amplitude):
        raise ValueError("sample rate, frame count, and amplitude must be valid")
    n = np.arange(frame_count, dtype=np.float64)
    times = n / sample_rate
    phase_100 = 2.0 * np.pi * 100.0 * times
    phase_5000 = 2.0 * np.pi * 5000.0 * times
    phase_220 = 2.0 * np.pi * 220.0 * times
    unit_phase = np.remainder(220.0 * times + 0.5, 1.0)
    rng = PCG32(seed=999, stream=54)
    noise = np.fromiter(
        (amplitude * (2.0 * (rng.next_uint32() / 4294967296.0) - 1.0) for _ in range(frame_count)),
        dtype=np.float64,
        count=frame_count,
    )
    return {
        "sine_100hz": amplitude * np.sin(phase_100),
        "sine_5000hz": amplitude * np.sin(phase_5000),
        "triangle_220hz": amplitude * (2.0 / np.pi) * np.arcsin(np.sin(phase_220)),
        "sawtooth_220hz": amplitude * (2.0 * unit_phase - 1.0),
        "white_noise_pcg32_seed999_stream54": noise,
    }


def _error_summary(estimate: np.ndarray, reference: np.ndarray) -> dict[str, float]:
    error = np.asarray(estimate, dtype=np.float64) - np.asarray(reference, dtype=np.float64)
    return {
        "max_absolute": float(np.max(np.abs(error))),
        "mean_absolute": float(np.mean(np.abs(error))),
        "root_mean_square": float(np.sqrt(np.mean(error * error))),
    }


def analyze_examples(
    *,
    input_signal: np.ndarray,
    x_domain: np.ndarray,
    derivative_step: float,
    integration_panels: int,
) -> tuple[dict[str, dict[str, np.ndarray]], dict[str, dict[str, object]]]:
    """Render direct, integral-derived, and derivative-derived modes.

    Mode B uses composite trapezoidal integration. Mode C differentiates the
    analytical antiderivative by central differences. The supplied analytical
    expressions remain references for both numerical approximations.
    """
    signal = np.asarray(input_signal, dtype=np.float64)
    domain = np.asarray(x_domain, dtype=np.float64)
    if signal.ndim != 1 or domain.ndim != 1 or not np.isfinite(signal).all() or not np.isfinite(domain).all():
        raise ValueError("input signal and transfer domain must be finite one-dimensional arrays")

    renderings: dict[str, dict[str, np.ndarray]] = {}
    measurements: dict[str, dict[str, object]] = {}
    for name, functions in EXAMPLES.items():
        function = functions["function"]
        antiderivative = functions["antiderivative"]
        derivative_reference = functions["derivative_reference"]

        direct_curve = function(domain)
        integral_curve = trapezoidal_integral_from_zero(function, domain, integration_panels)
        integral_reference = antiderivative(domain)
        derivative_curve = central_difference(antiderivative, domain, derivative_step)
        derivative_exact = derivative_reference(domain)

        direct_output = function(signal)
        integral_output = trapezoidal_integral_from_zero(function, signal, integration_panels)
        derivative_output = central_difference(antiderivative, signal, derivative_step)

        computed_arrays = (
            direct_curve,
            integral_curve,
            integral_reference,
            derivative_curve,
            derivative_exact,
            direct_output,
            integral_output,
            derivative_output,
        )
        if any(not np.isfinite(values).all() for values in computed_arrays):
            raise OverflowError(f"non-finite computed values in {name} example")

        renderings[name] = {
            "input": signal,
            "direct": direct_output,
            "integral": integral_output,
            "derivative": derivative_output,
            "domain": domain,
            "direct_curve": direct_curve,
            "integral_curve": integral_curve,
            "integral_reference": integral_reference,
            "derivative_curve": derivative_curve,
            "derivative_reference": derivative_exact,
        }
        measurements[name] = {
            "integration_domain_error": _error_summary(integral_curve, integral_reference),
            "integration_waveform_error": _error_summary(integral_output, antiderivative(signal)),
            "derivative_domain_error": _error_summary(derivative_curve, derivative_exact),
            "derivative_waveform_error": _error_summary(derivative_output, derivative_reference(signal)),
            "integral_at_zero": float(trapezoidal_integral_from_zero(function, np.array([0.0]), integration_panels)[0]),
            "output_statistics": {
                mode: {
                    "peak_absolute": float(np.max(np.abs(values))),
                    "dc_mean": float(np.mean(values)),
                    "rms": float(np.sqrt(np.mean(values * values))),
                }
                for mode, values in (
                    ("direct", direct_output),
                    ("integral", integral_output),
                    ("derivative", derivative_output),
                )
            },
        }
    return renderings, measurements


def single_sided_amplitude(samples: np.ndarray, sample_rate: int) -> tuple[np.ndarray, np.ndarray]:
    """Unwindowed, single-sided amplitude spectrum normalized by frame count."""
    values = np.asarray(samples, dtype=np.float64)
    if values.ndim != 1 or values.size == 0 or sample_rate <= 0:
        raise ValueError("spectrum input must be nonempty mono samples and a positive rate")
    spectrum = np.abs(np.fft.rfft(values)) / values.size
    if values.size > 1:
        spectrum[1:-1 if values.size % 2 == 0 else None] *= 2.0
    frequencies = np.fft.rfftfreq(values.size, d=1.0 / sample_rate)
    return frequencies, spectrum
