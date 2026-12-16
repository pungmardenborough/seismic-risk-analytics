"""Gutenberg-Richter power-law fitting, depth profiling, and seismic energy."""

from __future__ import annotations

import csv
import math
from pathlib import Path
from typing import Any

import numpy as np


def load_earthquakes(csv_path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with Path(csv_path).open("r", encoding="utf-8", newline="") as f:
        for raw in csv.DictReader(f):
            rows.append(
                {
                    "event_id": raw["event_id"],
                    "time_utc": raw["time_utc"],
                    "latitude": float(raw["latitude"]),
                    "longitude": float(raw["longitude"]),
                    "depth_km": float(raw["depth_km"]),
                    "magnitude": float(raw["magnitude"]),
                    "place": raw["place"],
                    "region_tag": raw["region_tag"],
                }
            )
    return rows


def fit_gutenberg_richter(rows: list[dict[str, Any]], bin_width: float = 0.2) -> dict[str, Any]:
    """Fit log10(N >= M) = a - b * M via OLS."""
    mags = np.array([r["magnitude"] for r in rows], dtype=float)
    if mags.size < 5:
        return {"a_value": 0.0, "b_value": 0.0, "r_squared": 0.0, "points": []}

    m_min = math.floor(float(np.min(mags)) * 5) / 5.0
    m_max = math.floor(float(np.max(mags)) * 5) / 5.0
    bins = np.arange(m_min, min(m_max, m_min + 2.4) + 1e-6, bin_width)

    points: list[tuple[float, float]] = []
    for m in bins:
        cnt = int(np.sum(mags >= m - 1e-9))
        if cnt >= 2:
            points.append((round(float(m), 2), round(math.log10(cnt), 4)))

    if len(points) < 2:
        return {"a_value": 0.0, "b_value": 0.0, "r_squared": 0.0, "points": points}

    x = np.array([p[0] for p in points], dtype=float)
    y = np.array([p[1] for p in points], dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    y_pred = slope * x + intercept
    ss_res = float(np.sum((y - y_pred) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

    return {
        "a_value": round(float(intercept), 4),
        "b_value": round(float(-slope), 4),
        "r_squared": round(r2, 4),
        "points": points,
    }


def compute_depth_profile(rows: list[dict[str, Any]]) -> dict[str, dict[str, float | int]]:
    zones: dict[str, list[float]] = {
        "Shallow (<70 km)": [],
        "Intermediate (70-300 km)": [],
        "Deep (>300 km)": [],
    }
    for r in rows:
        d = r["depth_km"]
        if d < 70.0:
            zones["Shallow (<70 km)"].append(r["magnitude"])
        elif d <= 300.0:
            zones["Intermediate (70-300 km)"].append(r["magnitude"])
        else:
            zones["Deep (>300 km)"].append(r["magnitude"])

    return {
        k: {
            "count": len(v),
            "mean_magnitude": round(float(np.mean(v)), 2) if v else 0.0,
        }
        for k, v in zones.items()
    }


def compute_regional_summary(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_reg: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_reg.setdefault(r["region_tag"], []).append(r)

    summary: list[dict[str, Any]] = []
    for reg, items in by_reg.items():
        mags = [i["magnitude"] for i in items]
        depths = [i["depth_km"] for i in items]
        energy_j = sum(10 ** (1.5 * m + 4.8) for m in mags)
        summary.append(
            {
                "region_tag": reg,
                "count": len(items),
                "max_magnitude": max(mags),
                "mean_depth_km": round(float(np.mean(depths)), 1),
                "total_energy_joules": energy_j,
            }
        )
    return sorted(summary, key=lambda x: x["count"], reverse=True)
