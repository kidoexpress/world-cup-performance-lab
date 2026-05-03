from __future__ import annotations

import numpy as np
import pandas as pd

from models.elo_model import predict_elo
from models.feature_model import predict_feature_model
from models.poisson_model import predict_poisson


def predict_ensemble(team: str, opponent: str, features: pd.DataFrame, neutral: bool = True, weights: dict | None = None) -> dict:
    models = [predict_elo(team, opponent, features, neutral), predict_poisson(team, opponent, features), predict_feature_model(team, opponent, features, neutral, weights)]
    keys = ["team_win", "draw", "opponent_win", "expected_goals_team", "expected_goals_opponent"]
    out = {key: float(np.mean([model[key] for model in models])) for key in keys}
    out["scoreline"] = f"{round(out['expected_goals_team'])}-{round(out['expected_goals_opponent'])}"
    out["method"] = "Ensemble"
    out["model_disagreement"] = float(np.std([model["team_win"] for model in models]))
    out["models"] = models
    return out
