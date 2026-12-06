"""Numerical comparisons and a dependency-light SVG analysis sheet."""

from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np


def single_sided_spectrum(samples: np.ndarray, sample_rate: int) -> tuple[np.ndarray, np.ndarray]:
    """Return frequency bins and unwindowed single-sided amplitude in dBFS."""
    values = np.asarray(samples, dtype=np.float64)
    if values.ndim != 1 or len(values) == 0:
        raise ValueError("spectrum requires a non-empty one-dimensional signal")
    spectrum = np.fft.rfft(values)
    amplitude = np.abs(spectrum) / len(values)
    if len(values) % 2 == 0:
        amplitude[1:-1] *= 2.0
    else:
        amplitude[1:] *= 2.0
    dbfs = 20.0 * np.log10(np.maximum(amplitude, 1e-15))
    frequency = np.fft.rfftfreq(len(values), d=1.0 / sample_rate)
    return frequency, dbfs


def normalized_autocorrelation(samples: np.ndarray, max_lag: int = 2048) -> np.ndarray:
    """Mean-centered, non-circular linear autocorrelation normalized at lag 0."""
    values = np.asarray(samples, dtype=np.float64)
    if values.ndim != 1:
        raise ValueError("autocorrelation requires a one-dimensional signal")
    if len(values) == 0:
        return np.empty(0, dtype=np.float64)
    centered = values - np.mean(values)
    lag_count = min(max(0, max_lag), len(values) - 1)
    if not np.any(centered):
        return np.zeros(lag_count + 1, dtype=np.float64)
    fft_length = 1 << (2 * len(values) - 1).bit_length()
    transformed = np.fft.rfft(centered, n=fft_length)
    correlation = np.fft.irfft(transformed * np.conjugate(transformed), n=fft_length)
    correlation = correlation[:lag_count + 1]
    return correlation / correlation[0]


def histogram(samples: np.ndarray, bins: int = 128) -> tuple[np.ndarray, np.ndarray]:
    values = np.asarray(samples, dtype=np.float64)
    if values.ndim != 1 or len(values) == 0:
        raise ValueError("histogram requires a non-empty one-dimensional signal")
    counts, edges = np.histogram(values, bins=bins, range=(float(values.min()), float(values.max())))
    return (edges[:-1] + edges[1:]) / 2.0, counts


def _polyline(xs, ys, x, y, width, height, x_min, x_max, y_min, y_max, color, max_points=1600):
    if len(xs) == 0:
        return ""
    stride = max(1, int(np.ceil(len(xs) / max_points)))
    indices = np.arange(0, len(xs), stride, dtype=np.int64)
    if indices[-1] != len(xs) - 1:
        indices = np.append(indices, len(xs) - 1)
    x_values = np.asarray(xs)[indices]
    y_values = np.asarray(ys)[indices]
    x_span = x_max - x_min or 1.0
    y_span = y_max - y_min or 1.0
    points = []
    for xv, yv in zip(x_values, y_values):
        px = x + (float(xv) - x_min) * width / x_span
        py = y + height - (float(yv) - y_min) * height / y_span
        points.append(f"{px:.2f},{py:.2f}")
    return f'<polyline fill="none" stroke="{color}" stroke-width="1.35" points="{" ".join(points)}"/>'


