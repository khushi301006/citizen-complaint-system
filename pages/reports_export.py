"""
pages/reports_export.py
Export filtered complaints and environmental data as CSV.
"""

import streamlit as st
import pandas as pd
from io import StringIO
from utils.db import fetch_complaints_filtered
from utils.data_loader import (
    load_aqi, load_traffic, load_weather,
    get_unique_areas, get_unique_categories,
    get_unique_statuses, get_unique_priorities
)
from utils.helpers import export_dataframe_to_csv, compute_kpis


def _df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def show():
    st.markdown("## 📤 Reports & Export")
    st.markdown("Filter and download complaint data as CSV files for offline analysis.")
    st.divider()

    tab_complaints, tab_env, tab_summary = st.tabs([
        "📋 Complaint Export", "🌍 Environmental Data Export", "📊 Summary Report"
    ])

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1: COMPLAINTS EXPORT
    # ══════════════════════════════════════════════════════════════════════════
    with tab_complaints:
        st.markdown("### 🔎 Filter Complaints")
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            sel_area     = st.selectbox("Area",     ["All"] + get_unique_areas(),      key="exp_area")
            sel_status   = st.selectbox("Status",   ["All"] + get_unique_statuses(),   key="exp_status")
        with fc2:
            sel_category = st.selectbox("Category", ["All"] + get_unique_categories(), key="exp_cat")
            sel_priority = st.selectbox("Priority", ["All"] + get_unique_priorities(),  key="exp_prio")
        with fc3:
            date_from = st.date_input("From Date", value=None, key="exp_from")
            date_to   = st.date_input("To Date",   value=None, key="exp_to")

        df = fetch_complaints_filtered(
            area     = None if sel_area     == "All" else sel_area,
            category = None if sel_category == "All" else sel_category,
            status   = None if sel_status   == "All" else sel_status,
            priority = None if sel_priority == "All" else sel_priority,
            date_from= date_from,
            date_to  = date_to,
        )

        st.markdown(f"**{len(df)} complaint(s) ready to export**")

        if not df.empty:
            st.dataframe(df, use_container_width=True, height=300)

            st.download_button(
                label="📥 Download Complaints CSV",
                data=_df_to_csv_bytes(df),
                file_name="complaints_export.csv",
                mime="text/csv",
                use_container_width=True,
                type="primary",
            )
        else:
            st.info("📭 No complaints found for the selected filters.")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2: ENVIRONMENTAL DATA EXPORT
    # ══════════════════════════════════════════════════════════════════════════
    with tab_env:
        st.markdown("### 🌍 Export Environmental Sensor Data (DRISHTI Dataset)")
        st.info("This data comes from the DRISHTI dataset: AQI, Traffic, and Weather readings across 10 Delhi zones.")

        env_col1, env_col2 = st.columns(2)

        with env_col1:
            st.markdown("#### 🌫️ AQI Data")
            aqi_df = load_aqi()
            if not aqi_df.empty:
                st.metric("Total AQI Readings", f"{len(aqi_df):,}")
                st.metric("Zones Covered", aqi_df["zone_id"].nunique())
                st.metric("Date Range",
                          f"{aqi_df['date'].min()} → {aqi_df['date'].max()}")
                st.download_button(
                    "📥 Download AQI CSV",
                    data=_df_to_csv_bytes(aqi_df),
                    file_name="aqi_export.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            st.markdown("#### 🚗 Traffic Data")
            trf_df = load_traffic()
            if not trf_df.empty:
                st.metric("Total Traffic Records", f"{len(trf_df):,}")
                st.download_button(
                    "📥 Download Traffic CSV",
                    data=_df_to_csv_bytes(trf_df),
                    file_name="traffic_export.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

        with env_col2:
            st.markdown("#### 🌡️ Weather Data")
            wth_df = load_weather()
            if not wth_df.empty:
                st.metric("Total Weather Records", f"{len(wth_df):,}")
                st.metric("Avg Temperature", f"{wth_df['temperature'].mean():.1f} °C")
                st.metric("Avg Humidity",    f"{wth_df['humidity'].mean():.1f} %")
                st.download_button(
                    "📥 Download Weather CSV",
                    data=_df_to_csv_bytes(wth_df),
                    file_name="weather_export.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 3: SUMMARY REPORT
    # ══════════════════════════════════════════════════════════════════════════
    with tab_summary:
        st.markdown("### 📊 Automated Summary Report")
        df_all = fetch_complaints_filtered()

        if df_all.empty:
            st.info("No complaint data available.")
            return

        kpis = compute_kpis(df_all)

        # KPIs
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total",       kpis["total"])
        k2.metric("Pending",     kpis["pending"])
        k3.metric("In Progress", kpis["in_progress"])
        k4.metric("Resolved",    kpis["resolved"])

        st.divider()

        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.markdown("**Complaints by Category**")
            st.dataframe(df_all["category"].value_counts().rename("Count"), use_container_width=True)
            st.markdown("**Complaints by Priority**")
            st.dataframe(df_all["priority"].value_counts().rename("Count"), use_container_width=True)
        with col_r2:
            st.markdown("**Complaints by Area**")
            st.dataframe(df_all["area"].value_counts().rename("Count"), use_container_width=True)
            st.markdown("**Complaints by Status**")
            st.dataframe(df_all["status"].value_counts().rename("Count"), use_container_width=True)

        # Build summary CSV
        summary = pd.DataFrame([{
            "Metric": k.replace("_", " ").title(), "Value": v
        } for k, v in kpis.items()])

        st.download_button(
            "📥 Download Summary Report CSV",
            data=_df_to_csv_bytes(summary),
            file_name="summary_report.csv",
            mime="text/csv",
            use_container_width=True,
            type="primary",
        )
