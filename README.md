# Seismic Risk Analytics — Geospatial & Earthquake Hazard Modeling

[![CI](https://github.com/pungmardenborough/seismic-risk-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/pungmardenborough/seismic-risk-analytics/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-38BDF8?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-34D399.svg)](LICENSE)

Geospatial seismic hazard analytics & **Gutenberg-Richter power-law modeling** using live **USGS Earthquake Hazards GeoJSON API** (2025 M5.0+ global events).

---

## Visual Insights (Generated from Live USGS Data)

### 1. Global M5.0+ Seismic Activity Map
<p align="center">
  <img src="./assets/global_seismic_map.svg" alt="Global Seismic Activity Map" width="100%" />
</p>

### 2. Gutenberg-Richter Magnitude-Frequency Law
<p align="center">
  <img src="./assets/gutenberg_richter.svg" alt="Gutenberg-Richter Law" width="100%" />
</p>

### 3. Focal Depth vs. Magnitude Profile
<p align="center">
  <img src="./assets/depth_vs_magnitude.svg" alt="Focal Depth vs Magnitude" width="100%" />
</p>

---

## Quickstart

```bash
pip install -r requirements.txt
python scripts/fetch_data.py
python scripts/generate_charts.py
streamlit run app.py
```
