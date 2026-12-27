"""Load the saved Week 05 pipeline for lightweight category inference."""
from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "issue_category_pipeline.joblib"


def predict_issue_category(text: str) -> dict:
    if not text or not text.strip():
        raise ValueError("Issue text cannot be empty.")
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "The trained model is not installed. Run 'python -m ml.train_model' first."
        )
    model = joblib.load(MODEL_PATH)
    probabilities = model.predict_proba([text])[0]
    best_index = int(probabilities.argmax())
    return {
        "category": str(model.classes_[best_index]),
        "confidence": float(probabilities[best_index]),
    }
