from __future__ import annotations

from data_sources import demo_data
from data_sources.base import load_source_table, validate_source_result

SOURCE = "API-Football"
ENV_VAR = "API_FOOTBALL_KEY"


def load(table: str, team_id: str = "", season: int = 2026):
    return load_source_table(SOURCE, ENV_VAR, table, team_id, season)


def normalize(data, table: str = ""):
    return data.copy()


def validate(result, required=None):
    return validate_source_result(result, required or [])


def get_team_fixtures(team_id, season):
    return demo_data.get_team_fixtures(team_id, season)


def get_team_stats(team_id, competition_id, season):
    return demo_data.get_team_stats(team_id, competition_id, season)


def get_player_stats(team_id, season):
    return demo_data.get_player_stats(team_id, season)


def get_market_values(team_id):
    return demo_data.get_market_values(team_id)


def get_world_cup_matches(year):
    return demo_data.get_world_cup_matches(year)


def get_recent_form(team_id, n_matches=10):
    return demo_data.get_recent_form(team_id, n_matches)


def get_injuries(team_id):
    return demo_data.get_injuries(team_id)


def get_lineups(match_id):
    return demo_data.get_lineups(match_id)


def get_xg_data(team_id, season):
    return demo_data.get_xg_data(team_id, season)
