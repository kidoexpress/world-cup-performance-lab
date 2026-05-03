from __future__ import annotations

import pandas as pd


def rank_teams(features: pd.DataFrame) -> pd.DataFrame:
    ranked = features.copy()
    ranked["model_rating"] = (
        ranked["elo_rating"] * 0.36
        + ranked["strength_index"] * 4.1
        + ranked["avg_overall"].fillna(74) * 2.3
        + ranked["squad_market_value"].fillna(0) * 0.035
        - ranked["likely_starter_injuries"].fillna(0) * 3.2
    ).round(1)
    return ranked.sort_values("model_rating", ascending=False)
