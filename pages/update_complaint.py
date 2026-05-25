"""
pages/update_complaint.py
Admin page to update complaint status.
"""

import streamlit as st
from utils.db import fetch_all_complaints, update_complaint_status, fetch_complaint_by_id
from utils.helpers import priority_badge, status_badge, category_icon
from utils.data_loader import get_unique_statuses


def show():
    st.markdown("## ✏️ Update Complaint Status")
    st.markdown("Search for a complaint by ID and update its resolution status.")
    st.divider()

    # ── Option 1: direct ID entry ──────────────────────────────────────────────
    st.markdown("### 🔑 Enter Complaint ID")
    col_id, col_btn = st.columns([3, 1])
    with col_id:
        complaint_id = st.text_input("Complaint ID", placeholder="e.g. CMP001", key="upd_id")
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        search_btn = st.button("🔍 Fetch", use_container_width=True)

    # ── Option 2: pick from table ──────────────────────────────────────────────
    with st.expander("📋 Or pick from all complaints"):
        df_all = fetch_all_complaints()
        if not df_all.empty:
            options = df_all.apply(
                lambda r: f"{r['complaint_id']} — {r['category']} ({r['status']})", axis=1
            ).tolist()
            selection = st.selectbox("Select Complaint", options, key="upd_sel")
            if st.button("Use selected", key="upd_use"):
                complaint_id = selection.split(" — ")[0]
                st.session_state["upd_id"] = complaint_id
                st.rerun()

    st.divider()

    # ── Display + update form ──────────────────────────────────────────────────
    if complaint_id:
        complaint = fetch_complaint_by_id(complaint_id.strip().upper())
        if not complaint:
            st.error(f"❌ Complaint **{complaint_id}** not found.")
            return

        st.markdown("### 📄 Complaint Details")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("ID",       complaint["complaint_id"])
        c2.metric("Category", complaint["category"])
        c3.metric("Priority", complaint["priority"])
        c4.metric("Current Status", complaint["status"])

        st.write(f"👤 **Citizen:** {complaint['citizen_name']}")
        st.write(f"📍 **Area:** {complaint['area']}")
        st.write(f"📝 **Description:** {complaint['description']}")
        st.write(f"📅 **Reported:** {complaint['date_reported']}")

        st.divider()
        st.markdown("### 🔄 Update Status")

        statuses = get_unique_statuses()
        current_idx = statuses.index(complaint["status"]) if complaint["status"] in statuses else 0

        new_status = st.selectbox(
            "New Status", statuses, index=current_idx, key="upd_new_status"
        )

        if st.button("💾 Update Status", type="primary", use_container_width=True):
            if new_status == complaint["status"]:
                st.info("ℹ️ Status is already set to that value.")
            else:
                ok = update_complaint_status(complaint["complaint_id"], new_status)
                if ok:
                    st.success(f"✅ Status updated to **{new_status}** for {complaint['complaint_id']}")
                    st.balloons()
                else:
                    st.error("❌ Failed to update status. Please try again.")
