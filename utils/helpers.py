"""
utils/helpers.py
Shared helper / utility functions used across pages.
"""

import os
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR  = os.path.join(BASE_DIR, "data", "raw")
PROC_DIR = os.path.join(BASE_DIR, "data", "processed")


def append_complaint_to_csv(complaint: dict) -> bool:
    """
    Append a single complaint dict to data/raw/complaints.csv.
    Creates the file with a header if it doesn't exist.
    """
    try:
        path = os.path.join(RAW_DIR, "complaints.csv")
        df_new = pd.DataFrame([complaint])
        if os.path.exists(path):
            df_new.to_csv(path, mode="a", header=False, index=False)
        else:
            df_new.to_csv(path, index=False)
        return True
    except Exception as e:
        print(f"[HELPER] append_complaint_to_csv error: {e}")
        return False


def export_dataframe_to_csv(df: pd.DataFrame, filename: str) -> str:
    """
    Save a DataFrame to data/processed/ and return the file path.
    """
    try:
        os.makedirs(PROC_DIR, exist_ok=True)
        path = os.path.join(PROC_DIR, filename)
        df.to_csv(path, index=False)
        return path
    except Exception as e:
        print(f"[HELPER] export_dataframe_to_csv error: {e}")
        return ""


def format_date(dt) -> str:
    """Return a formatted date string."""
    try:
        if isinstance(dt, str):
            dt = datetime.strptime(dt[:10], "%Y-%m-%d")
        return dt.strftime("%d %b %Y")
    except Exception:
        return str(dt)


def priority_badge(priority: str) -> str:
    """Return an emoji badge for a priority level."""
    return {"High": "🔴 High", "Medium": "🟠 Medium", "Low": "🟢 Low"}.get(priority, priority)


def status_badge(status: str) -> str:
    """Return an emoji badge for a status."""
    return {
        "Pending": "⏳ Pending",
        "In Progress": "🔧 In Progress",
        "Resolved": "✅ Resolved",
    }.get(status, status)


def category_icon(category: str) -> str:
    """Return an emoji icon for a complaint category."""
    return {
        "Potholes":            "🕳️",
        "Garbage Overflow":    "🗑️",
        "Broken Streetlights": "💡",
        "Water Leakage":       "💧",
        "Traffic Issues":      "🚦",
    }.get(category, "📋")


def get_priority_color(priority: str) -> str:
    """Return hex color for a priority level."""
    return {"High": "#e74c3c", "Medium": "#e67e22", "Low": "#27ae60"}.get(priority, "#7f8c8d")


def get_status_color(status: str) -> str:
    """Return hex color for a status."""
    return {
        "Pending":     "#e74c3c",
        "In Progress": "#f39c12",
        "Resolved":    "#27ae60",
    }.get(status, "#7f8c8d")


def compute_kpis(df: pd.DataFrame) -> dict:
    """Compute KPI metrics from a complaints DataFrame."""
    if df.empty:
        return {"total": 0, "pending": 0, "resolved": 0, "high": 0, "in_progress": 0}
    return {
        "total":       len(df),
        "pending":     len(df[df["status"] == "Pending"]),
        "in_progress": len(df[df["status"] == "In Progress"]),
        "resolved":    len(df[df["status"] == "Resolved"]),
        "high":        len(df[df["priority"] == "High"]),
    }
