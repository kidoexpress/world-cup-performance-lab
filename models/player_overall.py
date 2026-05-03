from __future__ import annotations

import pandas as pd


POSITION_WEIGHTS = {
    "GK": {"fitness": 0.20, "defensive": 0.35, "passing": 0.16, "form": 0.22, "market": 0.07},
    "DF": {"fitness": 0.16, "defensive": 0.34, "passing": 0.17, "form": 0.20, "market": 0.05, "physical": 0.08},
    "MF": {"fitness": 0.14, "defensive": 0.16, "passing": 0.30, "form": 0.20, "market": 0.06, "progression": 0.14},
    "FW": {"fitness": 0.12, "attacking": 0.34, "passing": 0.12, "form": 0.22, "market": 0.06, "progression": 0.14},
}


def calculate_player_overall(players: pd.DataFrame) -> pd.DataFrame:
    out = players.copy()
    max_market = max(out["market_value_m_eur"].max(), 1)
    scores = []
    role_scores = []
    confidences = []
    for _, row in out.iterrows():
        weights = POSITION_WEIGHTS.get(row["position"], POSITION_WEIGHTS["MF"])
        attacking = min(100, row["goals_last_5"] * 12 + row["assists_last_5"] * 7 + row["shots_last_5"] * 1.6)
        defensive = min(100, (row["tackles_last_5"] + row["interceptions_last_5"]) * 3.1 + row["clean_sheets_est"] * 7)
        passing = min(100, row["key_passes_last_5"] * 3.8 + row["assists_last_5"] * 6 + row["rating_last_5"] * 5.5)
        progression = min(100, row["dri"] * 0.45 + row["pas"] * 0.35 + row["per_90_impact"] * 8)
        form = min(100, row["rating_last_5"] * 10 + row["form_score"] * 0.25)
        market = row["market_value_m_eur"] / max_market * 100
        physical = row["phy"]
        fitness = row["fitness_score"] * row["availability_multiplier"]
        total = (
            weights.get("attacking", 0) * attacking
            + weights.get("defensive", 0) * defensive
            + weights.get("passing", 0) * passing
            + weights.get("progression", 0) * progression
            + weights.get("form", 0) * form
            + weights.get("market", 0) * market
            + weights.get("physical", 0) * physical
            + weights.get("fitness", 0) * fitness
        )
        score = max(48, min(94, 44 + total * 0.52))
        scores.append(round(score))
        role_scores.append(round(total, 1))
        confidences.append(round(min(0.94, 0.48 + row["minutes_last_5"] / 900 * 0.22 + row["availability_multiplier"] * 0.20), 2))
    out["overall"] = scores
    out["role_score"] = role_scores
    out["overall_confidence"] = confidences
    out["position_percentile"] = out.groupby("position")["overall"].rank(pct=True).mul(100).round(1)
    out["team_percentile"] = out.groupby("team")["overall"].rank(pct=True).mul(100).round(1)
    out["pool_percentile"] = out["overall"].rank(pct=True).mul(100).round(1)
    out["overall_sources"] = "API-Football/Sportmonks minutes + Understat/StatsBomb expected metrics proxy + Transfermarkt weak market signal"
    return out
