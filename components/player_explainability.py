from __future__ import annotations

import plotly.express as px
import streamlit as st

from components.charts import dark_layout
from models.player_ratings import player_attribute_explainability


def render_player_explainability(players, player_name: str) -> None:
    table = player_attribute_explainability(players, player_name)
    st.subheader("Why this player score?")
    fig = px.bar(table, x="score", y="attribute", orientation="h", color="position_percentile", color_continuous_scale=["#ef4444", "#f59e0b", "#38bdf8"], labels={"score": "Score", "attribute": "Attribute", "position_percentile": "Position percentile"})
    st.plotly_chart(dark_layout(fig, 430), use_container_width=True)
    st.dataframe(table, hide_index=True, use_container_width=True)
