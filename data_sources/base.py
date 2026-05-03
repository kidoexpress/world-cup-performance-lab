from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from data_sources import demo_data
from data_sources.normalizer import normalize_fixture_frame, normalize_player_frame, normalize_xg_frame
from utils.caching import load_timestamp, read_cache, write_cache
from utils.config import get_api_key
from utils.validation import validate_columns


@dataclass(frozen=True)
class SourceLoadResult:
    data: pd.DataFrame
    source: str
    mode: str
    timestamp: str
    confidence: float
    warnings: list[str]


def load_source_table(source: str, env_var: str, table: str, team_id: str = "", season: int = 2026) -> SourceLoadResult:
    key = f"{table}_{team_id}_{season}".strip("_")
    warnings: list[str] = []
    mode = "demo"
    cached = read_cache(source, key)
    if get_api_key(env_var) and cached is not None:
        mode = "cached"
        data = cached
        confidence = 0.72
    else:
        if table == "fixtures":
            data = demo_data.get_team_fixtures(team_id, season)
            data = normalize_fixture_frame(data, source)
        elif table == "players":
            data = demo_data.get_player_stats(team_id, season)
            data = normalize_player_frame(data, source)
        elif table == "xg":
            data = demo_data.get_xg_data(team_id, season)
            data = normalize_xg_frame(data, source)
        elif table == "injuries":
            data = demo_data.get_injuries(team_id)
        elif table == "market":
            data = demo_data.get_market_values(team_id)
        else:
            data = pd.DataFrame()
        confidence = 0.58
        write_cache(source, key, data)
        warnings.append("Demo data active")
    return SourceLoadResult(data=data, source=source, mode=mode, timestamp=load_timestamp(), confidence=confidence, warnings=warnings)


def validate_source_result(result: SourceLoadResult, required: list[str]) -> SourceLoadResult:
    ok, missing = validate_columns(result.data, required)
    warnings = list(result.warnings)
    if not ok:
        warnings.append(f"Missing columns: {', '.join(missing)}")
    return SourceLoadResult(result.data, result.source, result.mode, result.timestamp, result.confidence if ok else 0.35, warnings)
