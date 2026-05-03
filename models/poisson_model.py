from __future__ import annotations

import math

import pandas as pd


def poisson_probability(lam: float, goals: int) -> float:
    return math.exp(-lam) * lam**goals / math.factorial(goals)


def score_matrix(team_xg: float, opponent_xg: float, max_goals: int = 6) -> pd.DataFrame:
    rows = []
    for a in range(max_goals + 1):
        for b in range(max_goals + 1):
            rows.append({"team_goals": a, "opponent_goals": b, "probability": poisson_probability(team_xg, a) * poisson_probability(opponent_xg, b)})
    return pd.DataFrame(rows)


def predict_poisson(team: str, opponent: str, features: pd.DataFrame) -> dict:
    left = features.loc[features["team"].eq(team)].iloc[0]
    right = features.loc[features["team"].eq(opponent)].iloc[0]
    team_xg = max(0.25, left["xg_per_90"] * 0.62 + right["xga_per_90"] * 0.38)
    opponent_xg = max(0.25, right["xg_per_90"] * 0.62 + left["xga_per_90"] * 0.38)
    matrix = score_matrix(team_xg, opponent_xg)
    team_win = matrix.loc[matrix["team_goals"] > matrix["opponent_goals"], "probability"].sum()
    draw = matrix.loc[matrix["team_goals"] == matrix["opponent_goals"], "probability"].sum()
    opponent_win = matrix.loc[matrix["team_goals"] < matrix["opponent_goals"], "probability"].sum()
    best = matrix.sort_values("probability", ascending=False).iloc[0]
    return {
        "team_win": team_win,
        "draw": draw,
        "opponent_win": opponent_win,
        "expected_goals_team": team_xg,
        "expected_goals_opponent": opponent_xg,
        "scoreline": f"{int(best['team_goals'])}-{int(best['opponent_goals'])}",
        "matrix": matrix,
        "method": "Poisson xG",
    }
