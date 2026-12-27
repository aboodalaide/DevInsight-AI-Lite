"""Predict an issue category using the locally trained pipeline."""
import argparse
from pathlib import Path

import joblib

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "issue_category_pipeline.joblib"


def predict_category(text: str) -> str:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Trained model not found. Run: python -m ml.prepare_dataset && python -m ml.train_model"
        )
    model = joblib.load(MODEL_PATH)
    return str(model.predict([text])[0])


def main() -> None:
    parser = argparse.ArgumentParser(description="Predict a category for a software issue.")
    parser.add_argument("text", nargs="+", help="Issue title or description.")
    args = parser.parse_args()
    text = " ".join(args.text).strip()
    if not text:
        parser.error("Issue text must not be empty.")
    print(predict_category(text))


if __name__ == "__main__":
    main()
