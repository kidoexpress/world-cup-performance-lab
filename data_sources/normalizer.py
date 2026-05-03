from __future__ import annotations

import pandas as pd


def normalize_fixture_frame(data: pd.DataFrame, source: str) -> pd.DataFrame:
    out = data.copy()
    out["source"] = source
    return out


def normalize_player_frame(data: pd.DataFrame, source: str) -> pd.DataFrame:
    out = data.copy()
    out["source"] = source
    return out


def normalize_xg_frame(data: pd.DataFrame, source: str) -> pd.DataFrame:
    out = data.copy()
    out["source"] = source
    return out
