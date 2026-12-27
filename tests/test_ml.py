"""Tests for the synthetic dataset and reproducible ML pipeline."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ml.prepare_dataset import build_dataset
from ml.train_model import make_pipeline


def test_dataset_is_balanced_and_group_split_isolated():
    data = build_dataset()
    assert len(data) == 240
    assert data["category"].nunique() == 4
    assert not data["text"].duplicated().any()
    splits = {name: set(data.loc[data.split == name, "group_id"]) for name in ("train", "validation", "test")}
    assert not (splits["train"] & splits["validation"])
    assert not (splits["train"] & splits["test"])
    assert not (splits["validation"] & splits["test"])
    for split_name in ("train", "validation", "test"):
        counts = data[data.split == split_name].groupby("category").size()
        assert counts.nunique() == 1


def test_pipeline_predicts_known_issue_category():
    data = build_dataset()
    train = data[data.split == "train"]
    pipeline = make_pipeline(1.0)
    pipeline.fit(train.text, train.category)
    predictions = pipeline.predict([
        "The database connection times out while saving a record",
        "The CSS layout makes the form button overlap the title field",
    ])
    assert predictions[0] == "Database"
    assert predictions[1] == "User Interface"
