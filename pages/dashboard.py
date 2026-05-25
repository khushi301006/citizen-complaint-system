"""
pages/dashboard.py
Interactive analytics dashboard — KPI cards + Plotly charts.
"""

import streamlit as st
import pandas as pd
from utils.db import fetch_all_complaints
from utils.data_loader import load_aqi, load_traffic
from utils.helpers import compute_kpis
from utils.charts import (
    chart_complaints_by_category,
    chart_complaints_by_area,
    chart_status_distribution,
    chart_priority_distribution,
    chart_daily_trends,
    chart_monthly_trends,
    chart_category_status_heatmap,
    chart_aqi_trend,
    chart_traffic_congestion,
)


def show():
    st.markdown("## 📊 Dashboard Analytics")
    st.markdown("Real-time insights derived from citizen complaints and Delhi environmental data.")
    st.divider()

    # ── Load data ──────────────────────────────────────────────────────────────
    df = fetch_all_complaints()

    if df.empty:
        st.warning("⚠️ No complaint data found. Register some complaints first!")
        return

    # Ensure date column is datetime
    df["date_reported"] = pd.to_datetime(df["date_reported"], errors="coerce")
    df["month"] = df["date_reported"].dt.to_period("M").astype(str)

    # ── KPI Cards ──────────────────────────────────────────────────────────────
    kpis = compute_kpis(df)

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("📋 Total Complaints",    kpis["total"])
    k2.metric("⏳ Pending",             kpis["pending"],
              delta=f"-{kpis['pending']} to resolve", delta_color="inverse")
    k3.metric("🔧 In Progress",         kpis["in_progress"])
    k4.metric("✅ Resolved",            kpis["resolved"],
              delta=f"+{kpis['resolved']} done", delta_color="normal")
    k5.metric("🔴 High Priority",       kpis["high"],
              delta_color="inverse")

    st.divider()

    # ── Row 1: Category + Area ─────────────────────────────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(chart_complaints_by_category(df), use_container_width=True)
    with col2:
        st.plotly_chart(chart_complaints_by_area(df), use_container_width=True)

    # ── Row 2: Status + Priority ───────────────────────────────────────────────
    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(chart_status_distribution(df), use_container_width=True)
    with col4:
        st.plotly_chart(chart_priority_distribution(df), use_container_width=True)

    # ── Row 3: Daily + Monthly trends ─────────────────────────────────────────
    st.plotly_chart(chart_daily_trends(df), use_container_width=True)
    st.plotly_chart(chart_monthly_trends(df), use_container_width=True)

    # ── Row 4: Heatmap ─────────────────────────────────────────────────────────
    st.plotly_chart(chart_category_status_heatmap(df), use_container_width=True)

    # ── Row 5: DRISHTI Environmental Data ──────────────────────────────────────
    st.divider()
    st.markdown("### 🌍 Environmental Context (Delhi Zones — DRISHTI Dataset)")

    with st.expander("📈 AQI & Traffic Trends from Sensor Data", expanded=True):
        tab_aqi, tab_traf = st.tabs(["🌫️ AQI Trends", "🚗 Traffic Congestion"])
        with tab_aqi:
            aqi_df = load_aqi()
            if not aqi_df.empty:
                zones_available = sorted(aqi_df["zone_name"].unique())
                sel_zone = st.selectbox("Select Zone", ["All Zones"] + zones_available, key="aqi_zone")
                zone_filter = None if sel_zone == "All Zones" else sel_zone
                st.plotly_chart(chart_aqi_trend(aqi_df, zone_filter), use_container_width=True)
            else:
                st.info("AQI data not available.")
        with tab_traf:
            trf_df = load_traffic()
            if not trf_df.empty:
                st.plotly_chart(chart_traffic_congestion(trf_df), use_container_width=True)
            else:
                st.info("Traffic data not available.")
