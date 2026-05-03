from __future__ import annotations

import pandas as pd
import streamlit as st

from components.pitch import FORMATION_COORDS, build_lineup, render_bench, render_tactical_pitch
from components.prediction_panel import metric_card
from models.formation_predictor import FORMATIONS, coach_style, suggest_formation


def render_match_hud(team: str, opponent: str, players: pd.DataFrame, features: pd.DataFrame) -> tuple[str, str]:
    auto_a = suggest_formation(team, opponent, players, features)
    auto_b = suggest_formation(opponent, team, players, features)
    c1, c2 = st.columns(2)
    formation_a = c1.selectbox("Team A formation", FORMATIONS, index=FORMATIONS.index(auto_a["formation"]))
    formation_b = c2.selectbox("Team B formation", FORMATIONS, index=FORMATIONS.index(auto_b["formation"]))
    t1, t2, t3, t4, t5 = st.columns(5)
    opponent_overlay = t1.toggle("Opponent overlay", value=False)
    show_passing = t2.toggle("Passing lanes", value=False)
    show_defensive = t3.toggle("Defensive block", value=True)
    show_attacking = t4.toggle("Attacking shape", value=True)
    show_weak = t5.toggle("Weak zones", value=False)
    st.markdown("<div class='hud-grid'>", unsafe_allow_html=True)
    left, right = st.columns([0.68, 0.32], gap="large")
    with left:
        st.markdown(
            render_tactical_pitch(
                players,
                team,
                formation_a,
                show_passing=show_passing,
                show_defensive_block=show_defensive,
                show_attacking_shape=show_attacking,
                show_weak_zones=show_weak,
                opponent_overlay=opponent_overlay,
            ),
            unsafe_allow_html=True,
        )
        st.markdown(render_bench(players, team, build_lineup(players, team, formation_a)), unsafe_allow_html=True)
    with right:
        st.markdown("<div class='side-panel'>", unsafe_allow_html=True)
        st.markdown("### Tactical readout")
        st.markdown(metric_card("Formation confidence", f"{auto_a['confidence']:.0%}", auto_a["reason"]), unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(auto_a.get("evidence", {}).items(), columns=["Evidence", "Detail"]), hide_index=True, use_container_width=True)
        unavailable = players.loc[(players["team"].eq(team)) & (players["status"].isin(["Doubtful", "Out", "Managing load"]))]
        st.markdown(metric_card("Unavailable / monitored", str(len(unavailable)), "injury and load flags"), unsafe_allow_html=True)
        selected_player = st.selectbox("Player detail panel", build_lineup(players, team, formation_a)["player"].tolist())
        player = players.loc[players["player"].eq(selected_player)].iloc[0]
        st.markdown(metric_card("Selected player", selected_player, f"{player['role']} · OVR {int(player['overall'])}"), unsafe_allow_html=True)
        st.caption(f"Fitness {int(player['fitness_score'])} · Form {player['form_score']:.1f} · Market €{player['market_value_m_eur']:.1f}M")
        style = coach_style(team, features)
        st.dataframe(pd.DataFrame(style.items(), columns=["Coach-style estimate", "Score"]), hide_index=True, use_container_width=True)
        st.caption("Coach-style values are estimated unless a live source is connected.")
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    return formation_a, formation_b
