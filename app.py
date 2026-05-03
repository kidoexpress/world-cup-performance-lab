from __future__ import annotations

from html import escape

import pandas as pd
import plotly.express as px
import streamlit as st

from components.charts import (
    dark_layout,
    market_xg_scatter,
    recent_form_chart,
    team_radar,
    top_goals_per90,
    tournament_probability_chart,
)
from components.hero import render_hero
from components.hud import render_match_hud
from components.landing import render_landing_tiles
from components.model_selector import render_model_controls
from components.player_table import render_player_table
from components.player_explainability import render_player_explainability
from components.prediction_panel import metric_card, render_probability_panel
from components.sidebar import render_sidebar
from components.sources_panel import render_sources_panel
from components.team_cards import render_team_mini, squad_summary
from components.formation_lab import render_formation_lab
from data_sources import api_football, sportmonks, sportradar, statsbomb_open, transfermarkt, understat
from data_sources.demo_data import get_injuries
from data_sources.historical_matches import calculate_matchup_history, get_head_to_head_matches
from models.elo_model import predict_elo
from models.ensemble import predict_ensemble
from models.feature_engineering import build_team_feature_table
from models.feature_model import predict_feature_model
from models.monte_carlo import simulate_knockout
from models.poisson_model import predict_poisson
from models.ranking_model import rank_teams
from models.matchup_simulator import matchup_reasons
from models.player_overall import calculate_player_overall
from models.formation_predictor import formation_comparison
from src.data_prep import (
    latest_team_features,
    load_data_sources,
    load_player_form,
    load_team_matches,
    load_team_profiles,
    load_world_cup_history,
    probable_lineup,
    team_history_features,
    team_player_features,
)
from utils.formatting import flag, money_m
from utils.styles import APP_CSS


st.set_page_config(page_title="World Cup Performance Lab", page_icon="🏆", layout="wide", initial_sidebar_state="expanded")
st.markdown(APP_CSS, unsafe_allow_html=True)

DATA_VERSION = "dashboard-refactor-v1"
STATUS_CLASS = {"Fit": "fit", "Managing load": "load", "Doubtful": "doubt", "Out": "out"}


@st.cache_data
def load_app_data(version: str) -> dict[str, pd.DataFrame]:
    matches = load_team_matches()
    players = calculate_player_overall(load_player_form())
    profiles = load_team_profiles()
    history = load_world_cup_history()
    sources = load_data_sources()
    team_form = latest_team_features(matches).merge(team_player_features(players), on="team", how="left")
    history_features = team_history_features(history)
    team_table = (
        profiles.merge(team_form, on="team", how="left", suffixes=("", "_recent"))
        .merge(history_features, on="team", how="left")
        .fillna(
            {
                "squad_form_score": 62,
                "fitness_score": 78,
                "rating_last_5": 6.8,
                "availability": 0.82,
                "result_points": 1.2,
                "goal_diff": 0,
                "xg_diff": 0,
                "wc_history_score": 48,
                "wc_goals_per_game": 1.1,
                "wc_points_total": 0,
            }
        )
    )
    team_table["strength_index"] = (
        100
        - team_table["fifa_rank"] * 0.55
        + team_table["chemistry_score"] * 0.18
        + team_table["depth_score"] * 0.16
        + team_table["club_quality_score"] * 0.18
        + team_table["squad_form_score"] * 0.16
        + team_table["wc_history_score"] * 0.12
        - team_table["injury_risk"] * 0.18
    ).round(1)
    feature_table = build_team_feature_table(team_table, players)
    ranked = rank_teams(feature_table)
    return {
        "matches": matches,
        "players": players,
        "profiles": profiles,
        "history": history,
        "sources": sources,
        "team_form": team_form,
        "team_table": team_table,
        "features": feature_table,
        "ranked": ranked,
    }


def player_chip(row: pd.Series, x: int, y: int) -> str:
    status = STATUS_CLASS.get(row["status"], "load")
    return (
        f'<div class="player-chip {status}" style="left:{x}%; top:{y}%;">'
        f"<strong>{escape(row['player'])}</strong><span>{escape(row['position'])} · OVR {int(row['overall'])}</span></div>"
    )


