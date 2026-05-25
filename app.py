"""
app.py
Citizen Complaint Management System — Main Entry Point
Smart city analytics platform for Delhi civic complaints.

Dataset: DRISHTI (AQI, Traffic, Weather across 10 Delhi zones)

Run:
    streamlit run app.py
"""

import streamlit as st
import os
import sys

# ── Ensure project root is in path ────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Citizen Complaint Management System",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
    }
    [data-testid="stSidebar"] * {
        color: #ecf0f1 !important;
    }

    /* Main background */
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #0f3460;
        border-radius: 12px;
        padding: 1rem;
    }
    [data-testid="stMetricValue"] {
        font-size: 2rem !important;
        font-weight: 700 !important;
    }

    /* Buttons */
    [data-testid="stButton"] > button[kind="primary"] {
        background: linear-gradient(135deg, #e74c3c, #c0392b);
        border: none;
        border-radius: 8px;
        color: white;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    [data-testid="stButton"] > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(231,76,60,0.4);
    }

    /* Expander */
    [data-testid="stExpander"] {
        border: 1px solid #2c3e50;
        border-radius: 10px;
        margin-bottom: 0.5rem;
    }

    /* Divider */
    hr {
        border-color: #2c3e50;
    }

    /* Tabs */
    [data-testid="stTabs"] [role="tab"] {
        font-weight: 600;
    }

    /* Page title */
    h1, h2 { font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ── DB initialisation (runs once) ─────────────────────────────────────────────
from utils.db import initialize_database

@st.cache_resource
def _init_db():
    initialize_database()
    return True

_init_db()

# ── Sidebar navigation ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("# 🏙️ CCMS")
    st.markdown("**Citizen Complaint Management System**")
    st.markdown("*Delhi Smart City Platform*")
    st.divider()

    pages = {
        "📊 Dashboard":         "dashboard",
        "📝 Register Complaint": "register_complaint",
        "🔍 View Complaints":    "view_complaints",
        "✏️ Update Complaint":   "update_complaint",
        "🗑️ Delete Complaint":  "delete_complaint",
        "🗺️ Complaint Map":     "complaint_map",
        "🤖 ML Prediction":     "ml_prediction",
        "📤 Reports & Export":  "reports_export",
    }

    if "current_page" not in st.session_state:
        st.session_state.current_page = "dashboard"

    for label, key in pages.items():
        is_active = st.session_state.current_page == key
        if st.button(
            label,
            key=f"nav_{key}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
        ):
            st.session_state.current_page = key
            st.rerun()

    st.divider()
    st.markdown("#### 🗃️ Dataset Info")
    st.markdown(
        "📁 **DRISHTI** — 14,610 sensor readings  \n"
        "🌍 10 Delhi zones  \n"
        "📅 2024–2026  \n"
        "🌫️ AQI | 🚗 Traffic | 🌡️ Weather"
    )
    st.divider()
    st.caption("Built with Streamlit • SQLite • Scikit-learn • Folium • Plotly")

# ── Route to page ──────────────────────────────────────────────────────────────
current = st.session_state.get("current_page", "dashboard")

if current == "dashboard":
    from pages.dashboard import show
elif current == "register_complaint":
    from pages.register_complaint import show
elif current == "view_complaints":
    from pages.view_complaints import show
elif current == "update_complaint":
    from pages.update_complaint import show
elif current == "delete_complaint":
    from pages.delete_complaint import show
elif current == "complaint_map":
    from pages.complaint_map import show
elif current == "ml_prediction":
    from pages.ml_prediction import show
elif current == "reports_export":
    from pages.reports_export import show
else:
    from pages.dashboard import show

show()
