from __future__ import annotations

from collections import Counter

import numpy as np
import pandas as pd

from models.match_predictor import predict_match


def simulate_knockout(teams: list[str], features: pd.DataFrame, n_simulations: int = 1000) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    wins = Counter()
    finals = Counter()
    for _ in range(n_simulations):
        current = teams[:]
        while len(current) > 1:
            winners = []
            for i in range(0, len(current), 2):
                pred = predict_match(current[i], current[i + 1], features)
                probs = [pred["team_win"], pred["draw"], pred["opponent_win"]]
                outcome = rng.choice(["a", "draw", "b"], p=np.array(probs) / sum(probs))
                if outcome == "draw":
                    outcome = rng.choice(["a", "b"])
                winners.append(current[i] if outcome == "a" else current[i + 1])
            if len(winners) == 2:
                finals.update(winners)
            current = winners
        wins.update(current)
    return pd.DataFrame(
        {
            "team": list(set(wins) | set(finals)),
            "tournament_win_probability": [wins[t] / n_simulations for t in set(wins) | set(finals)],
            "final_probability": [finals[t] / n_simulations for t in set(wins) | set(finals)],
        }
    ).sort_values("tournament_win_probability", ascending=False)
