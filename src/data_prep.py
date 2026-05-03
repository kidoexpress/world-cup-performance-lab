from __future__ import annotations

import pandas as pd


RESULT_TO_POINTS = {"loss": 0, "draw": 1, "win": 3}


def load_team_matches(path: str = "data/team_matches.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    df["result_points"] = df["result"].map(RESULT_TO_POINTS)
    df["rank_gap"] = df["opponent_rank"] - df["fifa_rank"]
    df["goal_diff"] = df["goals_for"] - df["goals_against"]
    df["xg_diff"] = df["xg"] - df["opponent_xg"]
    df["shot_efficiency"] = df["goals_for"] / df["shots_on_target"].clip(lower=1)
    return df


def latest_team_features(matches: pd.DataFrame, window: int = 4) -> pd.DataFrame:
    numeric_cols = [
        "fifa_rank",
        "opponent_rank",
        "neutral_site",
        "goals_for",
        "goals_against",
        "shots_on_target",
        "possession_pct",
        "passes_completed_pct",
        "xg",
        "opponent_xg",
        "rank_gap",
        "goal_diff",
        "xg_diff",
        "shot_efficiency",
        "result_points",
    ]
    recent = (
        matches.sort_values("date")
        .groupby("team", group_keys=False)
        .tail(window)
        .groupby("team")[numeric_cols]
        .mean()
        .reset_index()
    )
    return recent


def load_player_form(path: str = "data/player_form.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    media = pd.read_csv("data/player_media.csv")
    df = df.merge(media, on="player", how="left")
    df["photo_url"] = df["photo_url"].fillna("")
    status_multiplier = {
        "Fit": 1.0,
        "Managing load": 0.86,
        "Doubtful": 0.62,
        "Out": 0.0,
    }
    df["availability_multiplier"] = df["status"].map(status_multiplier).fillna(0.75)
    attacking = df["goals_last_5"] * 4 + df["assists_last_5"] * 3 + df["shots_last_5"] * 0.4
    creative = df["key_passes_last_5"] * 0.8
    defensive = (df["tackles_last_5"] + df["interceptions_last_5"]) * 0.35
    rating = df["rating_last_5"] * 5
    availability = (
        df["fitness_score"] * 0.15
        + df["club_starter"] * 4
        + df["projected_minutes"] * 0.08
        + df["starting_priority"] * 0.05
    )
    df["raw_form_score"] = attacking + creative + defensive + rating + availability
    df["form_score"] = (df["raw_form_score"] * df["availability_multiplier"]).round(1)
    df["per_90_impact"] = (
        (df["goals_last_5"] + df["assists_last_5"] + df["key_passes_last_5"] * 0.2)
        / (df["minutes_last_5"].clip(lower=90) / 90)
    ).round(2)
    df["goal_contribution_per_game"] = (
        (df["goals_last_5"] + df["assists_last_5"]) / df["matches_last_5"].clip(lower=1)
    ).round(2)
    df["defensive_actions_per_game"] = (
        (df["tackles_last_5"] + df["interceptions_last_5"]) / df["matches_last_5"].clip(lower=1)
    ).round(2)
    df["clean_sheets_est"] = (
        ((df["position"].isin(["GK", "DF"])) * (df["fitness_score"] / 100) * df["matches_last_5"] * 0.45)
    ).round(0).astype(int)
    df = add_player_overall_features(df)
    return df


def add_player_overall_features(df: pd.DataFrame) -> pd.DataFrame:
    position_base = df["position"].map({"GK": 58, "DF": 62, "MF": 64, "FW": 66}).fillna(62)
    age_curve = (100 - (df["age"] - 27).abs() * 3.1).clip(lower=62, upper=100)
    role_attack = (df["goals_last_5"] * 7 + df["assists_last_5"] * 5 + df["shots_last_5"] * 1.1).clip(0, 100)
    role_creation = (df["assists_last_5"] * 6 + df["key_passes_last_5"] * 2.6 + df["rating_last_5"] * 5).clip(0, 100)
    role_defense = ((df["tackles_last_5"] + df["interceptions_last_5"]) * 2.1 + df["clean_sheets_est"] * 7).clip(0, 100)

    df["market_value_m_eur"] = (
        (df["rating_last_5"] - 5.8).clip(lower=0) * 32
        + df["starting_priority"] * 0.32
        + df["projected_minutes"] * 0.35
        + age_curve * 0.28
        + role_attack * 0.18
    ).round(1)
    df.loc[df["player"].isin(["Kylian Mbappe", "Jude Bellingham", "Erling Haaland", "Lamine Yamal", "Vinicius Jr"]), "market_value_m_eur"] += 55
    df.loc[df["age"] >= 34, "market_value_m_eur"] *= 0.52
    df["market_value_m_eur"] = df["market_value_m_eur"].clip(lower=4, upper=210).round(1)

    df["club_goals_season"] = (df["goals_last_5"] * 4.6 + df["rating_last_5"] * 0.8).round(0).astype(int)
    df["club_assists_season"] = (df["assists_last_5"] * 4.2 + df["key_passes_last_5"] * 0.35).round(0).astype(int)
    df["club_minutes_season"] = (df["projected_minutes"] * 26 + df["club_starter"] * 280).round(0).astype(int)
    df["national_caps_est"] = (
        df["age"] * 1.7 + df["starting_priority"] * 0.42 + df["rating_last_5"] * 2.2
    ).round(0).astype(int)
    df["national_goals_est"] = (
        df["national_caps_est"]
        * df["position"].map({"GK": 0.0, "DF": 0.025, "MF": 0.09, "FW": 0.28}).fillna(0.08)
        * (df["rating_last_5"] / 7.2)
    ).round(0).astype(int)

    df["pac"] = (
        58
        + df["position"].map({"GK": -8, "DF": 7, "MF": 8, "FW": 15}).fillna(6)
        + (df["projected_minutes"] - 55) * 0.15
        + (100 - df["age"]) * 0.12
    ).clip(35, 97).round(0).astype(int)
    df["sho"] = (44 + role_attack * 0.42 + df["position"].map({"FW": 18, "MF": 8, "DF": -8, "GK": -28}).fillna(0)).clip(20, 98).round(0).astype(int)
    df["pas"] = (48 + role_creation * 0.45 + df["position"].map({"MF": 12, "FW": 5, "DF": 4, "GK": -5}).fillna(0)).clip(30, 98).round(0).astype(int)
    df["dri"] = (52 + df["rating_last_5"] * 5 + df["per_90_impact"] * 4 + df["position"].map({"FW": 7, "MF": 5, "DF": -2, "GK": -12}).fillna(0)).clip(28, 98).round(0).astype(int)
    df["def"] = (38 + role_defense * 0.5 + df["position"].map({"DF": 20, "MF": 10, "FW": -8, "GK": 2}).fillna(0)).clip(20, 96).round(0).astype(int)
    df["phy"] = (52 + df["fitness_score"] * 0.28 + df["projected_minutes"] * 0.12 + df["position"].map({"DF": 8, "MF": 5, "FW": 4, "GK": 2}).fillna(0)).clip(35, 96).round(0).astype(int)
    df["overall"] = (
        15
        + df["rating_last_5"] * 5.8
        + df["form_score"] * 0.10
        + df["starting_priority"] * 0.05
        + df["fitness_score"] * 0.05
        + df["market_value_m_eur"].clip(0, 180) * 0.03
        + position_base * 0.08
    ).clip(58, 94).round(0).astype(int)
    return df


def team_player_features(players: pd.DataFrame) -> pd.DataFrame:
    return (
        players.groupby("team")
        .agg(
            squad_form_score=("form_score", "mean"),
            projected_minutes=("projected_minutes", "mean"),
            fitness_score=("fitness_score", "mean"),
            rating_last_5=("rating_last_5", "mean"),
            availability=("availability_multiplier", "mean"),
            attacking_output=("goals_last_5", "sum"),
            creative_output=("assists_last_5", "sum"),
        )
        .reset_index()
    )


def probable_lineup(players: pd.DataFrame, team: str) -> pd.DataFrame:
    team_players = players.loc[players["team"] == team].copy()
    team_players["lineup_score"] = (
        team_players["form_score"] * 0.48
        + team_players["rating_last_5"] * 6
        + team_players["starting_priority"] * 0.28
        + team_players["projected_minutes"] * 0.16
    )

    pieces = [
        team_players.loc[team_players["position"] == "GK"].nlargest(1, "lineup_score"),
        team_players.loc[team_players["position"] == "DF"].nlargest(4, "lineup_score"),
        team_players.loc[team_players["position"] == "MF"].nlargest(3, "lineup_score"),
        team_players.loc[team_players["position"] == "FW"].nlargest(3, "lineup_score"),
    ]
    lineup = pd.concat(pieces).copy()
    lineup["xi"] = True
    return lineup.sort_values(["position", "lineup_score"], ascending=[True, False])


def team_average_card(team_form: pd.DataFrame, team: str) -> dict:
    row = team_form.loc[team_form["team"] == team].iloc[0]
    return {
        "goals_for": row["goals_for"],
        "goals_against": row["goals_against"],
        "xg": row["xg"],
        "possession_pct": row["possession_pct"],
        "rating_last_5": row["rating_last_5"],
        "squad_form_score": row["squad_form_score"],
        "fitness_score": row["fitness_score"],
        "availability": row["availability"],
    }


def load_team_profiles(path: str = "data/team_profiles.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def load_world_cup_history(path: str = "data/world_cup_history.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def load_data_sources(path: str = "data/data_sources.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def team_history_features(history: pd.DataFrame) -> pd.DataFrame:
    weighted_stage = {
        "Champion": 100,
        "Runners-up": 92,
        "Third place": 86,
        "Fourth place": 82,
        "Quarter-finals": 74,
        "Round of 16": 62,
        "Group stage": 45,
        "Did not qualify": 25,
    }
    df = history.copy()
    df["stage_score"] = df["stage"].map(weighted_stage).fillna(50)
    return (
        df.groupby("team")
        .agg(
            wc_history_score=("stage_score", "mean"),
            wc_goals_per_game=("goals_for", lambda s: s.sum() / df.loc[s.index, ["wins", "draws", "losses"]].sum(axis=1).sum()),
            wc_points_total=("points", "sum"),
        )
        .reset_index()
    )
