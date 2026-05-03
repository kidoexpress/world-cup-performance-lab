from __future__ import annotations

import streamlit as st


METHODS = ["Monte Carlo", "Elo", "Poisson xG", "Feature model", "Ensemble"]


def render_model_controls() -> tuple[str, dict, bool, int]:
    cols = st.columns([1.2, 1, 1, 1, 1, 1, 1])
    method = cols[0].selectbox("Prediction method", METHODS, index=4)
    weights = {
        "elo": 1.0 if cols[1].toggle("Elo", value=True) else 0.0,
        "form": 1.0 if cols[2].toggle("Form", value=True) else 0.0,
        "xg": 1.0 if cols[3].toggle("xG", value=True) else 0.0,
        "market": 0.65 if cols[4].toggle("Market", value=True) else 0.0,
        "injuries": 0.8 if cols[5].toggle("Injuries", value=True) else 0.0,
    }
    neutral = cols[6].toggle("Neutral", value=True)
    simulations = st.slider("Monte Carlo simulations", 1000, 50000, 5000, step=1000)
    return method, weights, neutral, simulations
