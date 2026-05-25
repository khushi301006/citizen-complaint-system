"""
utils/map_utils.py
Builds Folium maps for the Complaint Map page.
Marker colours: Red=High, Orange=Medium, Green=Low.
"""

import folium
import pandas as pd
from utils.data_loader import get_zone_summary

# Delhi city centre
DELHI_CENTER = [28.6139, 77.2090]

PRIORITY_MARKER_COLOR = {
    "High":   "red",
    "Medium": "orange",
    "Low":    "green",
}

CATEGORY_ICON = {
    "Potholes":            "road",
    "Garbage Overflow":    "trash",
    "Broken Streetlights": "lightbulb-o",
    "Water Leakage":       "tint",
    "Traffic Issues":      "car",
}


def build_complaint_map(df: pd.DataFrame, show_zone_layer: bool = True) -> folium.Map:
    """
    Build and return a Folium map with complaint markers.

    Parameters
    ----------
    df : pd.DataFrame
        Complaints DataFrame (must have lat, lng, priority, category, status, area, complaint_id).
    show_zone_layer : bool
        Whether to add a semi-transparent zone overlay layer.
    """
    m = folium.Map(
        location=DELHI_CENTER,
        zoom_start=11,
        tiles="CartoDB dark_matter",
    )

    # ── Zone summary circles (optional context layer) ──────────────────────────
    if show_zone_layer:
        try:
            zone_df = get_zone_summary()
            if not zone_df.empty:
                fg_zones = folium.FeatureGroup(name="📍 Delhi Zones", show=True)
                for _, row in zone_df.iterrows():
                    aqi_val  = row.get("aqi_value", 100)
                    zone_nm  = row.get("zone_name", "Zone")
                    aqi_cat  = row.get("aqi_category", "N/A")
                    cong     = row.get("congestion_level", 0)
                    temp     = row.get("temperature", 0)

                    # Colour circle by AQI category
                    aqi_color = {
                        "Good": "#27ae60", "Satisfactory": "#2ecc71",
                        "Moderate": "#f39c12", "Poor": "#e67e22",
                        "Very Poor": "#e74c3c", "Severe": "#8e44ad",
                    }.get(aqi_cat, "#7f8c8d")

                    folium.CircleMarker(
                        location=[row["lat"], row["lng"]],
                        radius=20,
                        color=aqi_color,
                        fill=True,
                        fill_opacity=0.15,
                        weight=1.5,
                        popup=folium.Popup(
                            f"""
                            <div style='font-family:Arial;min-width:160px'>
                            <b>🏙️ {zone_nm}</b><br/>
                            🌫️ AQI: <b>{aqi_val:.1f}</b> ({aqi_cat})<br/>
                            🚗 Congestion: <b>{cong:.2f}</b><br/>
                            🌡️ Temp: <b>{temp:.1f}°C</b>
                            </div>
                            """,
                            max_width=220,
                        ),
                        tooltip=f"🏙️ {zone_nm} — AQI: {aqi_val:.0f}",
                    ).add_to(fg_zones)
                fg_zones.add_to(m)
        except Exception as e:
            print(f"[MAP] zone layer error: {e}")

    # ── Complaint markers ──────────────────────────────────────────────────────
    if df.empty:
        folium.LayerControl().add_to(m)
        return m

    fg_high   = folium.FeatureGroup(name="🔴 High Priority",   show=True)
    fg_medium = folium.FeatureGroup(name="🟠 Medium Priority", show=True)
    fg_low    = folium.FeatureGroup(name="🟢 Low Priority",    show=True)

    feature_groups = {"High": fg_high, "Medium": fg_medium, "Low": fg_low}

    for _, row in df.iterrows():
        try:
            lat  = float(row.get("latitude",  DELHI_CENTER[0]))
            lng  = float(row.get("longitude", DELHI_CENTER[1]))
            prio = str(row.get("priority", "Medium"))
            cat  = str(row.get("category", ""))
            stat = str(row.get("status", ""))
            area = str(row.get("area", ""))
            cid  = str(row.get("complaint_id", ""))
            desc = str(row.get("description", ""))[:80]

            color = PRIORITY_MARKER_COLOR.get(prio, "blue")
            icon  = CATEGORY_ICON.get(cat, "info-sign")

            popup_html = f"""
            <div style='font-family:Arial;min-width:180px;'>
              <b style='color:{_hex_for(prio)}'>{cid}</b><br/>
              <b>{cat}</b><br/>
              📍 {area}<br/>
              🚦 Status: <b>{stat}</b><br/>
              ⚠️ Priority: <b>{prio}</b><br/>
              <small>{desc}…</small>
            </div>
            """

            marker = folium.Marker(
                location=[lat, lng],
                popup=folium.Popup(popup_html, max_width=240),
                tooltip=f"{cid} | {cat} | {prio}",
                icon=folium.Icon(color=color, icon=icon, prefix="fa"),
            )
            feature_groups.get(prio, fg_medium).add_child(marker)
        except Exception as e:
            print(f"[MAP] marker error for {row}: {e}")

    for fg in feature_groups.values():
        fg.add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)

    # Mini map plugin
    try:
        from folium.plugins import MiniMap
        MiniMap(toggle_display=True).add_to(m)
    except Exception:
        pass

    return m


def _hex_for(priority: str) -> str:
    return {"High": "#e74c3c", "Medium": "#e67e22", "Low": "#27ae60"}.get(priority, "#7f8c8d")
