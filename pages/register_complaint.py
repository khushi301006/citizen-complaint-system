"""
pages/register_complaint.py
Citizen complaint registration form.
Saves to SQLite DB and appends to local CSV.
"""

import streamlit as st
from datetime import date
from utils.db import insert_complaint, get_next_complaint_id
from utils.helpers import append_complaint_to_csv, category_icon
from utils.data_loader import get_unique_areas, get_unique_categories, get_unique_priorities


def show():
    st.markdown("## 📝 Register a New Complaint")
    st.markdown("Fill in the form below to submit a civic complaint. It will be saved to the database and CSV file.")
    st.divider()

    categories  = get_unique_categories()
    areas       = get_unique_areas()
    priorities  = get_unique_priorities()

    with st.form("complaint_form", clear_on_submit=True):
        st.markdown("### 👤 Citizen Details")
        col1, col2 = st.columns(2)
        with col1:
            citizen_name = st.text_input("Citizen Name *", placeholder="e.g. Rahul Sharma")
        with col2:
            area = st.selectbox("Area / Zone *", areas)

        st.markdown("### 📋 Complaint Details")
        col3, col4 = st.columns(2)
        with col3:
            category = st.selectbox(
                "Complaint Category *",
                [f"{category_icon(c)} {c}" for c in categories]
            )
            # Strip icon prefix
            category = category.split(" ", 1)[1] if " " in category else category
        with col4:
            priority = st.selectbox("Priority *", priorities)

        description = st.text_area(
            "Description *",
            placeholder="Describe the civic issue in detail…",
            height=120,
        )

        st.markdown("### 📍 Location Coordinates")
        col5, col6 = st.columns(2)
        with col5:
            latitude = st.number_input(
                "Latitude", value=28.6139, min_value=28.3, max_value=29.0, format="%.6f",
                help="Delhi latitude range: 28.3 – 29.0"
            )
        with col6:
            longitude = st.number_input(
                "Longitude", value=77.2090, min_value=76.8, max_value=77.7, format="%.6f",
                help="Delhi longitude range: 76.8 – 77.7"
            )

        date_reported = st.date_input("Date Reported *", value=date.today())

        st.divider()
        submitted = st.form_submit_button("🚀 Submit Complaint", use_container_width=True, type="primary")

    if submitted:
        # Validation
        errors = []
        if not citizen_name.strip():
            errors.append("Citizen Name is required.")
        if not description.strip():
            errors.append("Description is required.")

        if errors:
            for err in errors:
                st.error(f"❌ {err}")
            return

        # Build complaint dict
        complaint_id = get_next_complaint_id()
        complaint = {
            "complaint_id":  complaint_id,
            "citizen_name":  citizen_name.strip(),
            "category":      category,
            "description":   description.strip(),
            "area":          area,
            "latitude":      round(latitude, 6),
            "longitude":     round(longitude, 6),
            "priority":      priority,
            "status":        "Pending",
            "date_reported": str(date_reported),
        }

        # Save to DB
        db_ok  = insert_complaint(complaint)
        # Append to CSV
        csv_ok = append_complaint_to_csv(complaint)

        if db_ok:
            st.success(f"✅ Complaint **{complaint_id}** submitted successfully!")
            st.balloons()

            with st.expander("📄 Complaint Summary", expanded=True):
                c1, c2, c3 = st.columns(3)
                c1.metric("Complaint ID", complaint_id)
                c2.metric("Priority",     priority)
                c3.metric("Status",       "Pending")
                st.write(f"**Category:** {category_icon(category)} {category}")
                st.write(f"**Area:** {area}")
                st.write(f"**Description:** {description}")
                st.write(f"**Date:** {date_reported}")

            if not csv_ok:
                st.warning("⚠️ Saved to database but CSV append failed.")
        else:
            st.error("❌ Failed to save complaint. Please try again.")
