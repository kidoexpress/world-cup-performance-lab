from __future__ import annotations

from html import escape

import pandas as pd
import streamlit as st

from data_sources.fbref_style_schema import build_player_table
from utils.formatting import minutes, money_m


def _format_cell(col: str, value) -> str:
    if col == "Market Value":
        return money_m(float(value))
    if col == "Min":
        return minutes(float(value))
    if col.endswith("/90") or col in {"xG", "xA", "xG+xA", "90s"}:
        return f"{float(value):.2f}"
    return escape(str(value))


def render_player_table(players: pd.DataFrame) -> pd.DataFrame:
    st.markdown('<div class="section-title"><div><h2>FBref-style player table</h2><p>Own schema inspired by football reference tables, with filters and export.</p></div><span class="tag">Sortable source data</span></div>', unsafe_allow_html=True)
    controls = st.columns([1.4, 1, 1, 1, 1])
    search = controls[0].text_input("Search player", "")
    positions = controls[1].multiselect("Position", sorted(players["position"].unique()), default=sorted(players["position"].unique()))
    nations = controls[2].multiselect("Nation", sorted(players["team"].unique()), default=sorted(players["team"].unique())[:8])
    clubs = controls[3].multiselect("Club", sorted(players["club"].unique()))
    min_minutes = controls[4].slider("Min minutes", 0, int(players["club_minutes_season"].max()), 0, step=100)
    more = st.columns(3)
    min_value = more[0].slider("Min market value (€M)", 0.0, float(players["market_value_m_eur"].max()), 0.0, step=5.0)
    per90 = more[1].toggle("Show per 90 stats", value=True)
    min900 = more[2].toggle("Minimum 900 minutes", value=False)

    filtered = players.copy()
    if search:
        filtered = filtered.loc[filtered["player"].str.contains(search, case=False, na=False)]
    filtered = filtered.loc[filtered["position"].isin(positions) & filtered["team"].isin(nations)]
    if clubs:
        filtered = filtered.loc[filtered["club"].isin(clubs)]
    filtered = filtered.loc[filtered["club_minutes_season"].ge(900 if min900 else min_minutes)]
    filtered = filtered.loc[filtered["market_value_m_eur"].ge(min_value)]
    table = build_player_table(filtered, per90=per90).sort_values("Overall Score", ascending=False)
    st.download_button("Export CSV", table.to_csv(index=False).encode("utf-8"), "player_stats.csv", "text/csv")

    groups = [
        ("Basic", 5),
        ("Playing Time", 4),
        ("Performance", 8),
        ("Expected", 3),
        ("Per 90", 5),
        ("Market", 1),
        ("Explainability", 3),
    ]
    header = "<tr class='group'>" + "".join(f"<th colspan='{span}'>{name}</th>" for name, span in groups) + "</tr>"
    header += "<tr>" + "".join(f"<th>{escape(col)}</th>" for col in table.columns) + "</tr>"
    rows = []
    for idx, row in table.head(120).iterrows():
        cells = []
        for col in table.columns:
            cls = "sticky-col" if col == "Player" else "num" if pd.api.types.is_numeric_dtype(table[col]) else ""
            value = _format_cell(col, row[col])
            if col == "Player":
                value = f"<a href='#'>{value}</a>"
            cells.append(f"<td class='{cls}'>{value}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")
    st.markdown(f"<div class='fbref-wrap'><table class='fbref-table'><thead>{header}</thead><tbody>{''.join(rows)}</tbody></table></div>", unsafe_allow_html=True)
    return filtered
