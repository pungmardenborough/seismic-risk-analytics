"""Generate dark-slate SVG charts from real USGS earthquake data."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analytics import fit_gutenberg_richter, load_earthquakes

FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"


def generate_global_map_svg(rows: list[dict[str, Any]], out_path: Path) -> None:
    width, height = 960, 480
    pad_l, pad_r, pad_t, pad_b = 50, 40, 75, 50
    plot_w, plot_h = width - pad_l - pad_r, height - pad_t - pad_b

    def sx(lon: float) -> float:
        return pad_l + ((lon + 180.0) / 360.0) * plot_w

    def sy(lat: float) -> float:
        clamped = max(-70.0, min(70.0, lat))
        return pad_t + plot_h - ((clamped + 70.0) / 140.0) * plot_h

    colors = {
        "Indonesia / SE Asia": "#34D399",
        "Pacific Ring": "#38BDF8",
        "Rest of World": "#818CF8",
    }

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="Global Seismic Activity Map">',
        f'  <rect width="{width}" height="{height}" rx="12" fill="#0D1117" />',
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="11.5" fill="none" stroke="#1E293B" />',
        f'  <text x="{pad_l}" y="38" fill="#F8FAFC" font-family="{FONT}" font-size="20" font-weight="700">Global M5.0+ Seismic Activity Distribution (2025)</text>',
        f'  <text x="{pad_l}" y="58" fill="#94A3B8" font-family="{FONT}" font-size="13">USGS Earthquake Hazards API  ·  {len(rows)} events scaled by magnitude</text>',
        f'  <line x1="{pad_l}" y1="{sy(0):.1f}" x2="{width - pad_r}" y2="{sy(0):.1f}" stroke="#1E293B" stroke-dasharray="4,4" />',
        f'  <line x1="{sx(0):.1f}" y1="{pad_t}" x2="{sx(0):.1f}" y2="{height - pad_b}" stroke="#1E293B" stroke-dasharray="4,4" />',
    ]

    for r in rows:
        cx, cy = sx(r["longitude"]), sy(r["latitude"])
        rad = max(2.2, (r["magnitude"] - 4.5) * 2.4)
        col = colors.get(r["region_tag"], "#818CF8")
        lines.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.1f}" fill="{col}" opacity="0.68" />')

    lx = pad_l
    for label, col in colors.items():
        lines.append(f'  <circle cx="{lx + 6}" cy="{height - 20}" r="5" fill="{col}" />')
        lines.append(f'  <text x="{lx + 16}" y="{height - 16}" fill="#CBD5E1" font-family="{FONT}" font-size="12">{label}</text>')
        lx += 170

    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def generate_gutenberg_richter_svg(rows: list[dict[str, Any]], out_path: Path) -> None:
    gr = fit_gutenberg_richter(rows)
    pts = gr["points"]
    width, height = 960, 480
    pad_l, pad_r, pad_t, pad_b = 80, 50, 78, 60
    plot_w, plot_h = width - pad_l - pad_r, height - pad_t - pad_b

    x_min, x_max = 4.9, 7.6
    y_min, y_max = 0.0, max(3.6, max((p[1] for p in pts), default=3.5) + 0.3)

    def sx(m: float) -> float:
        return pad_l + ((m - x_min) / (x_max - x_min)) * plot_w

    def sy(log_n: float) -> float:
        return pad_t + plot_h - ((log_n - y_min) / (y_max - y_min)) * plot_h

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="Gutenberg-Richter Law">',
        f'  <rect width="{width}" height="{height}" rx="12" fill="#0D1117" />',
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="11.5" fill="none" stroke="#1E293B" />',
        f'  <text x="{pad_l}" y="38" fill="#F8FAFC" font-family="{FONT}" font-size="20" font-weight="700">Gutenberg-Richter Magnitude-Frequency Law (2025)</text>',
        f'  <text x="{pad_l}" y="58" fill="#94A3B8" font-family="{FONT}" font-size="13">log₁₀ N(≥ M) = a − bM  ·  Power-law seismic hazard calibration</text>',
        f'  <rect x="{width - 235}" y="22" width="185" height="28" rx="14" fill="#1E293B" stroke="#334155" />',
        f'  <text x="{width - 142}" y="40" text-anchor="middle" fill="#38BDF8" font-family="{FONT}" font-size="12" font-weight="700">b = {gr["b_value"]:.2f}  ·  R² = {gr["r_squared"]:.3f}</text>',
    ]

    for yv in (0, 1, 2, 3):
        yy = sy(float(yv))
        lines.append(f'  <line x1="{pad_l}" y1="{yy:.1f}" x2="{width - pad_r}" y2="{yy:.1f}" stroke="#1E293B" />')
        lines.append(f'  <text x="{pad_l - 12}" y="{yy + 4:.1f}" text-anchor="end" fill="#64748B" font-family="{FONT}" font-size="11">10^{yv}</text>')

    y1 = gr["a_value"] - gr["b_value"] * x_min
    y2 = gr["a_value"] - gr["b_value"] * x_max
    lines.append(f'  <line x1="{sx(x_min):.1f}" y1="{sy(y1):.1f}" x2="{sx(x_max):.1f}" y2="{sy(y2):.1f}" stroke="#34D399" stroke-width="2.5" stroke-dasharray="6,5" />')

    for m, ln_n in pts:
        lines.append(f'  <circle cx="{sx(m):.1f}" cy="{sy(ln_n):.1f}" r="5.5" fill="#38BDF8" stroke="#0D1117" stroke-width="1.5" />')

    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def generate_depth_vs_mag_svg(rows: list[dict[str, Any]], out_path: Path) -> None:
    width, height = 960, 480
    pad_l, pad_r, pad_t, pad_b = 80, 50, 78, 60
    plot_w, plot_h = width - pad_l - pad_r, height - pad_t - pad_b

    x_min, x_max = 4.9, max(7.5, max((r["magnitude"] for r in rows), default=7.5) + 0.2)
    y_min, y_max = 0.0, 680.0

    def sx(m: float) -> float:
        return pad_l + ((m - x_min) / (x_max - x_min)) * plot_w

    def sy(d: float) -> float:
        return pad_t + (min(d, y_max) / y_max) * plot_h

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="Focal Depth vs Magnitude">',
        f'  <rect width="{width}" height="{height}" rx="12" fill="#0D1117" />',
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="11.5" fill="none" stroke="#1E293B" />',
        f'  <text x="{pad_l}" y="38" fill="#F8FAFC" font-family="{FONT}" font-size="20" font-weight="700">Focal Depth vs. Magnitude Profile (2025)</text>',
        f'  <text x="{pad_l}" y="58" fill="#94A3B8" font-family="{FONT}" font-size="13">Shallow (&lt;70 km), Intermediate (70–300 km), and Deep (&gt;300 km) subduction zones</text>',
        f'  <line x1="{pad_l}" y1="{sy(70):.1f}" x2="{width - pad_r}" y2="{sy(70):.1f}" stroke="#34D399" stroke-dasharray="5,4" opacity="0.6" />',
        f'  <line x1="{pad_l}" y1="{sy(300):.1f}" x2="{width - pad_r}" y2="{sy(300):.1f}" stroke="#818CF8" stroke-dasharray="5,4" opacity="0.6" />',
    ]

    for r in rows:
        d = r["depth_km"]
        col = "#34D399" if d < 70 else ("#38BDF8" if d <= 300 else "#818CF8")
        lines.append(f'  <circle cx="{sx(r["magnitude"]):.1f}" cy="{sy(d):.1f}" r="3.6" fill="{col}" opacity="0.65" />')

    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    rows = load_earthquakes(ROOT / "data" / "earthquakes.csv")
    assets = ROOT / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    generate_global_map_svg(rows, assets / "global_seismic_map.svg")
    generate_gutenberg_richter_svg(rows, assets / "gutenberg_richter.svg")
    generate_depth_vs_mag_svg(rows, assets / "depth_vs_magnitude.svg")
    print("Generated 3 Seismic SVG charts.")


if __name__ == "__main__":
    main()
