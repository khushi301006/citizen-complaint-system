"""
utils/data_loader.py
Loads and merges all raw datasets from data/raw/.
Provides clean DataFrames for charts, maps, and ML modules.
"""

import os
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR  = os.path.join(BASE_DIR, "data", "raw")
PROC_DIR = os.path.join(BASE_DIR, "data", "processed")

os.makedirs(PROC_DIR, exist_ok=True)


# ── Zone metadata (from DRISHTI dataset) ──────────────────────────────────────
ZONES = {
    1:  {"name": "North Delhi",      "lat": 28.7041, "lng": 77.1025, "type": "residential"},
    2:  {"name": "South Delhi",      "lat": 28.4962, "lng": 77.2581, "type": "residential"},
    3:  {"name": "East Delhi",       "lat": 28.6274, "lng": 77.2974, "type": "mixed"},
    4:  {"name": "West Delhi",       "lat": 28.6508, "lng": 77.0862, "type": "mixed"},
    5:  {"name": "Central Delhi",    "lat": 28.6499, "lng": 77.2173, "type": "commercial"},
    6:  {"name": "Dwarka",           "lat": 28.5921, "lng": 77.0460, "type": "residential"},
    7:  {"name": "Rohini",           "lat": 28.7291, "lng": 77.1264, "type": "residential"},
    8:  {"name": "Noida Border",     "lat": 28.5833, "lng": 77.3167, "type": "industrial"},
    9:  {"name": "Gurugram Border",  "lat": 28.4900, "lng": 77.0900, "type": "commercial"},
    10: {"name": "New Delhi",        "lat": 28.6139, "lng": 77.2090, "type": "mixed"},
}
ZONE_NAMES = {v["name"]: k for k, v in ZONES.items()}


def load_complaints() -> pd.DataFrame:
    """Load complaints CSV and return a clean DataFrame."""
    try:
        path = os.path.join(RAW_DIR, "complaints.csv")
        df = pd.read_csv(path, parse_dates=["date_reported"])
        df["date_reported"] = pd.to_datetime(df["date_reported"], errors="coerce")
        df["month"] = df["date_reported"].dt.to_period("M").astype(str)
        df["day"]   = df["date_reported"].dt.date
        return df
    except Exception as e:
        print(f"[LOADER] load_complaints error: {e}")
        return pd.DataFrame()


def load_aqi() -> pd.DataFrame:
    """Load AQI dataset."""
    try:
        path = os.path.join(RAW_DIR, "aqi_data.csv")
        df = pd.read_csv(path, parse_dates=["datetime"])
        df["date"] = df["datetime"].dt.date
        df["zone_name"] = df["zone_id"].map(lambda z: ZONES.get(z, {}).get("name", str(z)))
        return df
    except Exception as e:
        print(f"[LOADER] load_aqi error: {e}")
        return pd.DataFrame()


def load_traffic() -> pd.DataFrame:
    """Load traffic dataset."""
    try:
        path = os.path.join(RAW_DIR, "traffic_data.csv")
        df = pd.read_csv(path, parse_dates=["datetime"])
        df["date"] = df["datetime"].dt.date
        df["zone_name"] = df["zone_id"].map(lambda z: ZONES.get(z, {}).get("name", str(z)))
        return df
    except Exception as e:
        print(f"[LOADER] load_traffic error: {e}")
        return pd.DataFrame()


def load_weather() -> pd.DataFrame:
    """Load weather dataset."""
    try:
        path = os.path.join(RAW_DIR, "weather_data.csv")
        df = pd.read_csv(path, parse_dates=["datetime"])
        df["date"] = df["datetime"].dt.date
        df["zone_name"] = df["zone_id"].map(lambda z: ZONES.get(z, {}).get("name", str(z)))
        return df
    except Exception as e:
        print(f"[LOADER] load_weather error: {e}")
        return pd.DataFrame()


def get_zone_summary() -> pd.DataFrame:
    """
    Aggregate AQI + traffic + weather per zone (latest snapshot)
    to provide context for the complaint map.
    """
    try:
        aqi_df = load_aqi()
        trf_df = load_traffic()
        wth_df = load_weather()

        aqi_latest = (aqi_df.sort_values("datetime")
                            .groupby("zone_id")
                            .last()
                            .reset_index()[["zone_id","aqi_value","aqi_category","pm25","pm10"]])

        trf_latest = (trf_df.sort_values("datetime")
                            .groupby("zone_id")
                            .last()
                            .reset_index()[["zone_id","congestion_level","avg_speed_kmh","vehicle_count"]])

        wth_latest = (wth_df.sort_values("datetime")
                            .groupby("zone_id")
                            .last()
                            .reset_index()[["zone_id","temperature","humidity","wind_speed","rainfall"]])

        df = aqi_latest.merge(trf_latest, on="zone_id", how="outer")
        df = df.merge(wth_latest, on="zone_id", how="outer")
        df["zone_name"] = df["zone_id"].map(lambda z: ZONES.get(int(z), {}).get("name", str(z)))
        df["lat"] = df["zone_id"].map(lambda z: ZONES.get(int(z), {}).get("lat", 28.6))
        df["lng"] = df["zone_id"].map(lambda z: ZONES.get(int(z), {}).get("lng", 77.2))
        return df
    except Exception as e:
        print(f"[LOADER] get_zone_summary error: {e}")
        return pd.DataFrame()


def get_unique_areas() -> list:
    """Return sorted list of unique area names."""
    return sorted(ZONES[z]["name"] for z in ZONES)


def get_unique_categories() -> list:
    return ["Potholes", "Garbage Overflow", "Broken Streetlights", "Water Leakage", "Traffic Issues"]


def get_unique_statuses() -> list:
    return ["Pending", "In Progress", "Resolved"]


def get_unique_priorities() -> list:
    return ["High", "Medium", "Low"]
