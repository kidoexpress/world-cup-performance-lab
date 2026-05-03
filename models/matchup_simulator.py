from __future__ import annotations

import pandas as pd


def matchup_reasons(team: str, opponent: str, features: pd.DataFrame, players: pd.DataFrame) -> dict:
    left = features.loc[features["team"].eq(team)].iloc[0]
    right = features.loc[features["team"].eq(opponent)].iloc[0]
    left_players = players.loc[players["team"].eq(team)]
    right_players = players.loc[players["team"].eq(opponent)]
    team_reasons = [
        f"Elo edge: {left['elo_rating']:.0f} vs {right['elo_rating']:.0f}",
        f"Squad value: €{left['squad_market_value']:.0f}M vs €{right['squad_market_value']:.0f}M",
        f"Average OVR: {left['avg_overall']:.1f} vs {right['avg_overall']:.1f}",
        f"Projected starter minutes advantage: {left['projected_starter_minutes']:.0f}",
        f"Top attacker form: {left_players.sort_values('form_score', ascending=False).iloc[0]['player']}",
    ]
    opponent_reasons = [
        f"Transition threat score: {right.get('transition_score', 80):.0f}",
        f"Bench depth score: {right.get('depth_score', 76):.0f}",
        f"Recent form index: {right['recent_form_10']:.2f}",
        f"Lower injury count: {int(right['likely_starter_injuries'])}",
        f"Top player OVR: {right_players.sort_values('overall', ascending=False).iloc[0]['player']}",
    ]
    return {
        "team_reasons": team_reasons,
        "opponent_reasons": opponent_reasons,
        "tactical_mismatch": "Wide progression vs fullback defensive workload",
        "player_matchup": f"{left_players.sort_values('dri', ascending=False).iloc[0]['player']} vs {right_players.loc[right_players['position'].eq('DF')].sort_values('def', ascending=False).iloc[0]['player']}",
        "bench_impact": round(left_players.loc[left_players["projected_minutes"].lt(65), "form_score"].mean() - right_players.loc[right_players["projected_minutes"].lt(65), "form_score"].mean(), 1),
    }
