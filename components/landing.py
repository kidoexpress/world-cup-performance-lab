from __future__ import annotations

import streamlit as st


TILES = [
    ("Match Lab", "Prediction HUD and source-backed matchup reasons", "⚡", "5 models"),
    ("Squad Builder", "Starters, reserves, injuries and bench impact", "🧩", "154 players"),
    ("Player Lab", "Explainable attributes and player comparisons", "🎯", "12 traits"),
    ("Formation Lab", "Coach style, shape confidence and weak points", "📐", "7 shapes"),
    ("Bracket Simulator", "Monte Carlo tournament progression", "🏆", "50k sims"),
    ("Data Sources", "API status, cache, demo mode and confidence", "🔌", "7 sources"),
    ("Model Explainability", "Why this prediction and where it comes from", "🧠", "auditable"),
]


def render_landing_tiles() -> None:
    cols = st.columns(4)
    for idx, (title, subtitle, icon, metric) in enumerate(TILES):
        with cols[idx % 4]:
            st.markdown(
                f"""
                <div class="landing-tile">
                  <div class="tile-icon">{icon}</div>
                  <h3>{title}</h3>
                  <p>{subtitle}</p>
                  <span>{metric}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
