"""Run the reproducible analytical/numerical comparison for EXP-005."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from analysis import analyze_examples, make_test_signals, single_sided_amplitude
from plots import write_multi_panel_svg

EXPERIMENT_ID = "EXP-005"
ALGORITHM_VERSION = "1.0.0"
SAMPLE_RATE = 48000
FRAME_COUNT = 4096
INPUT_AMPLITUDE = 0.8
DOMAIN_MIN = -1.0
DOMAIN_MAX = 1.0
DOMAIN_POINTS = 2001
DERIVATIVE_STEP = 1e-4
INTEGRATION_PANELS = 512
MODE_COLORS = {
    "input": "#333333",
    "direct": "#1769aa",
    "integral": "#d1495b",
    "derivative": "#168a63",
    "reference": "#8b5fbf",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _save_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def run_experiment(
    output_dir: str | Path,
    *,
    sample_rate: int = SAMPLE_RATE,
    frame_count: int = FRAME_COUNT,
    amplitude: float = INPUT_AMPLITUDE,
    domain_min: float = DOMAIN_MIN,
    domain_max: float = DOMAIN_MAX,
    domain_points: int = DOMAIN_POINTS,
    derivative_step: float = DERIVATIVE_STEP,
    integration_panels: int = INTEGRATION_PANELS,
) -> dict:
    if sample_rate <= 10000 or frame_count < 1 or not np.isfinite(amplitude):
        raise ValueError("sample rate must exceed 10 kHz; frame count and amplitude must be valid")
    if not np.isfinite(domain_min) or not np.isfinite(domain_max) or domain_min >= domain_max:
        raise ValueError("transfer domain bounds must be finite and increasing")
    if not isinstance(domain_points, int) or domain_points < 2:
        raise ValueError("transfer domain requires at least two points")
    if not np.isfinite(derivative_step) or derivative_step <= 0:
        raise ValueError("derivative step must be finite and positive")
    if not isinstance(integration_panels, int) or integration_panels < 1:
        raise ValueError("integration panel count must be a positive integer")
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    domain = np.linspace(domain_min, domain_max, domain_points, dtype=np.float64)
    test_signals = make_test_signals(sample_rate, frame_count, amplitude)
    all_renderings = {}
    measurements = {}
    for signal_name, signal in test_signals.items():
        all_renderings[signal_name], measurements[signal_name] = analyze_examples(
            input_signal=signal,
            x_domain=domain,
            derivative_step=derivative_step,
            integration_panels=integration_panels,
        )

    transfer_panels = []
    waveform_panels = []
    spectrum_panels = []
    times_ms = np.arange(frame_count, dtype=np.float64) * (1000.0 / sample_rate)
    shown_frames = min(frame_count, int(round(0.020 * sample_rate)))
    for name, values in all_renderings["sine_100hz"].items():
        transfer_panels.append({
            "title": f"{name.title()} example: transfer functions",
            "x_label": "Input x",
            "y_label": "Output y",
            "series": [
                {"name": "A: f(x) / analytical C reference", "x": values["domain"], "y": values["direct_curve"], "color": MODE_COLORS["direct"]},
                {"name": "B: trapezoid F(x)", "x": values["domain"], "y": values["integral_curve"], "color": MODE_COLORS["integral"]},
                {"name": "B: analytic F(x)", "x": values["domain"], "y": values["integral_reference"], "color": MODE_COLORS["reference"], "dashed": True},
                {"name": "C: central difference G'(x)", "x": values["domain"], "y": values["derivative_curve"], "color": MODE_COLORS["derivative"]},
            ],
        })
    for signal_name, renderings in all_renderings.items():
        signal = test_signals[signal_name]
        frequency, input_spectrum = single_sided_amplitude(signal, sample_rate)
        for name, values in renderings.items():
            waveform_panels.append({
                "title": f"{signal_name}: {name} example, identical input across modes",
                "x_label": "Time (ms)",
                "y_label": "Amplitude (unclamped)",
                "series": [
                    {"name": "Input", "x": times_ms[:shown_frames], "y": signal[:shown_frames], "color": MODE_COLORS["input"]},
                    {"name": "A: direct f(x)", "x": times_ms[:shown_frames], "y": values["direct"][:shown_frames], "color": MODE_COLORS["direct"]},
                    {"name": "B: trapezoid F(x)", "x": times_ms[:shown_frames], "y": values["integral"][:shown_frames], "color": MODE_COLORS["integral"]},
                    {"name": "C: central difference G'(x)", "x": times_ms[:shown_frames], "y": values["derivative"][:shown_frames], "color": MODE_COLORS["derivative"]},
                ],
            })
            spectrum_series = [
                {"name": "Input", "x": frequency, "y": input_spectrum, "color": MODE_COLORS["input"]},
            ]
            for mode in ("direct", "integral", "derivative"):
                mode_frequencies, mode_spectrum = single_sided_amplitude(values[mode], sample_rate)
                spectrum_series.append({
                    "name": f"{mode.title()} output",
                    "x": mode_frequencies,
                    "y": mode_spectrum,
                    "color": MODE_COLORS[mode],
                })
            spectrum_panels.append({
                "title": f"{signal_name}: {name} example, unwindowed spectrum",
                "x_label": "Frequency (Hz)",
                "y_label": "Single-sided amplitude",
                "series": spectrum_series,
            })

    outputs = {
        "transfer-curves.svg": ("EXP-005 transfer curves", transfer_panels),
        "waveform-comparisons.svg": ("EXP-005 waveform comparisons", waveform_panels),
        "spectrum-comparisons.svg": ("EXP-005 frequency spectra", spectrum_panels),
    }
    for filename, (title, panels) in outputs.items():
        write_multi_panel_svg(output / filename, title, panels)

    parameters = {
        "sample_rate_hz": sample_rate,
        "frame_count": frame_count,
        "input_signals": list(test_signals),
        "input_amplitude": amplitude,
        "white_noise_generator": "shared PCG32 XSH-RR 64/32, seed=999, stream=54",
        "transfer_domain": [domain_min, domain_max],
        "transfer_points": domain_points,
        "differentiation_method": "central difference (G(x+h)-G(x-h))/(2h)",
        "differentiation_step": derivative_step,
        "integration_method": "composite trapezoidal rule per endpoint, integral from 0 to x",
        "integration_panels_per_endpoint": integration_panels,
        "spectrum_method": "unwindowed real FFT, single-sided amplitude normalized by frame count",
        "audio_processing": "static mapping only; no clamping, normalization, DC removal, or filtering",
    }
    measurement_record = {
        "experiment_id": EXPERIMENT_ID,
        "algorithm_version": ALGORITHM_VERSION,
        "parameters": parameters,
        "measurements": measurements,
    }
    _save_json(output / "measurements.json", measurement_record)
    run_record = {
        "experiment_id": EXPERIMENT_ID,
        "algorithm_version": ALGORITHM_VERSION,
        "parameters": parameters,
        "outputs": {filename: _sha256(output / filename) for filename in outputs},
        "measurements_file": "measurements.json",
        "measurements_sha256": _sha256(output / "measurements.json"),
    }
    _save_json(output / "run_record.json", run_record)
    return run_record


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate reproducible EXP-005 mathematical/DSP comparisons.")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[1] / "results")
    parser.add_argument("--sample-rate", type=int, default=SAMPLE_RATE)
    parser.add_argument("--frames", type=int, default=FRAME_COUNT)
    parser.add_argument("--amplitude", type=float, default=INPUT_AMPLITUDE)
    parser.add_argument("--domain-min", type=float, default=DOMAIN_MIN)
    parser.add_argument("--domain-max", type=float, default=DOMAIN_MAX)
    parser.add_argument("--domain-points", type=int, default=DOMAIN_POINTS)
    parser.add_argument("--derivative-step", type=float, default=DERIVATIVE_STEP)
    parser.add_argument("--integration-panels", type=int, default=INTEGRATION_PANELS)
    args = parser.parse_args()
    record = run_experiment(
        args.output_dir,
        sample_rate=args.sample_rate,
        frame_count=args.frames,
        amplitude=args.amplitude,
        domain_min=args.domain_min,
        domain_max=args.domain_max,
        domain_points=args.domain_points,
        derivative_step=args.derivative_step,
        integration_panels=args.integration_panels,
    )
    print(f"{record['experiment_id']} generated {len(record['outputs'])} SVG plots and measurements.")
    print(f"Output directory: {args.output_dir.resolve()}")
    for name, digest in record["outputs"].items():
        print(f"{name}: SHA-256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
