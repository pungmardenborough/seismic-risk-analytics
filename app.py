"""Interactive Streamlit + Plotly Dashboard for Seismic Risk Analytics."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from scripts.fetch_data import run_etl
from src.analytics import (
    compute_depth_profile,
    compute_regional_summary,
    fit_gutenberg_richter,
    load_earthquakes,
)

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "earthquakes.csv"

st.set_page_config(page_title="Seismic Risk Analytics", page_icon="🌋", layout="wide")


@st.cache_data(show_spinner=False)
def get_data():
    if not DATA_PATH.exists():
        run_etl(DATA_PATH.parent)
    rows = load_earthquakes(DATA_PATH)
    return rows, pd.DataFrame(rows)


rows, df = get_data()

st.sidebar.title("🌋 Seismic Controls")
if st.sidebar.button("🔄 Refresh USGS Feed", use_container_width=True):
    run_etl(DATA_PATH.parent)
    st.cache_data.clear()
    st.rerun()

regions = sorted(df["region_tag"].unique().tolist())
sel_regions = st.sidebar.multiselect("Regions", regions, default=regions)
min_mag = st.sidebar.slider("Minimum Magnitude", 5.0, 7.5, 5.0, 0.1)

view_df = df[(df["region_tag"].isin(sel_regions)) & (df["magnitude"] >= min_mag)]
view_rows = view_df.to_dict("records")
gr = fit_gutenberg_richter(view_rows)
indo_count = int((view_df["region_tag"] == "Indonesia / SE Asia").sum())

st.title("Seismic Risk Analytics — Global Earthquake Hazard Modeling")
st.markdown("Geospatial seismic hazard analytics & **Gutenberg-Richter power-law modeling** using live **USGS Earthquake Hazards GeoJSON API**.")

k1, k2, k3, k4 = st.columns(4)
k1.metric("M5.0+ Events", f"{len(view_df):,}")
k2.metric("Max Magnitude", f"M{view_df['magnitude'].max():.1f}" if not view_df.empty else "N/A")
k3.metric("Gutenberg-Richter b-value", f"{gr['b_value']:.2f}")
k4.metric("Indonesia / SE Asia Events", f"{indo_count:,}")

tab1, tab2, tab3 = st.tabs(["🗺️ Global Seismic Map", "📉 Gutenberg-Richter & Depth", "📋 Regional Summary & Data"])

with tab1:
    fig_map = px.scatter_geo(
        view_df,
        lat="latitude",
        lon="longitude",
        color="region_tag",
        size="magnitude",
        hover_name="place",
        hover_data=["magnitude", "depth_km", "time_utc"],
        template="plotly_dark",
        title="Global Earthquake Epicenters",
    )
    st.plotly_chart(fig_map, use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        pts = gr["points"]
        fig_gr = go.Figure()
        fig_gr.add_trace(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="markers", name="Observed log10(N >= M)"))
        if pts:
            xs = np.array([p[0] for p in pts])
            ys = gr["a_value"] - gr["b_value"] * xs
            fig_gr.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=f"OLS Fit (b={gr['b_value']:.2f})", line=dict(dash="dash", color="#34D399")))
        fig_gr.update_layout(template="plotly_dark", title=f"Gutenberg-Richter Law (R² = {gr['r_squared']:.3f})", xaxis_title="Magnitude (M)", yaxis_title="log10 N(≥ M)")
        st.plotly_chart(fig_gr, use_container_width=True)
    with c2:
        fig_depth = px.scatter(view_df, x="magnitude", y="depth_km", color="region_tag", hover_name="place", template="plotly_dark", title="Focal Depth (km) vs. Magnitude")
        fig_depth.update_yaxes(autorange="reversed")
        st.plotly_chart(fig_depth, use_container_width=True)

with tab3:
    st.subheader("Regional Seismic Energy & Depth Summary")
    st.dataframe(pd.DataFrame(compute_regional_summary(view_rows)), use_container_width=True)
    st.subheader("Depth Zone Profile")
    st.json(compute_depth_profile(view_rows))
    st.dataframe(view_df.sort_values("magnitude", ascending=False).head(50), use_container_width=True)
