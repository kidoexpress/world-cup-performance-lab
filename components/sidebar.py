from __future__ import annotations

import streamlit as st


PAGES = {
    "🏠 Match Lab": "Match Lab",
    "🧩 Squad Builder": "Squad Builder",
    "⭐ Player Lab": "Player Lab",
    "📐 Formation Lab": "Formation Lab",
    "🏆 Bracket Simulator": "Bracket Simulator",
    "🔌 Data Sources": "Data Sources",
    "🧠 Model Explainability": "Model Explainability",
}


def render_sidebar() -> str:
    st.sidebar.title("World Cup Lab")
    st.sidebar.caption("Prediction, scouting and tournament simulation")
    selected = st.sidebar.radio("Navigation", list(PAGES.keys()), label_visibility="collapsed")
    st.sidebar.divider()
    st.sidebar.caption("Local mode: demo data + API-ready adapters")
    return PAGES[selected]
