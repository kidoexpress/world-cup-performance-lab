from __future__ import annotations

import pandas as pd

from models.match_predictor import predict_match


def predict_feature_model(team: str, opponent: str, features: pd.DataFrame, neutral: bool = True, weights: dict | None = None) -> dict:
    out = predict_match(team, opponent, features, neutral=neutral, weights=weights)
    out["method"] = "Feature model"
    return out
