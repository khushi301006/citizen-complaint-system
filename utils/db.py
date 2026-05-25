"""
utils/db.py
Database utility module — handles SQLite connection, table creation,
and all CRUD operations using SQLAlchemy + raw sqlite3 for flexibility.
"""

import sqlite3
import os
import pandas as pd
from sqlalchemy import create_engine, text
import warnings
warnings.filterwarnings("ignore")

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH   = os.path.join(BASE_DIR, "database", "complaints.db")
DB_URL    = f"sqlite:///{DB_PATH}"

# ── Engine (SQLAlchemy) ────────────────────────────────────────────────────────
def get_engine():
    """Return a SQLAlchemy engine for the SQLite database."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return create_engine(DB_URL, connect_args={"check_same_thread": False})


# ── Raw connection (sqlite3) ───────────────────────────────────────────────────
def get_connection():
    """Return a raw sqlite3 connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH, check_same_thread=False)


# ── Table Initialisation ───────────────────────────────────────────────────────
def initialize_database():
    """
    Create the complaints and users tables if they don't already exist,
    then seed them from the CSV files in data/raw/.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # complaints table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            complaint_id   TEXT PRIMARY KEY,
            citizen_name   TEXT NOT NULL,
            category       TEXT NOT NULL,
            description    TEXT,
            area           TEXT NOT NULL,
            latitude       REAL,
            longitude      REAL,
            priority       TEXT NOT NULL,
            status         TEXT NOT NULL DEFAULT 'Pending',
            date_reported  TEXT NOT NULL
        )
    """)

    # users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id      TEXT PRIMARY KEY,
            name         TEXT NOT NULL,
            area         TEXT NOT NULL,
            phone_number TEXT
        )
    """)

    conn.commit()

    # Seed from CSV if tables are empty
    _seed_from_csv(conn)

    conn.close()


def _seed_from_csv(conn):
    """Seed database tables from CSV files (only if tables are empty)."""
    raw_dir = os.path.join(BASE_DIR, "data", "raw")

    # Seed complaints
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM complaints")
    if cursor.fetchone()[0] == 0:
        complaints_csv = os.path.join(raw_dir, "complaints.csv")
        if os.path.exists(complaints_csv):
            df = pd.read_csv(complaints_csv)
            df.to_sql("complaints", conn, if_exists="append", index=False)
            print(f"[DB] Seeded {len(df)} complaints from CSV.")

    # Seed users
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        users_csv = os.path.join(raw_dir, "users.csv")
        if os.path.exists(users_csv):
            df = pd.read_csv(users_csv)
            df.to_sql("users", conn, if_exists="append", index=False)
            print(f"[DB] Seeded {len(df)} users from CSV.")

    conn.commit()


# ── CRUD Operations ────────────────────────────────────────────────────────────

def fetch_all_complaints() -> pd.DataFrame:
    """Return all complaints as a DataFrame."""
    try:
        engine = get_engine()
        with engine.connect() as conn:
            return pd.read_sql("SELECT * FROM complaints ORDER BY date_reported DESC", conn)
    except Exception as e:
        print(f"[DB ERROR] fetch_all_complaints: {e}")
        return pd.DataFrame()


def fetch_complaints_filtered(area=None, category=None, status=None,
                               priority=None, date_from=None, date_to=None) -> pd.DataFrame:
    """Return filtered complaints based on optional criteria."""
    query = "SELECT * FROM complaints WHERE 1=1"
    params = {}
    if area:
        query += " AND area = :area"
        params["area"] = area
    if category:
        query += " AND category = :category"
        params["category"] = category
    if status:
        query += " AND status = :status"
        params["status"] = status
    if priority:
        query += " AND priority = :priority"
        params["priority"] = priority
    if date_from:
        query += " AND date_reported >= :date_from"
        params["date_from"] = str(date_from)
    if date_to:
        query += " AND date_reported <= :date_to"
        params["date_to"] = str(date_to)
    query += " ORDER BY date_reported DESC"

    try:
        engine = get_engine()
        with engine.connect() as conn:
            return pd.read_sql(text(query), conn, params=params)
    except Exception as e:
        print(f"[DB ERROR] fetch_complaints_filtered: {e}")
        return pd.DataFrame()


def insert_complaint(complaint: dict) -> bool:
    """Insert a new complaint row. Returns True on success."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO complaints
            (complaint_id, citizen_name, category, description, area,
             latitude, longitude, priority, status, date_reported)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            complaint["complaint_id"],
            complaint["citizen_name"],
            complaint["category"],
            complaint["description"],
            complaint["area"],
            complaint["latitude"],
            complaint["longitude"],
            complaint["priority"],
            complaint["status"],
            complaint["date_reported"],
        ))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB ERROR] insert_complaint: {e}")
        return False


def update_complaint_status(complaint_id: str, new_status: str) -> bool:
    """Update the status of a complaint by its ID."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE complaints SET status = ? WHERE complaint_id = ?",
            (new_status, complaint_id)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB ERROR] update_complaint_status: {e}")
        return False


def delete_complaint(complaint_id: str) -> bool:
    """Delete a complaint by its ID."""
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM complaints WHERE complaint_id = ?",
            (complaint_id,)
        )

        conn.commit()
        return True

    except Exception as e:
        print(f"[DB ERROR] delete_complaint: {e}")
        return False

    finally:
        if conn:
            conn.close()


def fetch_complaint_by_id(complaint_id: str) -> dict:
    """Return a single complaint as a dict, or empty dict if not found."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM complaints WHERE complaint_id = ?", (complaint_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            cols = ["complaint_id","citizen_name","category","description",
                    "area","latitude","longitude","priority","status","date_reported"]
            return dict(zip(cols, row))
        return {}
    except Exception as e:
        print(f"[DB ERROR] fetch_complaint_by_id: {e}")
        return {}


def fetch_all_users() -> pd.DataFrame:
    """Return all users as a DataFrame."""
    try:
        engine = get_engine()
        with engine.connect() as conn:
            return pd.read_sql("SELECT * FROM users", conn)
    except Exception as e:
        print(f"[DB ERROR] fetch_all_users: {e}")
        return pd.DataFrame()


def get_next_complaint_id() -> str:
    """Generate next complaint ID safely."""

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT complaint_id
            FROM complaints
        """)

        rows = cursor.fetchall()

        conn.close()

        if not rows:
            return "CMP001"

        nums = []

        for row in rows:
            try:
                nums.append(int(row[0].replace("CMP", "")))
            except:
                pass

        next_num = max(nums) + 1 if nums else 1

        return f"CMP{str(next_num).zfill(3)}"

    except Exception as e:
        print(f"[DB ERROR] get_next_complaint_id: {e}")
        return "CMP001"
