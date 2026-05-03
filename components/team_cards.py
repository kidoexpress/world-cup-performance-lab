from __future__ import annotations

from html import escape

import pandas as pd
import streamlit as st

from utils.formatting import flag, money_m


def render_team_mini(row: pd.Series) -> None:
    st.markdown(
        f"""
        <div class="team-mini">
          <div class="eyebrow">{flag(row['team'])} {escape(row['confederation'])}</div>
          <h3>{escape(row['label'])}</h3>
          <p class="muted">FIFA #{int(row['fifa_rank'])} · {escape(row['primary_formation'])}</p>
          <strong>{row['model_rating']:.1f}</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )


def squad_summary(players: pd.DataFrame, team: str) -> dict:
    squad = players.loc[players["team"].eq(team)]
    return {
        "value": money_m(float(squad["market_value_m_eur"].sum())),
        "age": f"{squad['age'].mean():.1f}",
        "overall": f"{squad['overall'].mean():.1f}",
        "injuries": str(int(squad["status"].ne("Fit").sum())),
    }
