from __future__ import annotations

from html import escape

import pandas as pd

STATUS_CLASS = {"Fit": "fit", "Managing load": "load", "Doubtful": "doubt", "Out": "out"}

FORMATION_COORDS = {
    "4-3-3": {"GK": [(50, 91)], "DF": [(16, 72), (38, 75), (62, 75), (84, 72)], "MF": [(30, 52), (50, 57), (70, 52)], "FW": [(24, 28), (50, 22), (76, 28)]},
    "4-2-3-1": {"GK": [(50, 91)], "DF": [(16, 72), (38, 75), (62, 75), (84, 72)], "MF": [(39, 58), (61, 58), (24, 41), (50, 37), (76, 41)], "FW": [(50, 22)]},
    "4-4-2": {"GK": [(50, 91)], "DF": [(16, 72), (38, 75), (62, 75), (84, 72)], "MF": [(18, 50), (40, 53), (60, 53), (82, 50)], "FW": [(40, 25), (60, 25)]},
    "3-5-2": {"GK": [(50, 91)], "DF": [(28, 74), (50, 77), (72, 74)], "MF": [(14, 51), (34, 55), (50, 58), (66, 55), (86, 51)], "FW": [(40, 25), (60, 25)]},
    "3-4-3": {"GK": [(50, 91)], "DF": [(28, 74), (50, 77), (72, 74)], "MF": [(20, 54), (42, 57), (58, 57), (80, 54)], "FW": [(25, 29), (50, 23), (75, 29)]},
    "5-3-2": {"GK": [(50, 91)], "DF": [(10, 70), (30, 74), (50, 77), (70, 74), (90, 70)], "MF": [(30, 53), (50, 57), (70, 53)], "FW": [(40, 25), (60, 25)]},
    "4-1-4-1": {"GK": [(50, 91)], "DF": [(16, 72), (38, 75), (62, 75), (84, 72)], "MF": [(50, 62), (18, 47), (40, 50), (60, 50), (82, 47)], "FW": [(50, 23)]},
}

FORMATION_POSITION_ORDER = {
    "4-3-3": ["GK", "DF", "DF", "DF", "DF", "MF", "MF", "MF", "FW", "FW", "FW"],
    "4-2-3-1": ["GK", "DF", "DF", "DF", "DF", "MF", "MF", "MF", "MF", "MF", "FW"],
    "4-4-2": ["GK", "DF", "DF", "DF", "DF", "MF", "MF", "MF", "MF", "FW", "FW"],
    "3-5-2": ["GK", "DF", "DF", "DF", "MF", "MF", "MF", "MF", "MF", "FW", "FW"],
    "3-4-3": ["GK", "DF", "DF", "DF", "MF", "MF", "MF", "MF", "FW", "FW", "FW"],
    "5-3-2": ["GK", "DF", "DF", "DF", "DF", "DF", "MF", "MF", "MF", "FW", "FW"],
    "4-1-4-1": ["GK", "DF", "DF", "DF", "DF", "MF", "MF", "MF", "MF", "MF", "FW"],
}


def build_lineup(players: pd.DataFrame, team: str, formation: str) -> pd.DataFrame:
    team_players = players.loc[players["team"].eq(team)].copy()
    team_players["lineup_score"] = (
        team_players["overall"] * 1.25
        + team_players["projected_minutes"] * 0.28
        + team_players["fitness_score"] * 0.16
        + team_players["role_score"].fillna(team_players["form_score"]) * 0.12
    )
    selected = []
    used: set[str] = set()
    for position in FORMATION_POSITION_ORDER[formation]:
        pool = team_players.loc[(team_players["position"].eq(position)) & (~team_players["player"].isin(used))]
        if pool.empty:
            pool = team_players.loc[~team_players["player"].isin(used)]
        row = pool.nlargest(1, "lineup_score").iloc[0]
        selected.append(row)
        used.add(str(row["player"]))
    return pd.DataFrame(selected).reset_index(drop=True)


def render_tactical_pitch(
    players: pd.DataFrame,
    team: str,
    formation: str,
    show_passing: bool = False,
    show_defensive_block: bool = False,
    show_attacking_shape: bool = True,
    show_weak_zones: bool = False,
    opponent_overlay: bool = False,
) -> str:
    lineup = build_lineup(players, team, formation)
    coords_flat = [point for group in FORMATION_COORDS[formation].values() for point in group]
    markers: list[str] = []
    for idx, (_, row) in enumerate(lineup.iterrows()):
        x, y = coords_flat[idx]
        status = STATUS_CLASS.get(row["status"], "load")
        tooltip = (
            f"{row['player']} | {row['role']} | OVR {int(row['overall'])} | "
            f"Fitness {int(row['fitness_score'])} | Form {row['form_score']:.1f}"
        )
        markers.append(
            f'<div class="hud-player {status}" title="{escape(tooltip)}" style="left:{x}%; top:{y}%;">'
            f"<b>{idx + 1}</b><span>{escape(_short_name(row['player']))}</span><em>{escape(row['role'][:20])}</em></div>"
        )
    layers = []
    if show_passing:
        layers.append("<div class='passing-lanes'></div>")
    if show_defensive_block:
        layers.append("<div class='defensive-block'></div>")
    if show_attacking_shape:
        layers.append("<div class='attacking-shape'></div>")
    if show_weak_zones:
        layers.append("<div class='weak-zone left'></div><div class='weak-zone right'></div>")
    if opponent_overlay:
        layers.append("<div class='opponent-overlay'><span>Opponent block preview</span></div>")
    pitch_lines = (
        "<div class='pitch-mark touch'></div><div class='pitch-mark halfway'></div><div class='pitch-mark center-circle'></div>"
        "<div class='pitch-mark penalty top'></div><div class='pitch-mark penalty bottom'></div>"
        "<div class='pitch-mark six top'></div><div class='pitch-mark six bottom'></div>"
        "<div class='pitch-mark spot top'></div><div class='pitch-mark spot bottom'></div>"
    )
    return f"<div class='hud-pitch'>{pitch_lines}{''.join(layers)}{''.join(markers)}</div>"


def render_bench(players: pd.DataFrame, team: str, lineup: pd.DataFrame) -> str:
    starters = set(lineup["player"])
    bench = players.loc[(players["team"].eq(team)) & (~players["player"].isin(starters))].sort_values("overall", ascending=False).head(8)
    unavailable = players.loc[(players["team"].eq(team)) & (players["status"].isin(["Doubtful", "Out"]))]
    items = "".join(
        f"<div class='bench-chip'><b>{escape(row['player'])}</b><span>{row['position']} · OVR {int(row['overall'])} · {escape(row['status'])}</span></div>"
        for _, row in bench.iterrows()
    )
    unavailable_items = "".join(
        f"<div class='bench-chip unavailable'><b>{escape(row['player'])}</b><span>{escape(row['status_detail'])}</span></div>"
        for _, row in unavailable.iterrows()
    )
    unavailable_html = unavailable_items or '<span class="muted">No unavailable players in demo data</span>'
    return f"<div class='bench-label'>Substitutes bench</div><div class='bench-row'>{items}</div><div class='bench-label'>Unavailable / monitored</div><div class='bench-row'>{unavailable_html}</div>"


def _short_name(name: str) -> str:
    parts = name.split()
    if len(parts) <= 2:
        return name
    return parts[-1]
