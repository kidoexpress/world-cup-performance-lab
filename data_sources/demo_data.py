from __future__ import annotations

import pandas as pd

from src.data_prep import load_player_form, load_team_matches, load_team_profiles


def get_team_fixtures(team_id: str, season: int) -> pd.DataFrame:
    matches = load_team_matches()
    return matches.loc[matches["team"].eq(team_id) | matches["opponent"].eq(team_id)].copy()


def get_team_stats(team_id: str, competition_id: str | int, season: int) -> dict:
    profiles = load_team_profiles()
    row = profiles.loc[profiles["team"].eq(team_id)]
    return {} if row.empty else row.iloc[0].to_dict()


def get_player_stats(team_id: str, season: int) -> pd.DataFrame:
    players = load_player_form()
    return players.loc[players["team"].eq(team_id)].copy()


def get_market_values(team_id: str) -> pd.DataFrame:
    players = get_player_stats(team_id, 2026)
    return players[["player", "team", "club", "market_value_m_eur"]].copy()


def get_world_cup_matches(year: int) -> pd.DataFrame:
    return load_team_matches().copy()


def get_recent_form(team_id: str, n_matches: int = 10) -> pd.DataFrame:
    return get_team_fixtures(team_id, 2026).tail(n_matches)


def get_injuries(team_id: str) -> pd.DataFrame:
    players = get_player_stats(team_id, 2026)
    return players.loc[players["status"].ne("Fit"), ["player", "status", "status_detail"]].copy()


def get_lineups(match_id: str) -> pd.DataFrame:
    return pd.DataFrame(columns=["match_id", "team", "player", "position"])


def get_xg_data(team_id: str, season: int) -> pd.DataFrame:
    fixtures = get_team_fixtures(team_id, season)
    cols = ["team", "opponent", "date", "xg", "opponent_xg"]
    return fixtures[cols].copy() if not fixtures.empty else pd.DataFrame(columns=cols)
