from __future__ import annotations

import pandas as pd


def validate_columns(data: pd.DataFrame, required: list[str]) -> tuple[bool, list[str]]:
    missing = [col for col in required if col not in data.columns]
    return not missing, missing


def source_warning(mode: str, missing: list[str] | None = None) -> str:
    if missing:
        return f"Missing columns: {', '.join(missing)}"
    if mode == "demo":
        return "Demo data active because API key or live connector is unavailable."
    if mode == "cached":
        return "Cached data active because live request failed or was skipped."
    return "Live/API data active."
