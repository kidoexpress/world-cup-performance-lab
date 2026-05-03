from __future__ import annotations

import math
from dataclasses import dataclass

import pandas as pd

from data_sources import api_football, sportmonks, sportradar
from src.data_prep import load_team_matches
from utils.caching import load_timestamp


@dataclass(frozen=True)
class HistoricalResult:
    data: pd.DataFrame
    mode: str
    sources: list[str]
    timestamp: str
    warnings: list[str]


STYLE_FORMATION_MAP = {
    "high_press": ["4-3-3", "4-2-3-1"],
    "low_block": ["3-5-2", "4-4-2"],
    "possession": ["4-1-4-1", "4-3-3"],
    "transition": ["4-2-3-1", "3-4-3"],
}


def _demo_history() -> pd.DataFrame:
    matches = load_team_matches().copy()
    matches["source"] = "demo historical cache"
    matches["formation"] = matches["team"].map(_default_formation)
    matches["opponent_formation"] = matches["opponent"].map(_default_formation)
    return matches


def _default_formation(team: str) -> str:
    mapping = {
        "Argentina": "4-3-3",
        "Brazil": "4-3-3",
        "France": "4-2-3-1",
        "Spain": "4-3-3",
        "England": "4-2-3-1",
        "Portugal": "4-3-3",
        "Germany": "4-2-3-1",
        "Netherlands": "3-4-3",
        "USA": "4-3-3",
    }
    return mapping.get(team, "4-2-3-1")


def get_head_to_head_matches(team_a_id: str, team_b_id: str, limit: int = 20) -> HistoricalResult:
    # Live path is prepared through API adapters; demo fallback is used when keys/cache are absent.
    api_football.load("fixtures", team_a_id)
    sportmonks.load("fixtures", team_a_id)
    sportradar.load("fixtures", team_a_id)
    data = _demo_history()
    h2h = data.loc[
        ((data["team"].eq(team_a_id)) & (data["opponent"].eq(team_b_id)))
        | ((data["team"].eq(team_b_id)) & (data["opponent"].eq(team_a_id)))
    ].sort_values("date", ascending=False).head(limit)
    return HistoricalResult(h2h, "demo/cached", ["API-Football", "Sportmonks", "Sportradar"], load_timestamp(), ["Using local historical fallback where API/cache is missing."])


def get_team_recent_matches(team_id: str, limit: int = 20) -> HistoricalResult:
    data = _demo_history()
    recent = data.loc[data["team"].eq(team_id)].sort_values("date", ascending=False).head(limit)
    return HistoricalResult(recent, "demo/cached", ["API-Football", "Sportmonks"], load_timestamp(), ["Recent form from local normalized match table."])


def get_team_form_against_style(team_id: str, opponent_style: str) -> dict:
    formations = STYLE_FORMATION_MAP.get(opponent_style, ["4-3-3"])
    recent = get_team_recent_matches(team_id, 20).data
    subset = recent.loc[recent["opponent_formation"].isin(formations)]
    if subset.empty:
        subset = recent
    return _rate_summary(subset, team_id)


def get_common_formations_from_matches(team_id: str, limit: int = 15) -> pd.DataFrame:
    recent = get_team_recent_matches(team_id, limit).data
    if recent.empty:
        return pd.DataFrame([{"formation": _default_formation(team_id), "matches": 0, "share": 1.0}])
    out = recent["formation"].value_counts().rename_axis("formation").reset_index(name="matches")
    out["share"] = out["matches"] / out["matches"].sum()
    return out


def get_lineups_from_past_matches(team_id: str, opponent_id: str | None = None) -> pd.DataFrame:
    recent = get_team_recent_matches(team_id, 15).data
    if opponent_id:
        recent = recent.loc[recent["opponent"].eq(opponent_id)]
    return recent[["team", "opponent", "date", "formation", "opponent_formation", "source"]].copy()


def get_coach_tactical_patterns(team_id: str, coach_id: str | None = None) -> dict:
    common = get_common_formations_from_matches(team_id, 15)
    top = common.iloc[0]
    return {
        "preferred_formation": top["formation"],
        "formation_share": float(top["share"]),
        "pressing_pattern": "estimated high" if top["formation"] in ["4-3-3", "4-2-3-1"] else "estimated medium",
        "coach_pattern_source": "Sportmonks coach metadata/API-Football lineups when connected; demo cache now",
    }


def calculate_matchup_history(team_a: str, team_b: str) -> dict:
    h2h = get_head_to_head_matches(team_a, team_b).data
    recent_a = get_team_recent_matches(team_a, 10).data
    recent_b = get_team_recent_matches(team_b, 10).data
    h2h_summary_a = _rate_summary(h2h, team_a)
    h2h_summary_b = _rate_summary(h2h, team_b)
    recent_summary_a = _rate_summary(recent_a, team_a)
    recent_summary_b = _rate_summary(recent_b, team_b)
    weighted_a = recent_summary_a["win_rate"] * 0.42 + _rate_summary(get_team_recent_matches(team_a, 5).data, team_a)["win_rate"] * 0.28 + h2h_summary_a["win_rate"] * 0.30
    weighted_b = recent_summary_b["win_rate"] * 0.42 + _rate_summary(get_team_recent_matches(team_b, 5).data, team_b)["win_rate"] * 0.28 + h2h_summary_b["win_rate"] * 0.30
    draw_rate = h2h_summary_a["draw_rate"] if not h2h.empty else (recent_summary_a["draw_rate"] + recent_summary_b["draw_rate"]) / 2
    return {
        "team_a_recent_win_rate": recent_summary_a["win_rate"],
        "team_b_recent_win_rate": recent_summary_b["win_rate"],
        "team_a_h2h_win_rate": h2h_summary_a["win_rate"],
        "team_b_h2h_win_rate": h2h_summary_b["win_rate"],
        "draw_rate": draw_rate,
        "neutral_adjusted_a": max(0, min(1, weighted_a * 0.96 + 0.02)),
        "neutral_adjusted_b": max(0, min(1, weighted_b * 0.96 + 0.02)),
        "weighted_win_rate_a": weighted_a,
        "weighted_win_rate_b": weighted_b,
        "avg_h2h_goals_a": h2h_summary_a["goals_for"],
        "avg_h2h_goals_b": h2h_summary_b["goals_for"],
        "clean_sheet_rate_a": recent_summary_a["clean_sheet_rate"],
        "clean_sheet_rate_b": recent_summary_b["clean_sheet_rate"],
        "source_mode": "demo/cached",
    }


def _rate_summary(matches: pd.DataFrame, team: str) -> dict:
    if matches.empty:
        return {"win_rate": 0.33, "draw_rate": 0.27, "goals_for": 1.2, "goals_against": 1.1, "clean_sheet_rate": 0.25}
    team_rows = matches.loc[matches["team"].eq(team)].copy()
    if team_rows.empty:
        flipped = matches.loc[matches["opponent"].eq(team)].copy()
        team_rows = pd.DataFrame(
            {
                "goals_for": flipped["goals_against"],
                "goals_against": flipped["goals_for"],
                "result": flipped["result"].map({"win": "loss", "loss": "win", "draw": "draw"}),
            }
        )
    total = max(len(team_rows), 1)
    return {
        "win_rate": float(team_rows["result"].eq("win").sum() / total),
        "draw_rate": float(team_rows["result"].eq("draw").sum() / total),
        "goals_for": float(team_rows["goals_for"].mean()),
        "goals_against": float(team_rows["goals_against"].mean()),
        "clean_sheet_rate": float(team_rows["goals_against"].eq(0).sum() / total),
    }
