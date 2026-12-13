import json
from pathlib import Path
import joblib


def load(folder=Path(__file__).resolve().parents[1] / "models"):
    return json.loads((folder / "metrics.json").read_text()), {task: joblib.load(
        folder / (task + ".joblib")) for task in ("price", "churn", "segments")}


def risk(model, row, reference):
    p = model.predict_proba(row)[0, 1]
    changes = {}
    for col, label in [("recency", "days since last order"), ("frequency",
                                                              "order count"), ("tenure", "days since signup")]:
        other = row.copy()
        other[col] = reference[col].median()
        changes[label] = (
            row[col].iloc[0],
            other[col].iloc[0],
            model.predict_proba(other)[
                0,
                1] - p)
    return p, changes
