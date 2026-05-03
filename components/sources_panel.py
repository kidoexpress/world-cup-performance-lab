from __future__ import annotations

import pandas as pd
import streamlit as st

from data_sources import api_football, sportmonks, sportradar, statsbomb_open, transfermarkt, understat
from utils.config import source_statuses


def render_sources_panel(sources: pd.DataFrame) -> None:
    statuses = source_statuses()
    live_results = [
        api_football.load("fixtures", "Brazil"),
        sportmonks.load("players", "Brazil"),
        sportradar.load("fixtures", "Brazil"),
        statsbomb_open.load("xg", "Brazil"),
        understat.load("xg", "Brazil"),
        transfermarkt.load("market", "Brazil"),
    ]
    cols = st.columns(3)
    for index, status in enumerate(statuses):
        result = live_results[index] if index < len(live_results) else None
        timestamp = result.timestamp if result else "schema"
        confidence = f"{result.confidence:.0%}" if result else "schema"
        warnings = ", ".join(result.warnings) if result and result.warnings else "No blocking warnings"
        with cols[index % 3]:
            connected = "Connected" if status.connected else status.mode.title()
            st.markdown(
                f"""
                <div class="source-card">
                  <div class="eyebrow">{status.env_var}</div>
                  <h3>{status.name}</h3>
                  <p class="muted">{connected} · confidence {confidence}</p>
                  <p class="muted">{timestamp}</p>
                  <p class="muted">{warnings}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.dataframe(sources, hide_index=True, use_container_width=True)
