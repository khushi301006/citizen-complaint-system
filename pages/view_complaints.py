"""
pages/view_complaints.py
View, search, and filter all complaints.
"""

import streamlit as st
import pandas as pd
from utils.db import fetch_complaints_filtered
from utils.helpers import priority_badge, status_badge, category_icon
from utils.data_loader import (
    get_unique_areas, get_unique_categories,
    get_unique_statuses, get_unique_priorities
)


def show():
    st.markdown("## 🔍 View Complaints")
    st.markdown("Search and filter all registered complaints.")
    st.divider()

    # ── Filters ────────────────────────────────────────────────────────────────
    with st.expander("🔎 Filters", expanded=True):
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            sel_area     = st.selectbox("Area",     ["All"] + get_unique_areas(),    key="vw_area")
            sel_status   = st.selectbox("Status",   ["All"] + get_unique_statuses(), key="vw_status")
        with fc2:
            sel_category = st.selectbox("Category", ["All"] + get_unique_categories(), key="vw_cat")
            sel_priority = st.selectbox("Priority", ["All"] + get_unique_priorities(),  key="vw_prio")
        with fc3:
            date_from = st.date_input("From Date", value=None, key="vw_from")
            date_to   = st.date_input("To Date",   value=None, key="vw_to")

        search_term = st.text_input("🔍 Search by Citizen Name or Description",
                                    placeholder="Type to search…", key="vw_search")

    # ── Fetch ──────────────────────────────────────────────────────────────────
    df = fetch_complaints_filtered(
        area     = None if sel_area     == "All" else sel_area,
        category = None if sel_category == "All" else sel_category,
        status   = None if sel_status   == "All" else sel_status,
        priority = None if sel_priority == "All" else sel_priority,
        date_from= date_from,
        date_to  = date_to,
    )

    # Text search
    if search_term and not df.empty:
        mask = (
            df["citizen_name"].str.contains(search_term, case=False, na=False) |
            df["description"].str.contains(search_term, case=False, na=False)
        )
        df = df[mask]

    st.markdown(f"**{len(df)} complaint(s) found**")
    st.divider()

    if df.empty:
        st.info("📭 No complaints match the selected filters.")
        return

    # ── Display ────────────────────────────────────────────────────────────────
    for _, row in df.iterrows():
        prio_color = {"High": "#e74c3c", "Medium": "#e67e22", "Low": "#27ae60"}.get(row["priority"], "#7f8c8d")
        stat_color = {"Pending": "#e74c3c", "In Progress": "#f39c12", "Resolved": "#27ae60"}.get(row["status"], "#7f8c8d")

        with st.expander(
            f"{category_icon(row['category'])} **{row['complaint_id']}** — {row['category']} | "
            f"{priority_badge(row['priority'])} | {status_badge(row['status'])}",
            expanded=False
        ):
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("ID",       row["complaint_id"])
            c2.metric("Priority", row["priority"])
            c3.metric("Status",   row["status"])
            c4.metric("Date",     str(row["date_reported"])[:10])

            st.write(f"👤 **Citizen:** {row['citizen_name']}")
            st.write(f"📍 **Area:** {row['area']}")
            st.write(f"📋 **Category:** {row['category']}")
            st.write(f"📝 **Description:** {row['description']}")
            st.write(f"🗺️ **Coordinates:** {row['latitude']}, {row['longitude']}")
