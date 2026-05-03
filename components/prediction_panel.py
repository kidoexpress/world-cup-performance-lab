from __future__ import annotations

from html import escape

import streamlit as st


def metric_card(label: str, value: str, hint: str = "") -> str:
    hint_html = f"<span>{escape(hint)}</span>" if hint else ""
    return f'<div class="metric-card"><small>{escape(label)}</small><strong>{escape(value)}</strong>{hint_html}</div>'


def prob_card(label: str, value: float, color: str) -> str:
    return (
        '<div class="prob-card">'
        f'<div class="prob-label">{escape(label)}</div>'
        f'<div class="prob-value">{value:.1%}</div>'
        f'<div class="prob-track"><span style="width:{max(4, round(value * 100))}%;background:{color};"></span></div>'
        "</div>"
    )


def render_probability_panel(prediction: dict, team_label: str, opponent_label: str) -> None:
    st.markdown(
        '<div class="prob-grid">'
        + prob_card(f"{team_label} win", prediction["team_win"], "#00d084")
        + prob_card("Draw", prediction["draw"], "#f4d35e")
        + prob_card(f"{opponent_label} win", prediction["opponent_win"], "#ff6b4a")
        + "</div>"
        + f'<div class="prediction">Most likely scoreline: {escape(prediction["scoreline"])} · xG {prediction["expected_goals_team"]:.2f} - {prediction["expected_goals_opponent"]:.2f}</div>',
        unsafe_allow_html=True,
    )
