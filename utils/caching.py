from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

CACHE_DIR = Path("data/cache")


def cache_path(source: str, key: str) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR / f"{source}_{key}.csv"


def read_cache(source: str, key: str) -> pd.DataFrame | None:
    path = cache_path(source, key)
    if path.exists():
        return pd.read_csv(path)
    return None


def write_cache(source: str, key: str, data: pd.DataFrame) -> None:
    data.to_csv(cache_path(source, key), index=False)


def load_timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
