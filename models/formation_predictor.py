from __future__ import annotations

import pandas as pd

from data_sources.historical_matches import get_coach_tactical_patterns, get_common_formations_from_matches

FORMATIONS = ["4-3-3", "4-2-3-1", "4-4-2", "3-5-2", "3-4-3", "5-3-2", "4-1-4-1"]


def suggest_formation(team: str, opponent: str, players: pd.DataFrame, features: pd.DataFrame, requested: str | None = None) -> dict:
    team_players = players.loc[players["team"].eq(team)]
    opponent_row = features.loc[features["team"].eq(opponent)].iloc[0]
    common = get_common_formations_from_matches(team, 15)
    coach = get_coach_tactical_patterns(team)
    historical_top = common.iloc[0]["formation"] if not common.empty else "4-3-3"
    historical_share = float(common.iloc[0]["share"]) if not common.empty else 0.45
    fit_defenders = len(team_players.loc[(team_players["position"].eq("DF")) & (team_players["status"].eq("Fit"))])
    fit_midfielders = len(team_players.loc[(team_players["position"].eq("MF")) & (team_players["status"].eq("Fit"))])
    pace_attack = team_players.loc[team_players["position"].eq("FW"), "pac"].mean()
    if requested and requested in FORMATIONS:
        formation = requested
        confidence = 0.72
        reason = "User-selected formation; starters optimized by role, status and minutes."
    elif fit_defenders >= 5 and opponent_row["xg_per_90"] > 1.45:
        formation = "5-3-2"
        confidence = max(0.64, historical_share * 0.45 + 0.42)
        reason = "Extra defender selected because opponent attacking xG is high; recent lineup evidence supports defensive cover."
    elif fit_midfielders >= 5 and opponent_row["recent_form_10"] > 0.58:
        formation = "4-2-3-1"
        confidence = max(0.66, historical_share * 0.48 + 0.40)
        reason = "Double pivot protects central zones against strong recent form; coach pattern favors midfield control."
    elif pace_attack > 82:
        formation = "4-3-3"
        confidence = max(0.68, historical_share * 0.50 + 0.38)
        reason = "Wide attacking pace supports a 4-3-3 transition plan, especially against teams vulnerable in fullback zones."
    else:
        formation = historical_top
        confidence = max(0.58, historical_share * 0.62)
        reason = f"Recent match evidence points to {historical_top}; coach pattern: {coach['pressing_pattern']}."
    evidence = {
        "recent_matches": f"{historical_top} used in {historical_share:.0%} of available recent matches",
        "coach_pattern": coach["coach_pattern_source"],
        "available_players": f"{fit_defenders} fit defenders, {fit_midfielders} fit midfielders",
        "opponent_context": f"Opponent xG/90 {opponent_row['xg_per_90']:.2f}, recent form {opponent_row['recent_form_10']:.2f}",
    }
    return {"formation": formation, "confidence": min(confidence, 0.88), "reason": reason, "evidence": evidence}


def formation_comparison(team: str, opponent: str, players: pd.DataFrame, features: pd.DataFrame) -> pd.DataFrame:
    base = features.loc[features["team"].eq(team)].iloc[0]
    opp = features.loc[features["team"].eq(opponent)].iloc[0]
    rows = []
    for formation in FORMATIONS:
        shape_bonus = {
            "4-3-3": (0.04, 0.12, 76, 84, 44),
            "4-2-3-1": (0.02, 0.04, 82, 72, 38),
            "4-4-2": (-0.01, -0.04, 70, 66, 42),
            "3-5-2": (-0.02, -0.12, 84, 61, 45),
            "3-4-3": (0.01, 0.08, 72, 82, 52),
            "5-3-2": (-0.04, -0.18, 78, 54, 31),
            "4-1-4-1": (0.00, -0.02, 85, 68, 36),
        }[formation]
        win = max(0.08, min(0.82, 0.42 + (base["elo_rating"] - opp["elo_rating"]) / 900 + shape_bonus[0]))
        xg_for = max(0.35, base["xg_per_90"] + shape_bonus[1])
        xg_against = max(0.25, opp["xg_per_90"] - shape_bonus[1] * 0.45 + shape_bonus[4] / 300)
        rows.append(
            {
                "Formation": formation,
                "Predicted win %": win,
                "xG For": xg_for,
                "xG Against": xg_against,
                "Midfield control": shape_bonus[2],
                "Wide threat": shape_bonus[3],
                "Defensive risk": shape_bonus[4],
                "Confidence": suggest_formation(team, opponent, players, features, requested=formation)["confidence"],
            }
        )
    return pd.DataFrame(rows)


def coach_style(team: str, features: pd.DataFrame) -> dict:
    row = features.loc[features["team"].eq(team)].iloc[0]
    return {
        "pressing_intensity": int(row.get("pressing_score", 78)),
        "defensive_line": int(62 + row["recent_form_10"] * 22),
        "possession_tendency": int(row.get("possession_pct", 52)),
        "transition_speed": int(row.get("transition_score", 80)),
        "crossing_tendency": int(row.get("set_piece_score", 78)),
        "central_progression": int(row.get("chemistry_score", 80)),
        "reliance_on_stars": int(min(95, row.get("avg_overall", 76) + row.get("squad_market_value", 500) / 55)),
        "substitution_pattern": int(row.get("depth_score", 76)),
    }
