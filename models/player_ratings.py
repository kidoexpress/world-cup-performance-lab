from __future__ import annotations

import pandas as pd


ATTRIBUTE_SOURCES = {
    "finishing": "Understat xG/xA + API-Football shots/goals demo-normalized",
    "passing": "StatsBomb pass events + FBref-style normalized key passes",
    "chance_creation": "Understat xA + StatsBomb shot-creating actions proxy",
    "dribbling": "StatsBomb carries/take-ons proxy from role metrics",
    "ball_progression": "StatsBomb progressive actions proxy",
    "defensive_actions": "API-Football/StatsBomb tackles and interceptions",
    "pressing": "StatsBomb pressure events proxy",
    "aerial_ability": "Sportradar/API-Football duel feed proxy",
    "discipline": "Cards and defensive actions",
    "fitness": "Sportmonks/API-Football injuries + projected minutes",
    "form": "Recent club and national team form",
    "overall_contribution": "Weighted model blend by position",
}


def player_attribute_explainability(players: pd.DataFrame, player_name: str) -> pd.DataFrame:
    pool = players.copy()
    player = pool.loc[pool["player"].eq(player_name)].iloc[0]
    position_pool = pool.loc[pool["position"].eq(player["position"])]
    metrics = {
        "finishing": player["sho"],
        "passing": player["pas"],
        "chance_creation": min(99, player["key_passes_last_5"] * 5 + player["xA_proxy"] if "xA_proxy" in player else player["pas"]),
        "dribbling": player["dri"],
        "ball_progression": min(99, player["dri"] * 0.55 + player["pas"] * 0.45),
        "defensive_actions": player["def"],
        "pressing": min(99, player["defensive_actions_per_game"] * 18 + player["fitness_score"] * 0.35),
        "aerial_ability": min(99, player["phy"] * 0.65 + (8 if player["position"] in ["DF", "FW"] else 0)),
        "discipline": max(40, 96 - player["defensive_actions_per_game"] * 6),
        "fitness": player["fitness_score"],
        "form": min(99, player["form_score"]),
        "overall_contribution": player["overall"],
    }
    rows = []
    for attr, value in metrics.items():
        position_values = position_pool.apply(lambda row: _attribute_value(row, attr), axis=1)
        rows.append(
            {
                "attribute": attr.replace("_", " ").title(),
                "score": round(float(value), 1),
                "position_percentile": round((position_values.le(value).mean()) * 100, 1),
                "team_delta": round(float(value) - float(pool.loc[pool["team"].eq(player["team"])].apply(lambda row: _attribute_value(row, attr), axis=1).mean()), 1),
                "pool_delta": round(float(value) - float(pool.apply(lambda row: _attribute_value(row, attr), axis=1).mean()), 1),
                "confidence": 0.62 if attr in ["dribbling", "pressing", "aerial_ability"] else 0.74,
                "source": ATTRIBUTE_SOURCES[attr],
            }
        )
    return pd.DataFrame(rows)


def _attribute_value(row: pd.Series, attr: str) -> float:
    mapping = {
        "finishing": row["sho"],
        "passing": row["pas"],
        "chance_creation": row["pas"],
        "dribbling": row["dri"],
        "ball_progression": row["dri"] * 0.55 + row["pas"] * 0.45,
        "defensive_actions": row["def"],
        "pressing": row["defensive_actions_per_game"] * 18 + row["fitness_score"] * 0.35,
        "aerial_ability": row["phy"] * 0.65,
        "discipline": max(40, 96 - row["defensive_actions_per_game"] * 6),
        "fitness": row["fitness_score"],
        "form": min(99, row["form_score"]),
        "overall_contribution": row["overall"],
    }
    return float(mapping[attr])