def render_pitch(lineup: pd.DataFrame) -> str:
    coords = {"GK": [(50, 86)], "DF": [(18, 66), (39, 68), (61, 68), (82, 66)], "MF": [(28, 43), (50, 47), (72, 43)], "FW": [(24, 19), (50, 15), (76, 19)]}
    chips = []
    for position, points in coords.items():
        group = lineup.loc[lineup["position"] == position].sort_values("lineup_score", ascending=False)
        for (_, row), (x, y) in zip(group.iterrows(), points):
            chips.append(player_chip(row, x, y))
    return f'<div class="pitch-card"><div class="pitch-lines"></div>{"".join(chips)}</div>'


def render_ea_card(player: pd.Series) -> str:
    photo = (
        f'<img src="{escape(player["photo_url"])}" alt="{escape(player["player"])}">'
        if player["photo_url"]
        else f'<div class="card-initials">{escape("".join(part[0] for part in player["player"].split()[:2]).upper())}</div>'
    )
    return f"""
    <div class="ea-card">
      <div class="ea-top"><div><div class="ea-overall">{int(player['overall'])}</div><div class="ea-position">{escape(player['position'])}</div></div><div class="ea-value">{money_m(player['market_value_m_eur'])}</div></div>
      <div class="ea-photo">{photo}</div>
      <div class="ea-name">{escape(player['player'])}</div>
      <div class="ea-club">{flag(player['team'])} {escape(player['team'])} · {escape(player['club'])}</div>
      <div class="ea-stats">
        <div><b>PAC</b><span>{int(player['pac'])}</span></div><div><b>SHO</b><span>{int(player['sho'])}</span></div><div><b>PAS</b><span>{int(player['pas'])}</span></div>
        <div><b>DRI</b><span>{int(player['dri'])}</span></div><div><b>DEF</b><span>{int(player['def'])}</span></div><div><b>PHY</b><span>{int(player['phy'])}</span></div>
      </div>
    </div>
    """


data = load_app_data(DATA_VERSION)
players = data["players"]
matches = data["matches"]
team_table = data["team_table"]
features = data["features"]
ranked = data["ranked"]
history = data["history"]
sources = data["sources"]
labels = dict(zip(team_table["label"], team_table["team"]))
team_to_label = dict(zip(team_table["team"], team_table["label"]))
teams_with_players = sorted(players["team"].unique())

page = render_sidebar()
render_hero(len(team_table), 25000, len(sources), 0.76)
render_landing_tiles()

