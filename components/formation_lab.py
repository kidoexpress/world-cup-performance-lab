from __future__ import annotations

import pandas as pd
import streamlit as st

from models.formation_predictor import FORMATIONS, suggest_formation


def render_formation_lab(team: str, opponent: str, players: pd.DataFrame, features: pd.DataFrame) -> None:
    st.subheader("Formation Lab")
    rows = []
    for formation in FORMATIONS:
        result = suggest_formation(team, opponent, players, features, requested=formation)
        rows.append({"formation": formation, "confidence": result["confidence"], "why": result["reason"]})
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
