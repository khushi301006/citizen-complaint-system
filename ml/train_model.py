"""
ml/train_model.py
ML training pipeline — trains a complaint priority classifier.

Features used:
  - category (complaint type)
  - area (Delhi zone)
  - description (text, TF-IDF vectorized)

Target: priority (High / Medium / Low)

Run standalone:
    python ml/train_model.py
"""

import os
import sys
import joblib
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report, accuracy_score, confusion_matrix
)
from sklearn.preprocessing import LabelEncoder
from scipy.sparse import hstack

# Paths
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH  = os.path.join(BASE_DIR, "data", "raw", "complaints.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "priority_model.pkl")
VEC_PATH   = os.path.join(BASE_DIR, "models", "vectorizer.pkl")
META_PATH  = os.path.join(BASE_DIR, "models", "model_meta.pkl")

os.makedirs(os.path.join(BASE_DIR, "models"), exist_ok=True)


# ── Text preprocessing ─────────────────────────────────────────────────────────
def preprocess_text(row: pd.Series) -> str:
    """
    Combine category + area + description into a single text feature.
    Lowercase and clean the result.
    """
    parts = [
        str(row.get("category", "")),
        str(row.get("area", "")),
        str(row.get("description", "")),
    ]
    return " ".join(parts).lower().strip()


# ── Training ───────────────────────────────────────────────────────────────────
def train(model_name: str = "Random Forest") -> dict:
    """
    Train the selected model and save artifacts to models/.

    Parameters
    ----------
    model_name : str
        One of 'Logistic Regression', 'Random Forest', 'Naive Bayes'.

    Returns
    -------
    dict with keys: accuracy, report, cm, model_name, classes
    """
    # Load data
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    df.dropna(subset=["category", "area", "description", "priority"], inplace=True)

    # Combine text features
    df["text_features"] = df.apply(preprocess_text, axis=1)

    X_text = df["text_features"]
    y      = df["priority"]

    classes = sorted(y.unique().tolist())
    print(f"[ML] Classes: {classes}")
    print(f"[ML] Dataset size: {len(df)} samples")
    print(f"[ML] Class distribution:\n{y.value_counts()}")

    # TF-IDF vectorisation
    vectorizer = TfidfVectorizer(
        max_features=500,
        ngram_range=(1, 2),
        stop_words="english",
        min_df=1,
    )
    X = vectorizer.fit_transform(X_text)

    # Train / test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Model selection
    model_map = {
        "Logistic Regression": LogisticRegression(max_iter=500, random_state=42),
        "Random Forest":       RandomForestClassifier(n_estimators=100, random_state=42),
        "Naive Bayes":         MultinomialNB(alpha=1.0),
    }

    if model_name not in model_map:
        raise ValueError(f"Unknown model: {model_name}. Choose from {list(model_map.keys())}")

    model = model_map[model_name]
    print(f"\n[ML] Training: {model_name}…")
    model.fit(X_train, y_train)

    # Evaluation
    y_pred = model.predict(X_test)
    acc    = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)
    cm     = confusion_matrix(y_test, y_pred, labels=classes)

    print(f"[ML] Accuracy: {acc:.4f}")
    print(classification_report(y_test, y_pred))

    # Save artifacts
    joblib.dump(model,      MODEL_PATH)
    joblib.dump(vectorizer, VEC_PATH)
    joblib.dump({
        "model_name": model_name,
        "accuracy":   acc,
        "classes":    classes,
        "report":     report,
    }, META_PATH)

    print(f"[ML] Model saved → {MODEL_PATH}")
    print(f"[ML] Vectorizer saved → {VEC_PATH}")

    return {
        "accuracy":   acc,
        "report":     report,
        "cm":         cm,
        "model_name": model_name,
        "classes":    classes,
    }


if __name__ == "__main__":
    model_choice = sys.argv[1] if len(sys.argv) > 1 else "Random Forest"
    results = train(model_choice)
    print(f"\n✅ Training complete — accuracy: {results['accuracy']:.4f}")
