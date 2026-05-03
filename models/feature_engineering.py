from __future__ import annotations

import pandas as pd


def build_team_feature_table(team_table: pd.DataFrame, players: pd.DataFrame) -> pd.DataFrame:
    squad = (
        players.groupby("team")
        .agg(
            squad_market_value=("market_value_m_eur", "sum"),
            avg_overall=("overall", "mean"),
            avg_age=("age", "mean"),
            likely_starter_injuries=("status", lambda s: int((s != "Fit").sum())),
            projected_starter_minutes=("projected_minutes", "mean"),
        )
        .reset_index()
    )
    out = team_table.merge(squad, on="team", how="left")
    out["elo_rating"] = (1850 - out["fifa_rank"] * 7 + out["strength_index"] * 2.3).round(0)
    out["goals_per_90"] = out.get("goals_for", pd.Series([1.25] * len(out))).fillna(1.25)
    out["goals_conceded_per_90"] = out.get("goals_against", pd.Series([1.05] * len(out))).fillna(1.05)
    out["xg_per_90"] = out.get("xg", pd.Series([1.35] * len(out))).fillna(1.35)
    out["xga_per_90"] = out.get("opponent_xg", pd.Series([1.05] * len(out))).fillna(1.05)
    out["recent_form_5"] = out.get("result_points", pd.Series([1.5] * len(out))).fillna(1.5) / 3
    out["recent_form_10"] = (out["recent_form_5"] * 0.82 + out["wc_history_score"] / 100 * 0.18).clip(0, 1)
    return out


def matchup_features(team: str, opponent: str, features: pd.DataFrame, neutral: bool = True) -> dict:
    left = features.loc[features["team"] == team].iloc[0]
    right = features.loc[features["team"] == opponent].iloc[0]
    return {
        "elo_diff": left["elo_rating"] - right["elo_rating"],
        "fifa_rank_diff": right["fifa_rank"] - left["fifa_rank"],
        "form_diff": left["recent_form_5"] - right["recent_form_5"],
        "xg_diff": left["xg_per_90"] - right["xg_per_90"],
        "xga_diff": right["xga_per_90"] - left["xga_per_90"],
        "market_diff": left["squad_market_value"] - right["squad_market_value"],
        "age_diff": left["avg_age"] - right["avg_age"],
        "injury_diff": right["likely_starter_injuries"] - left["likely_starter_injuries"],
        "projected_minutes_diff": left["projected_starter_minutes"] - right["projected_starter_minutes"],
        "neutral_site": int(neutral),
    }
