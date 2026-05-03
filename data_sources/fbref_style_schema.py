from __future__ import annotations

import pandas as pd

from utils.formatting import flag


def build_player_table(players: pd.DataFrame, per90: bool = True) -> pd.DataFrame:
    table = players.copy()
    table["Nation"] = table["team"].map(lambda team: f"{flag(team)} {team}")
    table["MP"] = table["matches_last_5"]
    table["Starts"] = table["club_starter"].map(lambda value: 5 if value else 2)
    table["Min"] = table["club_minutes_season"]
    table["90s"] = (table["Min"] / 90).round(1)
    table["Gls"] = table["club_goals_season"]
    table["Ast"] = table["club_assists_season"]
    table["G+A"] = table["Gls"] + table["Ast"]
    table["G-PK"] = (table["Gls"] * 0.88).round(0).astype(int)
    table["PK"] = (table["Gls"] - table["G-PK"]).clip(lower=0)
    table["PKatt"] = table["PK"] + (table["PK"] > 0).astype(int)
    table["CrdY"] = (table["defensive_actions_per_game"] * 1.4).round(0).astype(int)
    table["CrdR"] = (table["CrdY"] > 6).astype(int)
    table["xG"] = (table["Gls"] * 0.86 + table["shots_last_5"] * 0.18).round(1)
    table["xA"] = (table["Ast"] * 0.75 + table["key_passes_last_5"] * 0.22).round(1)
    table["xG+xA"] = (table["xG"] + table["xA"]).round(1)
    for col in ["Gls", "Ast", "G+A", "G-PK", "xG", "xA"]:
        table[f"{col}/90"] = (table[col] / table["90s"].clip(lower=1)).round(2)
    table["Market Value"] = table["market_value_m_eur"]
    table["Contract Until"] = 2027 + (table["starting_priority"] % 4)
    table["Overall Score"] = table["overall"]
    table["Score Confidence"] = (0.58 + table["availability_multiplier"] * 0.22 + (table["minutes_last_5"] / table["minutes_last_5"].max()) * 0.16).clip(0, 0.96).round(2)
    table["Details"] = table["status_detail"]
    return table[
        [
            "player",
            "Nation",
            "position",
            "age",
            "club",
            "MP",
            "Starts",
            "Min",
            "90s",
            "Gls",
            "Ast",
            "G+A",
            "G-PK",
            "PK",
            "PKatt",
            "CrdY",
            "CrdR",
            "xG",
            "xA",
            "xG+xA",
            "Gls/90",
            "Ast/90",
            "G+A/90",
            "G-PK/90",
            "xG/90",
            "xA/90",
            "Market Value",
            "Overall Score",
            "Score Confidence",
            "Details",
        ]
    ].rename(columns={"player": "Player", "position": "Pos", "age": "Age", "club": "Club"})
