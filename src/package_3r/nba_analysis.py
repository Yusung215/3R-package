"""Data loading and analysis functions for NBA player statistics."""

from inspect import signature

import pandas as pd

REQUIRED_COLUMNS = [
    "player_name",
    "team_abbreviation",
    "season",
    "age",
    "gp",
    "pts",
    "reb",
    "ast",
    "ts_pct",
]

TEXT_COLUMNS = [
    "player_name",
    "team_abbreviation",
    "season",
]

NUMERIC_COLUMNS = [
    "age",
    "gp",
    "pts",
    "reb",
    "ast",
    "ts_pct",
]


def load_nba_data(source):
    """Load NBA player statistics from a CSV path or file object."""
    try:
        data = pd.read_csv(source)
    except pd.errors.EmptyDataError as error:
        raise ValueError("The CSV file is empty.") from error
    except (pd.errors.ParserError, UnicodeDecodeError) as error:
        raise ValueError("The CSV file cannot be parsed.") from error

    if data.empty:
        raise ValueError("The CSV file contains no data.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")

    return data


def _validate_text_columns(data):
    """Validate text columns and season format."""
    for column in TEXT_COLUMNS:
        valid = data[column].map(
            lambda value: isinstance(value, str) and bool(value.strip())
        )

        if not valid.all():
            raise ValueError(f"{column} must contain non-empty text.")

        data[column] = data[column].str.strip()

    seasons = data["season"]

    if not seasons.str.fullmatch(r"[0-9]{4}-[0-9]{2}").all():
        raise ValueError("Invalid season format. Use YYYY-YY.")

    start_year = seasons.str[:4].astype(int)
    end_year = seasons.str[-2:].astype(int)

    if not ((start_year + 1) % 100 == end_year).all():
        raise ValueError("Invalid season years. Use consecutive years.")


def _validate_numeric_columns(data):
    """Validate numeric values and their acceptable ranges."""
    for column in NUMERIC_COLUMNS:
        values = pd.to_numeric(data[column].astype("string"), errors="coerce")

        if values.isna().any() or values.isin([float("inf"), float("-inf")]).any():
            raise ValueError(f"{column} must contain finite numbers.")

        data[column] = values

    if (data["age"] <= 0).any():
        raise ValueError("age must be positive.")

    if ((data["gp"] <= 0) | (data["gp"] % 1 != 0)).any():
        raise ValueError("gp must be a positive integer.")

    for column in ["pts", "reb", "ast", "ts_pct"]:
        if (data[column] < 0).any():
            raise ValueError(f"{column} must be non-negative.")


def validate_nba_data(data):
    """Validate NBA data and return a cleaned copy."""
    if data.empty:
        raise ValueError("The CSV file contains no data.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")

    validated = data.copy()

    _validate_text_columns(validated)
    _validate_numeric_columns(validated)

    if validated.duplicated(subset=REQUIRED_COLUMNS).any():
        raise ValueError("Duplicate NBA records are not allowed.")

    return validated


def get_season_overview(data, season):
    """Calculate summary statistics for a selected NBA season."""
    season_data = data.loc[data["season"] == season]

    if season_data.empty:
        raise ValueError(f"Season not found: {season}")

    return {
        "season": season,
        "player_records": int(len(season_data)),
        "team_count": int(season_data["team_abbreviation"].nunique()),
        "average_age": float(season_data["age"].mean()),
        "average_pts": float(season_data["pts"].mean()),
        "average_reb": float(season_data["reb"].mean()),
        "average_ast": float(season_data["ast"].mean()),
    }


RANKING_METRICS = ("pts", "reb", "ast", "ts_pct")


def get_player_rankings(data, season, metric="pts", min_games=30, top_n=10):
    """Rank NBA players by a selected performance metric."""
    if metric not in RANKING_METRICS:
        raise ValueError(f"Invalid ranking metric: {metric}")

    if not isinstance(min_games, int) or isinstance(min_games, bool) or min_games <= 0:
        raise ValueError("min_games must be a positive integer.")

    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n <= 0:
        raise ValueError("top_n must be a positive integer.")

    season_data = data.loc[data["season"] == season]

    if season_data.empty:
        raise ValueError(f"Season not found: {season}")

    eligible_players = season_data.loc[season_data["gp"] >= min_games]

    ranked_players = eligible_players.sort_values(
        by=[metric, "player_name", "team_abbreviation", "age"],
        ascending=[False, True, True, True],
    )

    return ranked_players[REQUIRED_COLUMNS].head(top_n).to_dict(orient="records")


def compare_players(data, season, player_a, player_b):
    """Compare two NBA players in a selected season."""
    if player_a == player_b:
        raise ValueError("Please select two different players.")

    season_data = data.loc[data["season"] == season]

    if season_data.empty:
        raise ValueError(f"Season not found: {season}")

    result = []

    for player in (player_a, player_b):
        player_data = season_data.loc[season_data["player_name"] == player]

        if player_data.empty:
            raise ValueError(f"Player not found in {season}: {player}")

        if len(player_data) > 1:
            raise ValueError(f"Ambiguous player name in {season}: {player}")

        record = player_data[REQUIRED_COLUMNS].to_dict(orient="records")[0]

        result.append(record)

    return result


def get_career_trends(data, player_name):
    """Return a player's season-by-season career statistics."""
    player_data = data.loc[data["player_name"] == player_name]

    if player_data.empty:
        raise ValueError(f"Player not found: {player_name}")

    if player_data["season"].duplicated().any():
        raise ValueError(f"Ambiguous player name: {player_name}")

    career_data = player_data.sort_values(by="season", ascending=True)

    return career_data[REQUIRED_COLUMNS].to_dict(orient="records")


def get_dataset_catalog(data):
    """Return available seasons and player names for the dashboard."""
    players_by_season = {
        season: sorted(group["player_name"].unique().tolist())
        for season, group in data.groupby("season", sort=True)
    }

    return {
        "seasons": sorted(data["season"].unique().tolist()),
        "players_by_season": players_by_season,
        "player_names": sorted(data["player_name"].unique().tolist()),
    }


def analyze_nba_data(source, analysis="overview", **options):
    """Load, validate, and analyze NBA data through a single entry point."""
    handlers = {
        "overview": get_season_overview,
        "rankings": get_player_rankings,
        "comparison": compare_players,
        "career": get_career_trends,
        "catalog": get_dataset_catalog,
    }

    if analysis not in handlers:
        raise ValueError(f"Invalid analysis type: {analysis}")

    data = validate_nba_data(load_nba_data(source))

    if analysis in ("overview", "rankings", "comparison"):
        options.setdefault("season", data["season"].max())

    handler = handlers[analysis]

    try:
        signature(handler).bind(data, **options)
    except TypeError as error:
        raise ValueError(f"Invalid options for {analysis}: {error}") from error

    return handler(data, **options)
