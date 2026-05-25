"""
pages/delete_complaint.py
Admin page to delete complaints with confirmation.
"""

import streamlit as st
from utils.db import fetch_all_complaints, fetch_complaint_by_id, delete_complaint
from utils.helpers import priority_badge, status_badge


def show():
    st.markdown("## 🗑️ Delete Complaint")
    st.markdown("⚠️ **Warning:** Deletion is permanent and cannot be undone.")
    st.divider()

    # ── ID entry ───────────────────────────────────────────────────────────────
    col_id, col_btn = st.columns([3, 1])
    with col_id:
        complaint_id = st.text_input("Enter Complaint ID to Delete",
                                     placeholder="e.g. CMP005", key="del_id")
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        search = st.button("🔍 Fetch", use_container_width=True)

    # ── Quick picker ───────────────────────────────────────────────────────────
    with st.expander("📋 Pick from all complaints"):
        df_all = fetch_all_complaints()
        if not df_all.empty:
            opts = df_all.apply(
                lambda r: f"{r['complaint_id']} — {r['category']} ({r['area']})", axis=1
            ).tolist()
            sel = st.selectbox("Select", opts, key="del_sel")
            if st.button("Use selected", key="del_use"):
                st.session_state["del_id"] = sel.split(" — ")[0]
                st.rerun()

    st.divider()

    if not complaint_id:
        return

    complaint = fetch_complaint_by_id(complaint_id.strip().upper())
    if not complaint:
        st.error(f"❌ Complaint **{complaint_id}** not found.")
        return

    # ── Show complaint ─────────────────────────────────────────────────────────
    st.markdown("### 📄 Complaint to Delete")
    st.error(
        f"**{complaint['complaint_id']}** | {complaint['category']} | "
        f"{complaint['area']} | {priority_badge(complaint['priority'])} | {status_badge(complaint['status'])}"
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Citizen",  complaint["citizen_name"])
    c2.metric("Reported", str(complaint["date_reported"])[:10])
    c3.metric("Status",   complaint["status"])

    st.write(f"📝 **Description:** {complaint['description']}")

    # ── Confirmation ───────────────────────────────────────────────────────────
    st.divider()
    st.markdown("### ⚠️ Confirm Deletion")
    confirm_text = st.text_input(
        f'Type **{complaint["complaint_id"]}** to confirm deletion',
        key="del_confirm"
    )

    delete_btn = st.button("🗑️ Delete Permanently", type="primary",
                           use_container_width=True,
                           disabled=(confirm_text != complaint["complaint_id"]))

    if delete_btn:
        ok = delete_complaint(complaint["complaint_id"])

        if ok:
            st.success(
                f"✅ Complaint **{complaint['complaint_id']}** has been deleted."
            )

            # Clear state safely
            del st.session_state["del_id"]
            del st.session_state["del_confirm"]

            st.rerun()

        else:
            st.error("❌ Failed to delete. Please try again.")

