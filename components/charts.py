from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def dark_layout(fig, height: int = 360):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.03)",
        font_color="#f7f7f4",
        margin=dict(l=10, r=10, t=28, b=10),
    )
    return fig


def team_radar(left: pd.Series, right: pd.Series) -> go.Figure:
    categories = ["Elo", "Form", "xG", "Squad €", "OVR", "Fitness"]
    left_values = [left["elo_rating"] / 20, left["recent_form_10"] * 100, left["xg_per_90"] * 45, left["squad_market_value"] / 12, left["avg_overall"], 100 - left["injury_risk"]]
    right_values = [right["elo_rating"] / 20, right["recent_form_10"] * 100, right["xg_per_90"] * 45, right["squad_market_value"] / 12, right["avg_overall"], 100 - right["injury_risk"]]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=left_values, theta=categories, fill="toself", name=left["label"], line_color="#00d084"))
    fig.add_trace(go.Scatterpolar(r=right_values, theta=categories, fill="toself", name=right["label"], line_color="#ff6b4a"))
    fig.update_layout(polar=dict(bgcolor="rgba(255,255,255,0.03)", radialaxis=dict(range=[0, 100], gridcolor="rgba(255,255,255,.12)")), showlegend=True)
    return dark_layout(fig, 360)


def top_goals_per90(players: pd.DataFrame):
    top = players.assign(goals_90=players["club_goals_season"] / (players["club_minutes_season"].clip(lower=90) / 90)).sort_values("goals_90", ascending=False).head(12)
    return dark_layout(px.bar(top, x="goals_90", y="player", color="overall", orientation="h", labels={"goals_90": "Goals/90", "player": "Player"}), 380)


def market_xg_scatter(players: pd.DataFrame):
    df = players.assign(xg_contribution=players["club_goals_season"] * 0.86 + players["club_assists_season"] * 0.65)
    return dark_layout(px.scatter(df, x="market_value_m_eur", y="xg_contribution", size="overall", color="position", hover_name="player", labels={"market_value_m_eur": "Market value (€M)", "xg_contribution": "xG + xA proxy"}), 380)


def recent_form_chart(matches: pd.DataFrame, team: str):
    df = matches.loc[matches["team"].eq(team)].sort_values("date").tail(10).copy()
    if df.empty:
        df = pd.DataFrame({"date": pd.date_range("2025-01-01", periods=5), "result_points": [1, 3, 1, 0, 3]})
    return dark_layout(px.line(df, x="date", y="result_points", markers=True, labels={"result_points": "Points", "date": "Date"}), 300)


def tournament_probability_chart(probabilities: pd.DataFrame, labels: pd.DataFrame):
    df = probabilities.merge(labels[["team", "label"]], on="team", how="left").head(12)
    return dark_layout(px.bar(df.sort_values("tournament_win_probability"), x="tournament_win_probability", y="label", orientation="h", labels={"tournament_win_probability": "Tournament win probability", "label": "Team"}), 430)