def _panel(title, x_label, y_label, bounds, series, width=720, height=420):
    x_min, x_max, y_min, y_max = bounds
    left, top = 76, 48
    plot_w, plot_h = width - 112, height - 112
    out = [f'<g transform="translate(0,0)"><rect x="0" y="0" width="{width}" height="{height}" rx="8" fill="#fff" stroke="#cbd5e1"/>']
    out.append(f'<text x="{width/2:.1f}" y="26" text-anchor="middle" class="title">{escape(title)}</text>')
    for tick in range(5):
        tx = left + plot_w * tick / 4
        ty = top + plot_h * tick / 4
        xv = x_min + (x_max - x_min) * tick / 4
        yv = y_max - (y_max - y_min) * tick / 4
        out.append(f'<line x1="{tx:.2f}" y1="{top}" x2="{tx:.2f}" y2="{top+plot_h}" class="grid"/>')
        out.append(f'<line x1="{left}" y1="{ty:.2f}" x2="{left+plot_w}" y2="{ty:.2f}" class="grid"/>')
        out.append(f'<text x="{tx:.2f}" y="{top+plot_h+20}" text-anchor="middle" class="tick">{xv:.4g}</text>')
        out.append(f'<text x="{left-9}" y="{ty+4:.2f}" text-anchor="end" class="tick">{yv:.4g}</text>')
    out.append(f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" fill="none" stroke="#475569"/>')
    for label, xs, ys, color in series:
        out.append(_polyline(xs, ys, left, top, plot_w, plot_h, x_min, x_max, y_min, y_max, color))
    out.append(f'<text x="{left+plot_w/2:.1f}" y="{height-14}" text-anchor="middle" class="axis">{escape(x_label)}</text>')
    out.append(f'<text x="17" y="{top+plot_h/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 17 {top+plot_h/2:.1f})">{escape(y_label)}</text>')
    legend_x = left + 8
    for label, _xs, _ys, color in series:
        out.append(f'<line x1="{legend_x}" y1="{top+15}" x2="{legend_x+22}" y2="{top+15}" stroke="{color}" stroke-width="2"/>')
        out.append(f'<text x="{legend_x+27}" y="{top+19}" class="legend">{escape(label)}</text>')
        legend_x += 115 if len(label) < 10 else 165
    out.append('</g>')
    return "".join(out)


def write_analysis_svg(path: str | Path, original: np.ndarray, permuted: np.ndarray, sample_rate: int) -> None:
    """Export waveform, spectrum, amplitude distribution, and autocorrelation plots."""
    original = np.asarray(original, dtype=np.float32)
    permuted = np.asarray(permuted, dtype=np.float32)
    if original.ndim != 1 or permuted.ndim != 1 or len(original) != len(permuted) or not len(original):
        raise ValueError("analysis inputs must be non-empty, same-length mono arrays")
    canvas_w, canvas_h = 1500, 1020
    panel_w, panel_h = 720, 420
    waveform_count = min(len(original), int(sample_rate * 0.1))
    times = np.arange(waveform_count, dtype=np.float64) / sample_rate
    wave_min = float(min(original[:waveform_count].min(), permuted[:waveform_count].min()))
    wave_max = float(max(original[:waveform_count].max(), permuted[:waveform_count].max()))
    wave_pad = max((wave_max - wave_min) * 0.06, 1e-6)
    frequency, original_db = single_sided_spectrum(original, sample_rate)
    _, permuted_db = single_sided_spectrum(permuted, sample_rate)
    hist_x, hist_original = histogram(original)
    _, hist_permuted = histogram(permuted)
    autocorr_original = normalized_autocorrelation(original)
    autocorr_permuted = normalized_autocorrelation(permuted)
    lag = np.arange(len(autocorr_original))
    panels = [
        (70, 60, _panel("Waveform — first 100 ms", "Time (s)", "Amplitude", (0.0, float(times[-1]) if len(times) > 1 else 1.0 / sample_rate, wave_min-wave_pad, wave_max+wave_pad), [
            ("Original", times, original[:waveform_count], "#2563eb"), ("Permuted", times, permuted[:waveform_count], "#dc2626")], panel_w, panel_h)),
        (800, 60, _panel("Single-sided spectrum — rectangular 1 s record", "Frequency (Hz)", "Magnitude (dBFS)", (0.0, sample_rate/2.0, -120.0, 0.0), [
            ("Original", frequency, original_db, "#2563eb"), ("Permuted", frequency, permuted_db, "#dc2626")], panel_w, panel_h)),
        (70, 520, _panel("Amplitude distribution — shared 128-bin range", "Amplitude", "Sample count", (float(hist_x[0]), float(hist_x[-1]), 0.0, float(max(hist_original.max(), hist_permuted.max()) * 1.08)), [
            ("Original", hist_x, hist_original, "#2563eb"), ("Permuted", hist_x, hist_permuted, "#dc2626")], panel_w, panel_h)),
        (800, 520, _panel("Mean-centered linear autocorrelation", "Lag (samples)", "R[k] / R[0]", (0.0, float(lag[-1]) if len(lag) > 1 else 1.0, -1.0, 1.0), [
            ("Original", lag, autocorr_original, "#2563eb"), ("Permuted", lag, autocorr_permuted, "#dc2626")], panel_w, panel_h)),
    ]
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{canvas_w}" height="{canvas_h}" viewBox="0 0 {canvas_w} {canvas_h}">']
    svg.append('<style>text{font-family:Segoe UI,Arial,sans-serif;fill:#0f172a}.title{font-size:16px;font-weight:600}.axis{font-size:12px}.tick,.legend{font-size:10px}.grid{stroke:#e2e8f0;stroke-width:1}</style>')
    svg.append('<rect width="100%" height="100%" fill="#f8fafc"/>')
    svg.append('<text x="750" y="30" text-anchor="middle" class="title">EXP-001 • Seed-Controlled Sample Permutation</text>')
    for x, y, panel in panels:
        svg.append(f'<g transform="translate({x},{y})">{panel}</g>')
    svg.append('<text x="750" y="1008" text-anchor="middle" class="tick">Analysis only: original and permuted use the same input; waveform view shows first 100 ms; spectrum is unwindowed; autocorrelation is mean-centered and normalized at lag 0.</text>')
    svg.append('</svg>')
    Path(path).write_text("\n".join(svg) + "\n", encoding="utf-8")
