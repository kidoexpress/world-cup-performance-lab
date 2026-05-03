from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ApiStatus:
    name: str
    env_var: str
    connected: bool
    mode: str


def get_api_key(env_var: str) -> str | None:
    return os.getenv(env_var) or None


def source_statuses() -> list[ApiStatus]:
    sources = [
        ("API-Football", "API_FOOTBALL_KEY"),
        ("Sportmonks", "SPORTMONKS_KEY"),
        ("Sportradar", "SPORTRADAR_KEY"),
        ("StatsBomb Open Data", ""),
        ("Understat", ""),
        ("Transfermarkt", ""),
        ("FBref-style schema", ""),
    ]
    statuses: list[ApiStatus] = []
    for name, env_var in sources:
        connected = bool(env_var and get_api_key(env_var))
        mode = "connected" if connected else "demo data"
        if not env_var:
            mode = "public/demo schema"
        statuses.append(ApiStatus(name=name, env_var=env_var or "not required", connected=connected, mode=mode))
    return statuses
