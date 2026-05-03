from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data_prep import load_team_matches


FEATURES = [
    "team",
    "opponent",
    "neutral_site",
    "fifa_rank",
    "opponent_rank",
    "rank_gap",
    "goals_for",
    "goals_against",
    "shots_on_target",
    "possession_pct",
    "passes_completed_pct",
    "xg",
    "opponent_xg",
    "goal_diff",
    "xg_diff",
    "shot_efficiency",
]


def build_pipeline() -> Pipeline:
    categorical = ["team", "opponent"]
    numeric = [col for col in FEATURES if col not in categorical]
    preprocessor = ColumnTransformer(
        transformers=[
            ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical),
            ("numeric", StandardScaler(), numeric),
        ]
    )
    model = RandomForestClassifier(
        n_estimators=350,
        max_depth=5,
        min_samples_leaf=2,
        random_state=42,
        class_weight="balanced",
    )
    return Pipeline([("preprocessor", preprocessor), ("model", model)])


def train_model(data_path: str = "data/team_matches.csv", model_path: str = "models/result_model.joblib") -> dict:
    df = load_team_matches(data_path)
    x = df[FEATURES]
    y = df["result"]

    stratify = y if y.value_counts().min() >= 2 else None
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.25, random_state=42, stratify=stratify
    )

    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)
    preds = pipeline.predict(x_test)

    Path(model_path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, model_path)

    return {
        "accuracy": accuracy_score(y_test, preds),
        "report": classification_report(y_test, preds, zero_division=0),
        "model_path": model_path,
        "rows": len(df),
    }


def load_or_train(model_path: str = "models/result_model.joblib") -> Pipeline:
    path = Path(model_path)
    if not path.exists():
        train_model(model_path=model_path)
    return joblib.load(path)


def predict_match(pipeline: Pipeline, features: pd.DataFrame) -> pd.DataFrame:
    probabilities = pipeline.predict_proba(features[FEATURES])
    classes = pipeline.classes_
    output = pd.DataFrame(probabilities, columns=[f"prob_{klass}" for klass in classes])
    output["prediction"] = pipeline.predict(features[FEATURES])
    return output