if page == "Match Lab":
    st.markdown('<div id="outcome-prediction" class="section-title"><div><h2>Interactive Match HUD</h2><p>Pick teams, choose model, inspect formations, bench impact and source-backed reasons.</p></div><span class="tag">Tactical HUD</span></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    team_label = c1.selectbox("Team A", [team_to_label[t] for t in teams_with_players], index=0)
    team = labels[team_label]
    opponent_options = [t for t in teams_with_players if t != team]
    opponent_label = c2.selectbox("Team B", [team_to_label[t] for t in opponent_options], index=0)
    opponent = labels[opponent_label]
    method, weights, neutral, simulations = render_model_controls()
    if method == "Elo":
        pred = predict_elo(team, opponent, features, neutral)
    elif method == "Poisson xG":
        pred = predict_poisson(team, opponent, features)
    elif method == "Feature model":
        pred = predict_feature_model(team, opponent, features, neutral, weights)
    elif method == "Ensemble":
        pred = predict_ensemble(team, opponent, features, neutral, weights)
    else:
        base = predict_ensemble(team, opponent, features, neutral, weights)
        pred = {**base, "method": "Monte Carlo"}
    history_rates = calculate_matchup_history(team, opponent)
    historical_adjustment = (history_rates["weighted_win_rate_a"] - history_rates["weighted_win_rate_b"]) * 0.08
    pred["team_win"] = max(0.02, min(0.92, pred["team_win"] + historical_adjustment))
    pred["opponent_win"] = max(0.02, min(0.92, pred["opponent_win"] - historical_adjustment))
    total_prob = pred["team_win"] + pred["draw"] + pred["opponent_win"]
    pred["team_win"], pred["draw"], pred["opponent_win"] = pred["team_win"] / total_prob, pred["draw"] / total_prob, pred["opponent_win"] / total_prob
    render_probability_panel(pred, team_label, opponent_label)
    formation_a, formation_b = render_match_hud(team, opponent, players, features)

    left_row = features.loc[features["team"] == team].iloc[0]
    right_row = features.loc[features["team"] == opponent].iloc[0]
    m = st.columns(4)
    summary = squad_summary(players, team)
    m[0].markdown(metric_card("Squad value", summary["value"], team_label), unsafe_allow_html=True)
    m[1].markdown(metric_card("Average age", summary["age"], "selected squad"), unsafe_allow_html=True)
    m[2].markdown(metric_card("Elo rating", f"{left_row['elo_rating']:.0f}", "model feature"), unsafe_allow_html=True)
    m[3].markdown(metric_card("Starter injuries", summary["injuries"], "status != fit"), unsafe_allow_html=True)

    chart_a, chart_b = st.columns([0.48, 0.52], gap="large")
    with chart_a:
        st.subheader("Team comparison radar")
        st.plotly_chart(team_radar(left_row, right_row), use_container_width=True)
    with chart_b:
        st.subheader("Recent form")
        st.plotly_chart(recent_form_chart(matches, team), use_container_width=True)

    st.subheader("Top analytics")
    p1, p2 = st.columns(2)
    p1.plotly_chart(top_goals_per90(players), use_container_width=True)
    p2.plotly_chart(market_xg_scatter(players), use_container_width=True)
    reasons = matchup_reasons(team, opponent, features, players)
    r1, r2 = st.columns(2)
    with r1:
        st.subheader(f"Why {team_label} could win")
        for item in reasons["team_reasons"]:
            st.markdown(f"- {item}")
    with r2:
        st.subheader(f"Why {opponent_label} could win")
        for item in reasons["opponent_reasons"]:
            st.markdown(f"- {item}")
    st.info(f"Biggest tactical mismatch: {reasons['tactical_mismatch']} · Player matchup: {reasons['player_matchup']} · Bench impact delta: {reasons['bench_impact']}")
    hist_cols = st.columns(4)
    hist_cols[0].markdown(metric_card(f"{team_label} recent win rate", f"{history_rates['team_a_recent_win_rate']:.0%}", "last 10"), unsafe_allow_html=True)
    hist_cols[1].markdown(metric_card(f"{opponent_label} recent win rate", f"{history_rates['team_b_recent_win_rate']:.0%}", "last 10"), unsafe_allow_html=True)
    hist_cols[2].markdown(metric_card(f"{team_label} H2H win rate", f"{history_rates['team_a_h2h_win_rate']:.0%}", "direct matchup"), unsafe_allow_html=True)
    hist_cols[3].markdown(metric_card("Draw rate", f"{history_rates['draw_rate']:.0%}", "H2H/recent blend"), unsafe_allow_html=True)

    st.subheader("Formation vs opponent")
    form_table = formation_comparison(team, opponent, players, features)
    st.dataframe(
        form_table.assign(
            **{
                "Predicted win %": (form_table["Predicted win %"] * 100).round(1),
                "Confidence": (form_table["Confidence"] * 100).round(1),
            }
        ),
        hide_index=True,
        use_container_width=True,
    )
    selected_form_row = form_table.loc[form_table["Formation"].eq(formation_a)].iloc[0]
    st.caption(
        f"Changing {team_label} to {formation_a} sets projected xG at {selected_form_row['xG For']:.2f} "
        f"and defensive risk at {selected_form_row['Defensive risk']:.0f}. Historical mode: {history_rates['source_mode']}."
    )

    h2h_result = get_head_to_head_matches(team, opponent)
    with st.expander("Historical head-to-head matches and source status"):
        st.dataframe(h2h_result.data, hide_index=True, use_container_width=True)
        st.caption(f"Sources prepared: {', '.join(h2h_result.sources)} · {h2h_result.mode} · {h2h_result.timestamp} · {'; '.join(h2h_result.warnings)}")
    st.subheader("Prediction sources for this matchup")
    source_rows = [
        ["Recent results", "API-Football", "demo/cached", "Team fixtures and recent form"],
        ["Projected lineup", "Sportmonks/API-Football", "demo/cached", "Likely starters and injuries"],
        ["xG / xGA", "Understat or StatsBomb-derived", "demo/cached", "Poisson and feature model"],
        ["Market value", "Transfermarkt", "demo/cached", "Squad value and player value"],
        ["Event traits", "StatsBomb Open Data", "demo/cached", "Player style and pressure/pass proxies"],
        ["Per 90 table", "FBref-style normalized schema", "local", "Grouped player table"],
    ]
    st.dataframe(pd.DataFrame(source_rows, columns=["Metric", "Source", "Mode", "Used for"]), hide_index=True, use_container_width=True)

elif page == "Squad Builder":
    st.markdown('<div id="team-comparison" class="section-title"><div><h2>Teams</h2><p>Profile cards, squad value, tactical indicators, injuries and World Cup history.</p></div><span class="tag">24 teams</span></div>', unsafe_allow_html=True)
    top = ranked.head(12)
    card_cols = st.columns(4)
    for idx, (_, row) in enumerate(top.iterrows()):
        with card_cols[idx % 4]:
            render_team_mini(row)

    team_label = st.selectbox("Open team profile", list(labels.keys()), index=list(labels.keys()).index("Brasil") if "Brasil" in labels else 0)
    team = labels[team_label]
    profile = ranked.loc[ranked["team"] == team].iloc[0]
    team_players = players.loc[players["team"] == team].sort_values("overall", ascending=False)
    cards = st.columns(6)
    stats = squad_summary(players, team)
    cards[0].markdown(metric_card("FIFA rank", f"#{int(profile['fifa_rank'])}", f"{profile['fifa_points']:.0f} pts"), unsafe_allow_html=True)
    cards[1].markdown(metric_card("Squad value", stats["value"], "estimated"), unsafe_allow_html=True)
    cards[2].markdown(metric_card("Avg age", stats["age"], "squad"), unsafe_allow_html=True)
    cards[3].markdown(metric_card("xG / 90", f"{profile['xg_per_90']:.2f}", "recent/demo"), unsafe_allow_html=True)
    cards[4].markdown(metric_card("xGA / 90", f"{profile['xga_per_90']:.2f}", "recent/demo"), unsafe_allow_html=True)
    cards[5].markdown(metric_card("Injuries", stats["injuries"], "likely squad"), unsafe_allow_html=True)

    t1, t2 = st.columns([0.42, 0.58], gap="large")
    with t1:
        st.markdown(render_pitch(probable_lineup(players, team)), unsafe_allow_html=True)
    with t2:
        st.subheader("Squad value and overall")
        fig = px.scatter(team_players, x="market_value_m_eur", y="overall", size="projected_minutes", color="position", hover_name="player", labels={"market_value_m_eur": "Market value (€M)", "overall": "OVR"})
        st.plotly_chart(dark_layout(fig, 360), use_container_width=True)
        st.subheader("World Cup history")
        st.dataframe(history.loc[history["team"] == team].sort_values("year", ascending=False), hide_index=True, use_container_width=True)
        with st.expander("Injuries and availability"):
            st.dataframe(get_injuries(team), hide_index=True, use_container_width=True)

elif page == "Player Lab":
    filtered = render_player_table(players)
    st.subheader("Player card lab")
    chosen = st.selectbox("Select player", filtered.sort_values("overall", ascending=False)["player"].head(80).tolist())
    player = players.loc[players["player"] == chosen].iloc[0]
    pcard, pstats = st.columns([0.34, 0.66], gap="large")
    with pcard:
        st.markdown(render_ea_card(player), unsafe_allow_html=True)
    with pstats:
        cards = st.columns(4)
        cards[0].markdown(metric_card("Overall", str(int(player["overall"])), "own model"), unsafe_allow_html=True)
        cards[1].markdown(metric_card("Market value", money_m(player["market_value_m_eur"]), "estimated"), unsafe_allow_html=True)
        cards[2].markdown(metric_card("G+A / game", f"{player['goal_contribution_per_game']:.2f}", "recent"), unsafe_allow_html=True)
        cards[3].markdown(metric_card("Status", player["status"], player["status_detail"]), unsafe_allow_html=True)
        fig = px.bar(pd.DataFrame({"Attribute": ["PAC", "SHO", "PAS", "DRI", "DEF", "PHY"], "Value": [player["pac"], player["sho"], player["pas"], player["dri"], player["def"], player["phy"]]}), x="Attribute", y="Value", color="Value", color_continuous_scale=["#ff6b4a", "#f4d35e", "#00d084"])
        st.plotly_chart(dark_layout(fig, 340), use_container_width=True)
    render_player_explainability(players, chosen)

elif page == "Formation Lab":
    team_label = st.selectbox("Team", [team_to_label[t] for t in teams_with_players], index=0)
    team = labels[team_label]
    opponent_label = st.selectbox("Opponent", [team_to_label[t] for t in teams_with_players if t != team], index=1)
    opponent = labels[opponent_label]
    render_match_hud(team, opponent, players, features)
    render_formation_lab(team, opponent, players, features)

elif page == "Bracket Simulator":
    st.markdown('<div class="section-title"><div><h2>Bracket Simulator</h2><p>Knockout and Monte Carlo tournament probabilities.</p></div><span class="tag">Monte Carlo</span></div>', unsafe_allow_html=True)
    default = ranked.loc[ranked["team"].isin(teams_with_players)].head(16)["team"].tolist()
    selected_labels = st.multiselect("Select 16 teams", [team_to_label[t] for t in teams_with_players], default=[team_to_label[t] for t in default], max_selections=16)
    sims = st.slider("Simulation count", 500, 10000, 2500, step=500)
    if len(selected_labels) == 16:
        selected = [labels[label] for label in selected_labels]
        probs = simulate_knockout(selected, features, sims)
        st.plotly_chart(tournament_probability_chart(probs, team_table), use_container_width=True)
        st.dataframe(probs.merge(team_table[["team", "label"]], on="team", how="left")[["label", "final_probability", "tournament_win_probability"]], hide_index=True, use_container_width=True)
    else:
        st.warning("Choose exactly 16 teams.")

elif page == "Data Sources":
    st.markdown('<div class="section-title"><div><h2>Sources and Data</h2><p>API-ready source adapters with safe demo fallback and cache-friendly functions.</p></div><span class="tag">No-key safe</span></div>', unsafe_allow_html=True)
    render_sources_panel(sources)
    st.subheader("Prepared model inputs")
    st.write("Elo rating, FIFA ranking, form last 5/10, goals per 90, xG/xGA, squad value, average age, injuries, projected starter minutes, head-to-head placeholder, rest days placeholder and home/neutral/away.")

elif page == "Model Explainability":
    st.markdown('<div class="section-title"><div><h2>Model Explainability</h2><p>How each model works, which sources support each feature, and what is estimated.</p></div><span class="tag">Auditable</span></div>', unsafe_allow_html=True)
    st.subheader("Prediction methods")
    st.dataframe(
        pd.DataFrame(
            [
                ["Monte Carlo", "Repeated stochastic match/tournament simulation", "Elo, xG, feature probabilities", "Demo/cached if no APIs"],
                ["Elo", "Rating difference adjusted for neutral field and form", "FIFA ranking-derived Elo proxy", "Estimated until live Elo source added"],
                ["Poisson xG", "Scoreline matrix from expected goals", "Understat/StatsBomb xG, xGA", "Demo xG fallback"],
                ["Feature model", "Logistic-style weighted feature blend", "Elo, FIFA rank, market, injuries, form, xG", "Transparent weights"],
                ["Ensemble", "Average of Elo, Poisson and feature model", "All sources", "Shows model disagreement"],
            ],
            columns=["Model", "What it does", "Inputs", "Limitations"],
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.subheader("Source confidence")
    render_sources_panel(sources)

st.caption("Prototype mode: local demo data is used whenever API keys or cached responses are unavailable. Ratings and market values are project estimates, not official EA or Transfermarkt values.")
