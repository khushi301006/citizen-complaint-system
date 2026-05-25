"""
pages/complaint_map.py
Interactive complaint map built with Folium + streamlit-folium.
Markers: Red=High, Orange=Medium, Green=Low priority.
"""

import streamlit as st
import pandas as pd
from streamlit_folium import st_folium
from utils.db import fetch_complaints_filtered
from utils.map_utils import build_complaint_map
from utils.data_loader import (
    get_unique_areas, get_unique_categories,
    get_unique_statuses, get_unique_priorities
)


def show():
    st.markdown("## 🗺️ Smart City Complaint Map")
    st.markdown(
        "Live map of all registered complaints across Delhi zones. "
        "Markers are colour-coded by priority. Zone circles show AQI context from sensor data."
    )
    st.divider()

    # ── Legend ─────────────────────────────────────────────────────────────────
    col_l1, col_l2, col_l3, col_l4 = st.columns(4)
    col_l1.markdown("🔴 **High Priority**")
    col_l2.markdown("🟠 **Medium Priority**")
    col_l3.markdown("🟢 **Low Priority**")
    col_l4.markdown("🔵 **Zone AQI Circle**")

    st.divider()

    # ── Sidebar filters ────────────────────────────────────────────────────────
    with st.expander("🔎 Map Filters", expanded=False):
        fc1, fc2 = st.columns(2)
        with fc1:
            sel_area     = st.selectbox("Area",     ["All"] + get_unique_areas(),      key="map_area")
            sel_status   = st.selectbox("Status",   ["All"] + get_unique_statuses(),   key="map_status")
        with fc2:
            sel_category = st.selectbox("Category", ["All"] + get_unique_categories(), key="map_cat")
            sel_priority = st.selectbox("Priority", ["All"] + get_unique_priorities(),  key="map_prio")

        show_zones = st.checkbox("Show Zone AQI layer", value=True, key="map_zones")

    # ── Load complaints ────────────────────────────────────────────────────────
    df = fetch_complaints_filtered(
        area     = None if sel_area     == "All" else sel_area,
        category = None if sel_category == "All" else sel_category,
        status   = None if sel_status   == "All" else sel_status,
        priority = None if sel_priority == "All" else sel_priority,
    )

    st.markdown(f"📍 Showing **{len(df)}** complaint(s) on map")

    # ── Build and render map ───────────────────────────────────────────────────
    try:
        folium_map = build_complaint_map(df, show_zone_layer=show_zones)
        st_folium(folium_map, width=None, height=600, returned_objects=[])
    except Exception as e:
        st.error(f"❌ Map rendering error: {e}")
        st.info("Make sure `folium` and `streamlit-folium` are installed.")

    # ── Stats below map ────────────────────────────────────────────────────────
    if not df.empty:
        st.divider()
        st.markdown("### 📊 Complaint Breakdown (Current Filter)")
        b1, b2, b3 = st.columns(3)
        with b1:
            st.markdown("**By Priority**")
            st.dataframe(df["priority"].value_counts().rename("Count"), use_container_width=True)
        with b2:
            st.markdown("**By Category**")
            st.dataframe(df["category"].value_counts().rename("Count"), use_container_width=True)
        with b3:
            st.markdown("**By Status**")
            st.dataframe(df["status"].value_counts().rename("Count"), use_container_width=True)
