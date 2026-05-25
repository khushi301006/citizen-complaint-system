"""
ml/predict.py
Prediction utility — loads saved model + vectorizer and predicts priority.
"""

import os
import joblib
import pandas as pd

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "priority_model.pkl")
VEC_PATH   = os.path.join(BASE_DIR, "models", "vectorizer.pkl")
META_PATH  = os.path.join(BASE_DIR, "models", "model_meta.pkl")


def _load_artifacts():
    """Load and return (model, vectorizer, meta). Raises if not found."""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "Model not found. Train it first via the ML Prediction page or:\n"
            "  python ml/train_model.py"
        )
    model      = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VEC_PATH)
    meta       = joblib.load(META_PATH) if os.path.exists(META_PATH) else {}
    return model, vectorizer, meta


def predict_priority(category: str, area: str, description: str) -> dict:
    """
    Predict the priority of a complaint.

    Returns
    -------
    dict with keys: priority (str), probabilities (dict[str, float]), model_name (str)
    """
    model, vectorizer, meta = _load_artifacts()

    text = f"{category} {area} {description}".lower().strip()
    X    = vectorizer.transform([text])

    predicted = model.predict(X)[0]

    # Probabilities (not available for all models)
    probs = {}
    try:
        prob_arr = model.predict_proba(X)[0]
        probs    = dict(zip(model.classes_, [round(float(p), 4) for p in prob_arr]))
    except AttributeError:
        probs = {predicted: 1.0}

    return {
        "priority":      predicted,
        "probabilities": probs,
        "model_name":    meta.get("model_name", "Unknown"),
        "accuracy":      meta.get("accuracy", None),
    }


def model_is_trained() -> bool:
    """Return True if a trained model exists on disk."""
    return os.path.exists(MODEL_PATH) and os.path.exists(VEC_PATH)


def get_model_meta() -> dict:
    """Return metadata about the last trained model."""
    if os.path.exists(META_PATH):
        return joblib.load(META_PATH)
    return {}
