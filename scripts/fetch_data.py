"""USGS Earthquake Hazards GeoJSON API ETL script."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

API_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
START_TIME = "2025-01-01"
END_TIME = "2025-12-31"
MIN_MAGNITUDE = 5.0


def classify_region(lat: float, lon: float) -> str:
    if -12.0 <= lat <= 10.0 and 94.0 <= lon <= 142.0:
        return "Indonesia / SE Asia"
    if -60.0 <= lat <= 65.0 and (lon >= 120.0 or lon <= -65.0):
        return "Pacific Ring"
    return "Rest of World"


def run_etl(output_dir: Path | None = None) -> tuple[Path, Path]:
    root = output_dir or Path(__file__).resolve().parent.parent / "data"
    root.mkdir(parents=True, exist_ok=True)

    resp = requests.get(
        API_URL,
        params={
            "format": "geojson",
            "starttime": START_TIME,
            "endtime": END_TIME,
            "minmagnitude": MIN_MAGNITUDE,
            "limit": 2000,
        },
        timeout=30,
    )
    resp.raise_for_status()
    features = resp.json().get("features", [])

    csv_path = root / "earthquakes.csv"
    rows_written = 0
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["event_id", "time_utc", "latitude", "longitude", "depth_km", "magnitude", "place", "region_tag"])
        for feat in features:
            props = feat.get("properties", {})
            geom = feat.get("geometry", {})
            coords = geom.get("coordinates", [None, None, None])
            mag = props.get("mag")
            if mag is None or coords[0] is None or coords[1] is None:
                continue
            lon, lat, depth = float(coords[0]), float(coords[1]), float(coords[2] or 0.0)
            ts_ms = props.get("time", 0)
            time_utc = datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([
                feat.get("id", ""),
                time_utc,
                round(lat, 4),
                round(lon, 4),
                round(depth, 2),
                round(float(mag), 2),
                props.get("place", ""),
                classify_region(lat, lon),
            ])
            rows_written += 1

    meta_path = root / "metadata.json"
    meta_path.write_text(
        json.dumps(
            {
                "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
                "source": "USGS Earthquake Hazards FDSN Event API",
                "start_time": START_TIME,
                "end_time": END_TIME,
                "min_magnitude": MIN_MAGNITUDE,
                "event_count": rows_written,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return csv_path, meta_path


if __name__ == "__main__":
    c, m = run_etl()
    print(f"Wrote {c} and {m}")
