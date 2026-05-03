from __future__ import annotations

import math

import pandas as pd


def predict_elo(team: str, opponent: str, features: pd.DataFrame, neutral: bool = True) -> dict:
    left = features.loc[features["team"].eq(team)].iloc[0]
    right = features.loc[features["team"].eq(opponent)].iloc[0]
    home_adj = 0 if neutral else 55
    expected = 1 / (1 + 10 ** (-((left["elo_rating"] + home_adj) - right["elo_rating"]) / 400))
    draw = max(0.16, min(0.29, 0.26 - abs(expected - 0.5) * 0.16))
    return {
        "team_win": expected * (1 - draw),
        "draw": draw,
        "opponent_win": (1 - expected) * (1 - draw),
        "expected_goals_team": 1.15 + expected,
        "expected_goals_opponent": 2.15 - (1.15 + expected),
        "scoreline": f"{round(1.15 + expected)}-{round(2.15 - (1.15 + expected))}",
        "method": "Elo",
    }
