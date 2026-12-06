"""Small dependency-free SVG line plots for EXP-005."""

from html import escape
from pathlib import Path

import numpy as np

COLORS = ("#1769aa", "#d1495b", "#168a63", "#8b5fbf", "#e08e0b")


def write_multi_panel_svg(path: str | Path, title: str, panels: list[dict]) -> None:
    width = 1200
    panel_height = 340
    height = 76 + panel_height * len(panels)
    chunks = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Segoe UI,Arial,sans-serif;fill:#202a34}.title{font-size:25px;font-weight:600}.ptitle{font-size:18px;font-weight:600}.label{font-size:13px}.legend{font-size:13px}.grid{stroke:#dce2e8;stroke-width:1}.axis{stroke:#53616e;stroke-width:1.2}</style>',
        f'<text class="title" x="{width/2}" y="38" text-anchor="middle">{escape(title)}</text>',
    ]
    for panel_index, panel in enumerate(panels):
        top = 60 + panel_index * panel_height
        left, right = 84.0, width - 38.0
        plot_top, plot_bottom = top + 42.0, top + 270.0
        series = panel["series"]
        all_x = [np.asarray(item["x"], dtype=np.float64) for item in series]
        all_y = [np.asarray(item["y"], dtype=np.float64) for item in series]
        if any(x.ndim != 1 or y.ndim != 1 or len(x) != len(y) or not np.isfinite(x).all() or not np.isfinite(y).all() for x, y in zip(all_x, all_y)):
            raise ValueError("plot series must contain equal-length finite vectors")
        x_min = min(float(x.min()) for x in all_x)
        x_max = max(float(x.max()) for x in all_x)
        y_min = min(float(y.min()) for y in all_y)
        y_max = max(float(y.max()) for y in all_y)
        if x_min == x_max:
            x_min, x_max = x_min - 1.0, x_max + 1.0
        if y_min == y_max:
            y_min, y_max = y_min - 1.0, y_max + 1.0
        padding = (y_max - y_min) * 0.06
        y_min, y_max = y_min - padding, y_max + padding

        chunks.append(f'<text class="ptitle" x="{left}" y="{top+23}">{escape(panel["title"])}</text>')
        for tick in range(5):
            fraction = tick / 4.0
            x_pos = left + fraction * (right - left)
            y_pos = plot_top + fraction * (plot_bottom - plot_top)
            x_value = x_min + fraction * (x_max - x_min)
            y_value = y_max - fraction * (y_max - y_min)
            chunks.append(f'<line class="grid" x1="{left}" y1="{y_pos:.2f}" x2="{right}" y2="{y_pos:.2f}"/>')
            chunks.append(f'<line class="grid" x1="{x_pos:.2f}" y1="{plot_top}" x2="{x_pos:.2f}" y2="{plot_bottom}"/>')
            chunks.append(f'<text class="label" x="{left-8}" y="{y_pos+4:.2f}" text-anchor="end">{y_value:.4g}</text>')
            chunks.append(f'<text class="label" x="{x_pos:.2f}" y="{plot_bottom+20}" text-anchor="middle">{x_value:.4g}</text>')
        chunks.append(f'<line class="axis" x1="{left}" y1="{plot_bottom}" x2="{right}" y2="{plot_bottom}"/>')
        chunks.append(f'<line class="axis" x1="{left}" y1="{plot_top}" x2="{left}" y2="{plot_bottom}"/>')
        chunks.append(f'<text class="label" x="{(left+right)/2}" y="{plot_bottom+43}" text-anchor="middle">{escape(panel["x_label"])}</text>')
        chunks.append(f'<text class="label" transform="translate(22 {(plot_top+plot_bottom)/2}) rotate(-90)" text-anchor="middle">{escape(panel["y_label"])}</text>')

        for series_index, (item, x_values, y_values) in enumerate(zip(series, all_x, all_y)):
            points = []
            for x_value, y_value in zip(x_values, y_values):
                px = left + (float(x_value) - x_min) / (x_max - x_min) * (right - left)
                py = plot_bottom - (float(y_value) - y_min) / (y_max - y_min) * (plot_bottom - plot_top)
                points.append(f"{px:.2f},{py:.2f}")
            color = item.get("color", COLORS[series_index % len(COLORS)])
            dash = ' stroke-dasharray="7 5"' if item.get("dashed", False) else ""
            chunks.append(f'<polyline fill="none" stroke="{color}" stroke-width="1.8"{dash} points="{" ".join(points)}"/>')
            legend_x = left + (series_index % 4) * 268
            legend_y = top + 318
            chunks.append(f'<line x1="{legend_x}" y1="{legend_y}" x2="{legend_x+24}" y2="{legend_y}" stroke="{color}" stroke-width="2"{dash}/>')
            chunks.append(f'<text class="legend" x="{legend_x+31}" y="{legend_y+4}">{escape(item["name"])}</text>')
    chunks.append("</svg>")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(chunks) + "\n", encoding="utf-8", newline="\n")
