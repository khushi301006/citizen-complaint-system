# 🏙️ Citizen Complaint Management System (CCMS)

A **Smart City Analytics Platform** for Delhi — citizens can report civic issues, and administrators can monitor, analyze, and resolve them using real environmental sensor data.

---

## 📌 Project Overview

CCMS is a full-stack data analytics project built entirely in Python using Streamlit. It combines:

- **Citizen complaint CRUD** (Create, Read, Update, Delete)
- **Interactive dashboard** with Plotly charts
- **Live Folium map** with colour-coded complaint markers
- **ML-based priority prediction** using Scikit-learn
- **Real DRISHTI environmental dataset** (AQI, Traffic, Weather — 14,610 readings across 10 Delhi zones)

---

## ✨ Features

| Feature | Description |
|---|---|
| 📝 Register Complaint | Submit civic issues with auto-generated IDs, saved to SQLite + CSV |
| 📊 Dashboard | KPI cards, 7+ Plotly charts, AQI & traffic trends |
| 🔍 View Complaints | Search + multi-filter (area, category, status, priority, date) |
| ✏️ Update Status | Admin status updates (Pending → In Progress → Resolved) |
| 🗑️ Delete Complaint | Safe deletion with typed-confirmation guard |
| 🗺️ Complaint Map | Folium map with priority-coloured markers + AQI zone circles |
| 🤖 ML Prediction | Train Random Forest / Logistic Regression / Naive Bayes; predict priority |
| 📤 Reports Export | Download filtered complaints + environmental data as CSV |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Database | SQLite + SQLAlchemy |
| Data | Pandas, NumPy |
| Charts | Plotly Express |
| Maps | Folium + streamlit-folium |
| ML | Scikit-learn, Joblib |

---

## 📁 Folder Structure

```
citizen-complaint-system/
│
├── app.py                        # Main Streamlit app (entry point)
│
├── data/
│   ├── raw/
│   │   ├── aqi_data.csv          # DRISHTI: AQI sensor readings (14,610 rows)
│   │   ├── traffic_data.csv      # DRISHTI: Traffic congestion data
│   │   ├── weather_data.csv      # DRISHTI: Weather data (temp, humidity, etc.)
│   │   ├── complaints.csv        # Citizen complaints (derived from DRISHTI zones)
│   │   └── users.csv             # Registered users
│   └── processed/                # Exported/processed CSVs land here
│
├── database/
│   └── complaints.db             # SQLite database (auto-created on first run)
│
├── models/
│   ├── priority_model.pkl        # Trained ML model (created after training)
│   └── vectorizer.pkl            # TF-IDF vectorizer
│
├── pages/
│   ├── dashboard.py              # Analytics dashboard
│   ├── register_complaint.py     # Complaint registration form
│   ├── view_complaints.py        # View + search + filter
│   ├── update_complaint.py       # Status update page
│   ├── delete_complaint.py       # Safe delete with confirmation
│   ├── complaint_map.py          # Folium interactive map
│   ├── ml_prediction.py          # ML training + prediction
│   └── reports_export.py         # CSV export page
│
├── ml/
│   ├── train_model.py            # Standalone training script
│   └── predict.py                # Prediction utility
│
├── utils/
│   ├── db.py                     # Database CRUD operations
│   ├── data_loader.py            # CSV + dataset loaders
│   ├── charts.py                 # All Plotly chart functions
│   ├── map_utils.py              # Folium map builder
│   └── helpers.py                # Shared helper functions
│
├── requirements.txt
└── README.md
```

---

## 🚀 Installation & Setup

### 1. Clone / Download

```bash
cd citizen-complaint-system
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

The app will open at **http://localhost:8501** in your browser.

> **Note:** The SQLite database is auto-created and seeded from the CSV files on first run. No manual DB setup required.

---

## 🤖 ML Workflow

1. Navigate to **🤖 ML Prediction** in the sidebar
2. Choose an algorithm: Random Forest, Logistic Regression, or Naive Bayes
3. Click **Train Model**
4. View accuracy, classification report, and confusion matrix
5. Switch to **Predict Priority** tab
6. Enter category, area, and description → get predicted priority + confidence scores

### How it works

```
Input: category + area + description
       ↓
Text concatenation + lowercase
       ↓
TF-IDF Vectorisation (max 500 features, 1–2 n-grams)
       ↓
Model Training (80/20 stratified split)
       ↓
Output: High / Medium / Low + probability scores
       ↓
Saved: models/priority_model.pkl + models/vectorizer.pkl
```

---

## 🗺️ Map Guide

- 🔴 **Red markers** = High priority complaints
- 🟠 **Orange markers** = Medium priority complaints
- 🟢 **Green markers** = Low priority complaints
- 🔵 **Zone circles** = AQI context from DRISHTI sensor data

Click any marker to see: Complaint ID, Category, Status, Area, Description.

---

## 🌍 DRISHTI Dataset

The raw dataset (`data/raw/`) contains real-world environmental readings for **10 Delhi zones**:

| Zone | Area |
|---|---|
| 1 | North Delhi |
| 2 | South Delhi |
| 3 | East Delhi |
| 4 | West Delhi |
| 5 | Central Delhi |
| 6 | Dwarka |
| 7 | Rohini |
| 8 | Noida Border |
| 9 | Gurugram Border |
| 10 | New Delhi |

**Columns per dataset:**

- `aqi_data.csv`: zone_id, datetime, pm25, pm10, no2, co, aqi_value, aqi_category
- `traffic_data.csv`: zone_id, datetime, congestion_level, vehicle_count, avg_speed_kmh, road_type
- `weather_data.csv`: zone_id, datetime, temperature, humidity, wind_speed, rainfall, visibility

---

## 📸 Dashboard Screenshots

> *(Add screenshots here after running the app)*

---

## 🔮 Future Improvements

- [ ] Real-time complaint notifications via email/SMS
- [ ] Citizen login + role-based access (Admin vs Citizen)
- [ ] Time-series forecasting for complaint volume prediction
- [ ] NLP-based sentiment analysis on complaint descriptions
- [ ] Integration with live municipal APIs
- [ ] Mobile-responsive PWA using Streamlit + custom components
- [ ] Advanced AQI forecasting using LSTM/Prophet
- [ ] Auto-assignment of complaints to city department teams
- [ ] Complaint escalation rules based on SLA breach

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

*Built with ❤️ using Python, Streamlit, and the DRISHTI Delhi environmental dataset.*
