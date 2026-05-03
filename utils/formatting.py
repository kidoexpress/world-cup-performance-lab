from __future__ import annotations


NATION_FLAGS = {
    "Argentina": "🇦🇷",
    "Australia": "🇦🇺",
    "Belgium": "🇧🇪",
    "Brazil": "🇧🇷",
    "Canada": "🇨🇦",
    "Colombia": "🇨🇴",
    "Croatia": "🇭🇷",
    "Ecuador": "🇪🇨",
    "Egypt": "🇪🇬",
    "England": "🏴",
    "France": "🇫🇷",
    "Germany": "🇩🇪",
    "Japan": "🇯🇵",
    "Mexico": "🇲🇽",
    "Morocco": "🇲🇦",
    "Netherlands": "🇳🇱",
    "Norway": "🇳🇴",
    "Portugal": "🇵🇹",
    "Senegal": "🇸🇳",
    "South Korea": "🇰🇷",
    "Spain": "🇪🇸",
    "Switzerland": "🇨🇭",
    "Uruguay": "🇺🇾",
    "USA": "🇺🇸",
}


def money_m(value: float) -> str:
    return f"€{value:,.1f}M"


def minutes(value: float) -> str:
    return f"{int(value):,}"


def pct(value: float) -> str:
    return f"{value:.1%}"


def flag(team: str) -> str:
    return NATION_FLAGS.get(team, "🏳️")
