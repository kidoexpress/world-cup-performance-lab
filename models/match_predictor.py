from __future__ import annotations

import math

import pandas as pd

from models.feature_engineering import matchup_features


def _sigmoid(value: float) -> float:
    return 1 / (1 + math.exp(-value))


def predict_match(team: str, opponent: str, features: pd.DataFrame, neutral: bool = True, weights: dict | None = None) -> dict:
    weights = weights or {
        "elo": 1.0,
        "form": 1.0,
        "xg": 1.0,
        "market": 0.65,
        "injuries": 0.8,
    }
    f = matchup_features(team, opponent, features, neutral)
    score = (
        f["elo_diff"] / 170 * weights["elo"]
        + f["form_diff"] * 1.5 * weights["form"]
        + (f["xg_diff"] + f["xga_diff"]) * 0.55 * weights["xg"]
        + f["market_diff"] / 900 * weights["market"]
        + f["injury_diff"] * 0.13 * weights["injuries"]
        + f["projected_minutes_diff"] / 120
    )
    raw = _sigmoid(score)
    draw = max(0.12, min(0.29, 0.25 - abs(raw - 0.5) * 0.22))
    team_win = raw * (1 - draw)
    opp_win = (1 - raw) * (1 - draw)
    left = features.loc[features["team"] == team].iloc[0]
    right = features.loc[features["team"] == opponent].iloc[0]
    team_xg = max(0.2, (left["xg_per_90"] * 0.62 + right["xga_per_90"] * 0.38) + score * 0.18)
    opp_xg = max(0.2, (right["xg_per_90"] * 0.62 + left["xga_per_90"] * 0.38) - score * 0.18)
    return {
        "team_win": team_win,
        "draw": draw,
        "opponent_win": opp_win,
        "expected_goals_team": team_xg,
        "expected_goals_opponent": opp_xg,
        "scoreline": f"{round(team_xg)}-{round(opp_xg)}",
        "winner": team if team_win >= opp_win else opponent,
        "features": f,
    }
