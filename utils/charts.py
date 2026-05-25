"""
utils/charts.py
All Plotly Express chart functions for the dashboard.
Each function accepts a DataFrame and returns a plotly Figure.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# ── Colour palette ─────────────────────────────────────────────────────────────
PRIORITY_COLORS = {"High": "#e74c3c", "Medium": "#e67e22", "Low": "#27ae60"}
STATUS_COLORS   = {"Pending": "#e74c3c", "In Progress": "#f39c12", "Resolved": "#27ae60"}
CATEGORY_COLORS = {
    "Potholes":            "#8e44ad",
    "Garbage Overflow":    "#16a085",
    "Broken Streetlights": "#d35400",
    "Water Leakage":       "#2980b9",
    "Traffic Issues":      "#c0392b",
}

CHART_TEMPLATE = "plotly_dark"


def chart_complaints_by_category(df: pd.DataFrame) -> go.Figure:
    """Bar chart: number of complaints per category."""
    if df.empty:
        return go.Figure()
    counts = df["category"].value_counts().reset_index()
    counts.columns = ["Category", "Count"]
    fig = px.bar(
        counts, x="Category", y="Count",
        color="Category",
        color_discrete_map=CATEGORY_COLORS,
        title="🗂️ Complaints by Category",
        template=CHART_TEMPLATE,
        text="Count",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Number of Complaints")
    return fig


def chart_complaints_by_area(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart: complaints per area."""
    if df.empty:
        return go.Figure()
    counts = df["area"].value_counts().reset_index()
    counts.columns = ["Area", "Count"]
    fig = px.bar(
        counts, x="Count", y="Area",
        orientation="h",
        color="Count",
        color_continuous_scale="Reds",
        title="📍 Complaints by Area",
        template=CHART_TEMPLATE,
        text="Count",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
    return fig


def chart_status_distribution(df: pd.DataFrame) -> go.Figure:
    """Donut chart: complaint status distribution."""
    if df.empty:
        return go.Figure()
    counts = df["status"].value_counts().reset_index()
    counts.columns = ["Status", "Count"]
    fig = px.pie(
        counts, values="Count", names="Status",
        color="Status",
        color_discrete_map=STATUS_COLORS,
        title="📊 Status Distribution",
        template=CHART_TEMPLATE,
        hole=0.45,
    )
    fig.update_traces(textinfo="percent+label")
    return fig


def chart_priority_distribution(df: pd.DataFrame) -> go.Figure:
    """Pie chart: priority distribution."""
    if df.empty:
        return go.Figure()
    counts = df["priority"].value_counts().reset_index()
    counts.columns = ["Priority", "Count"]
    fig = px.pie(
        counts, values="Count", names="Priority",
        color="Priority",
        color_discrete_map=PRIORITY_COLORS,
        title="🚦 Priority Distribution",
        template=CHART_TEMPLATE,
        hole=0.4,
    )
    fig.update_traces(textinfo="percent+label")
    return fig


def chart_daily_trends(df: pd.DataFrame) -> go.Figure:
    """Line chart: daily complaint count over time."""
    if df.empty or "date_reported" not in df.columns:
        return go.Figure()
    df2 = df.copy()
    df2["date"] = pd.to_datetime(df2["date_reported"]).dt.date
    daily = df2.groupby("date").size().reset_index(name="Count")
    fig = px.line(
        daily, x="date", y="Count",
        title="📅 Daily Complaint Trends",
        template=CHART_TEMPLATE,
        markers=True,
        color_discrete_sequence=["#3498db"],
    )
    fig.update_layout(xaxis_title="Date", yaxis_title="Complaints")
    return fig


def chart_monthly_trends(df: pd.DataFrame) -> go.Figure:
    """Bar chart: monthly complaint count."""
    if df.empty or "month" not in df.columns:
        return go.Figure()
    monthly = df.groupby("month").size().reset_index(name="Count")
    fig = px.bar(
        monthly, x="month", y="Count",
        title="📆 Monthly Complaint Trends",
        template=CHART_TEMPLATE,
        color="Count",
        color_continuous_scale="Blues",
        text="Count",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(xaxis_title="Month", yaxis_title="Complaints", coloraxis_showscale=False)
    return fig


def chart_category_status_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap: category × status counts."""
    if df.empty:
        return go.Figure()
    pivot = df.groupby(["category", "status"]).size().unstack(fill_value=0)
    fig = px.imshow(
        pivot,
        title="🔥 Category × Status Heatmap",
        template=CHART_TEMPLATE,
        color_continuous_scale="YlOrRd",
        text_auto=True,
        aspect="auto",
    )
    fig.update_layout(xaxis_title="Status", yaxis_title="Category")
    return fig


def chart_aqi_trend(aqi_df: pd.DataFrame, zone_name: str = None) -> go.Figure:
    """Line chart: AQI trend over time, optionally for one zone."""
    if aqi_df.empty:
        return go.Figure()
    df2 = aqi_df.copy()
    if zone_name:
        df2 = df2[df2["zone_name"] == zone_name]
    daily = df2.groupby("date")["aqi_value"].mean().reset_index()
    fig = px.line(
        daily, x="date", y="aqi_value",
        title=f"🌫️ AQI Trend {'— ' + zone_name if zone_name else '(All Zones)'}",
        template=CHART_TEMPLATE,
        color_discrete_sequence=["#e74c3c"],
    )
    fig.update_layout(xaxis_title="Date", yaxis_title="AQI Value")
    return fig


def chart_traffic_congestion(trf_df: pd.DataFrame) -> go.Figure:
    """Box plot: congestion level distribution per zone."""
    if trf_df.empty:
        return go.Figure()
    fig = px.box(
        trf_df, x="zone_name", y="congestion_level",
        title="🚗 Congestion Level by Zone",
        template=CHART_TEMPLATE,
        color="zone_name",
    )
    fig.update_layout(showlegend=False, xaxis_title="Zone", yaxis_title="Congestion Level")
    return fig
