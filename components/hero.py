from __future__ import annotations

import streamlit as st

from components.prediction_panel import metric_card


def render_hero(team_count: int, simulated_matches: int, source_count: int, confidence: float) -> None:
    st.markdown(
        f"""
        <section class="hero">
          <div class="hero-grid">
            <div>
              <div class="eyebrow">Football analytics dashboard</div>
              <h1>World Cup Performance Lab</h1>
              <p>Predict matches, compare squads, simulate brackets, and study player performance.</p>
              <div class="hero-actions">
                <a class="cta" href="#outcome-prediction">Run Simulation</a>
                <a class="cta secondary" href="#team-comparison">Compare Teams</a>
              </div>
              <div class="metric-grid">
                {metric_card("Teams analyzed", str(team_count), "profiles + squads")}
                {metric_card("Matches simulated", f"{simulated_matches:,}", "Monte Carlo-ready")}
                {metric_card("Data sources", str(source_count), "API adapters")}
                {metric_card("Model confidence", f"{confidence:.0%}", "demo calibration")}
              </div>
            </div>
            <div class="preview-card">
              <div class="eyebrow">Bracket preview</div>
              <div class="preview-row"><span>Final probability leader</span><strong>France</strong></div>
              <div class="preview-bar"><span style="width:72%"></span></div>
              <div class="preview-row"><span>Top player OVR</span><strong>94</strong></div>
              <div class="preview-row"><span>Data mode</span><strong>Demo/API-ready</strong></div>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
