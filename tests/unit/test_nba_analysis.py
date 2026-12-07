"""Unit tests for NBA data loading."""

from io import StringIO

import pytest

from package_3r.nba_analysis import (
    analyze_nba_data,
    compare_players,
    get_career_trends,
    get_dataset_catalog,
    get_player_rankings,
    get_season_overview,
    load_nba_data,
    validate_nba_data,
)

VALID_CSV = (
    "player_name,team_abbreviation,season,age,gp,pts,reb,ast,ts_pct\n"
    "Player A,TST,2022-23,25,60,20.0,5.0,4.0,0.60\n"
    "Player B,TST,2022-23,28,70,25.0,8.0,6.0,0.65\n"
)


def test_load_nba_data_valid():
    """Test loading a valid NBA CSV."""
    data = load_nba_data(StringIO(VALID_CSV))

    assert data.shape == (2, 9)
    assert data["player_name"].tolist() == ["Player A", "Player B"]
    assert data["pts"].tolist() == [20.0, 25.0]


def test_load_nba_data_empty():
    """Test that an empty CSV is rejected."""
    with pytest.raises(ValueError, match="The CSV file is empty"):
        load_nba_data(StringIO(""))


def test_load_nba_data_missing_columns():
    """Test that missing required columns are rejected."""
    invalid_csv = VALID_CSV.replace(",pts,", ",points,", 1)

    with pytest.raises(ValueError, match="Missing required columns: pts"):
        load_nba_data(StringIO(invalid_csv))


def test_load_nba_data_header_only():
    """Test that a CSV with headers but no records is rejected."""
    header = VALID_CSV.splitlines()[0]

    with pytest.raises(ValueError, match="contains no data"):
        load_nba_data(StringIO(header))


def test_load_nba_data_invalid_csv():
    """Test that a malformed CSV is rejected."""
    invalid_csv = 'player_name,pts\n"Player A,20'

    with pytest.raises(ValueError, match="The CSV file cannot be parsed"):
        load_nba_data(StringIO(invalid_csv))


def test_validate_nba_data_valid():
    """Test validation of a valid NBA dataset."""
    data = load_nba_data(StringIO(VALID_CSV))
    validated = validate_nba_data(data)

    assert validated.shape == (2, 9)
    assert validated["pts"].tolist() == [20.0, 25.0]
    assert validated is not data


@pytest.mark.parametrize(
    "column,value,error_message",
    [
        ("player_name", "", "player_name must contain non-empty text"),
        ("team_abbreviation", " ", "team_abbreviation must contain non-empty text"),
        ("season", "2022/23", "Invalid season format"),
        ("season", "2022-24", "Invalid season years"),
        ("age", 0, "age must be positive"),
        ("gp", 0, "gp must be a positive integer"),
        ("gp", 20.5, "gp must be a positive integer"),
        ("pts", -10, "pts must be non-negative"),
        ("reb", -1, "reb must be non-negative"),
        ("ast", -1, "ast must be non-negative"),
        ("ts_pct", -0.5, "ts_pct must be non-negative"),
        ("pts", "abc", "pts must contain finite numbers"),
        ("age", None, "age must contain finite numbers"),
        ("ts_pct", float("inf"), "ts_pct must contain finite numbers"),
    ],
)
def test_validate_nba_data_invalid(column, value, error_message):
    """Test that invalid NBA values are rejected."""
    data = load_nba_data(StringIO(VALID_CSV))
    data[column] = value

    with pytest.raises(ValueError, match=error_message):
        validate_nba_data(data)


def test_validate_nba_data_special_values():
    """Test valid values beyond common NBA statistics limits."""
    data = load_nba_data(StringIO(VALID_CSV))

    data["gp"] = 85
    data["ts_pct"] = 1.5
    data["season"] = "1999-00"

    validated = validate_nba_data(data)

    assert validated["gp"].max() == 85
    assert validated["ts_pct"].max() == pytest.approx(1.5)


def test_validate_nba_data_duplicates():
    """Test that duplicate analysis records are rejected."""
    data = load_nba_data(StringIO(VALID_CSV))
    data.loc[1] = data.loc[0]

    with pytest.raises(ValueError, match="Duplicate NBA records"):
        validate_nba_data(data)


def test_validate_nba_data_missing_columns():
    """Test validation when a required column is missing."""
    data = load_nba_data(StringIO(VALID_CSV))
    data = data.drop(columns=["pts"])

    with pytest.raises(ValueError, match="Missing required columns: pts"):
        validate_nba_data(data)


def test_validate_nba_data_empty():
    """Test validation of an empty dataframe."""
    data = load_nba_data(StringIO(VALID_CSV))

    with pytest.raises(ValueError, match="contains no data"):
        validate_nba_data(data.iloc[:0])


def test_get_season_overview():
    """Test summary statistics for a selected season."""
    csv = VALID_CSV + ("Player C,ABC,2021-22,30,50,40.0,10.0,8.0,0.70\n")

    data = validate_nba_data(load_nba_data(StringIO(csv)))
    result = get_season_overview(data, "2022-23")

    assert result["season"] == "2022-23"
    assert result["player_records"] == 2
    assert result["team_count"] == 1
    assert result["average_age"] == pytest.approx(26.5)
    assert result["average_pts"] == pytest.approx(22.5)
    assert result["average_reb"] == pytest.approx(6.5)
    assert result["average_ast"] == pytest.approx(5.0)


def test_get_season_overview_invalid_season():
    """Test that an unavailable season is rejected."""
    data = validate_nba_data(load_nba_data(StringIO(VALID_CSV)))

    with pytest.raises(ValueError, match="Season not found"):
        get_season_overview(data, "1900-01")


RANKING_CSV = VALID_CSV + (
    "Player C,ABC,2022-23,27,65,20.0,10.0,9.0,0.72\n"
    "Player D,ABC,2022-23,24,10,35.0,12.0,10.0,0.80\n"
    "Player E,ABC,2021-22,30,70,40.0,15.0,12.0,0.85\n"
)


@pytest.mark.parametrize(
    "metric,expected_players",
    [
        ("pts", ["Player B", "Player A", "Player C"]),
        ("reb", ["Player C", "Player B", "Player A"]),
        ("ast", ["Player C", "Player B", "Player A"]),
        ("ts_pct", ["Player C", "Player B", "Player A"]),
    ],
)
def test_get_player_rankings(metric, expected_players):
    """Test rankings for each supported performance metric."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    result = get_player_rankings(
        data,
        season="2022-23",
        metric=metric,
        min_games=30,
        top_n=3,
    )

    assert [row["player_name"] for row in result] == expected_players


def test_get_player_rankings_top_n():
    """Test the ranking limit and minimum games filter."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    result = get_player_rankings(data, "2022-23", min_games=1, top_n=1)

    assert len(result) == 1
    assert result[0]["player_name"] == "Player D"
    assert result[0]["pts"] == pytest.approx(35.0)


def test_get_player_rankings_empty():
    """Test when no players meet the minimum games requirement."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    result = get_player_rankings(data, "2022-23", min_games=100)

    assert result == []


def test_get_player_rankings_invalid_season():
    """Test rankings for an unavailable season."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    with pytest.raises(ValueError, match="Season not found"):
        get_player_rankings(data, "1900-01")


@pytest.mark.parametrize(
    "options,error_message",
    [
        ({"metric": "age"}, "Invalid ranking metric"),
        ({"min_games": 0}, "min_games must be a positive integer"),
        ({"min_games": 1.5}, "min_games must be a positive integer"),
        ({"top_n": 0}, "top_n must be a positive integer"),
        ({"top_n": True}, "top_n must be a positive integer"),
    ],
)
def test_get_player_rankings_invalid_options(options, error_message):
    """Test invalid ranking parameters."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    with pytest.raises(ValueError, match=error_message):
        get_player_rankings(data, "2022-23", **options)


def test_compare_players():
    """Test comparison results and player order."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    result = compare_players(data, "2022-23", "Player B", "Player A")

    assert len(result) == 2
    assert result[0]["player_name"] == "Player B"
    assert result[1]["player_name"] == "Player A"
    assert result[0]["pts"] == pytest.approx(25.0)
    assert result[1]["pts"] == pytest.approx(20.0)
    assert result[0]["reb"] == pytest.approx(8.0)
    assert result[1]["reb"] == pytest.approx(5.0)


def test_compare_players_same_player():
    """Test that comparing the same player is rejected."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    with pytest.raises(ValueError, match="two different players"):
        compare_players(data, "2022-23", "Player A", "Player A")


def test_compare_players_invalid_season():
    """Test comparison for an unavailable season."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    with pytest.raises(ValueError, match="Season not found"):
        compare_players(data, "1900-01", "Player A", "Player B")


def test_compare_players_not_found():
    """Test comparison when a player is absent from the season."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    with pytest.raises(ValueError, match="Player not found"):
        compare_players(data, "2022-23", "Player A", "Player E")


def test_compare_players_ambiguous_name():
    """Test that ambiguous player names are rejected."""
    csv = RANKING_CSV + ("Player A,XYZ,2022-23,30,50,12.0,3.0,2.0,0.50\n")

    data = validate_nba_data(load_nba_data(StringIO(csv)))

    with pytest.raises(ValueError, match="Ambiguous player name"):
        compare_players(data, "2022-23", "Player A", "Player B")


def test_get_career_trends():
    """Test career statistics and chronological order."""
    csv = VALID_CSV + (
        "Player A,ABC,2019-20,22,50,15.0,4.0,3.0,0.55\n"
        "Player A,TST,2021-22,24,65,18.0,5.0,4.0,0.58\n"
    )

    data = validate_nba_data(load_nba_data(StringIO(csv)))
    result = get_career_trends(data, "Player A")

    assert len(result) == 3

    assert [row["season"] for row in result] == [
        "2019-20",
        "2021-22",
        "2022-23",
    ]

    assert [row["pts"] for row in result] == pytest.approx([15.0, 18.0, 20.0])

    assert [row["team_abbreviation"] for row in result] == [
        "ABC",
        "TST",
        "TST",
    ]


def test_get_career_trends_single_season():
    """Test a player with only one recorded season."""
    data = validate_nba_data(load_nba_data(StringIO(VALID_CSV)))

    result = get_career_trends(data, "Player B")

    assert len(result) == 1
    assert result[0]["season"] == "2022-23"
    assert result[0]["pts"] == pytest.approx(25.0)


def test_get_career_trends_not_found():
    """Test career trends for an unavailable player."""
    data = validate_nba_data(load_nba_data(StringIO(VALID_CSV)))

    with pytest.raises(ValueError, match="Player not found"):
        get_career_trends(data, "Unknown Player")


def test_get_career_trends_ambiguous_name():
    """Test that ambiguous player names are rejected."""
    csv = VALID_CSV + ("Player A,XYZ,2022-23,30,50,12.0,3.0,2.0,0.50\n")

    data = validate_nba_data(load_nba_data(StringIO(csv)))

    with pytest.raises(ValueError, match="Ambiguous player name"):
        get_career_trends(data, "Player A")


def test_get_dataset_catalog():
    """Test available seasons and player names."""
    data = validate_nba_data(load_nba_data(StringIO(RANKING_CSV)))

    result = get_dataset_catalog(data)

    assert result["seasons"] == [
        "2021-22",
        "2022-23",
    ]

    assert result["players_by_season"]["2021-22"] == ["Player E"]

    assert result["players_by_season"]["2022-23"] == [
        "Player A",
        "Player B",
        "Player C",
        "Player D",
    ]

    assert len(result["player_names"]) == 5


def test_analyze_nba_data_default():
    """Test default analysis and automatic season selection."""
    result = analyze_nba_data(StringIO(RANKING_CSV))

    assert result["season"] == "2022-23"
    assert result["player_records"] == 4
    assert result["average_pts"] == pytest.approx(25.0)


def test_analyze_nba_data_selected_season():
    """Test an explicitly selected season."""
    result = analyze_nba_data(
        StringIO(RANKING_CSV),
        analysis="overview",
        season="2021-22",
    )

    assert result["player_records"] == 1
    assert result["average_pts"] == pytest.approx(40.0)


def test_analyze_nba_data_rankings():
    """Test rankings through the common analysis entry point."""
    result = analyze_nba_data(
        StringIO(RANKING_CSV),
        analysis="rankings",
        metric="pts",
        top_n=1,
    )

    assert len(result) == 1
    assert result[0]["player_name"] == "Player B"


def test_analyze_nba_data_comparison():
    """Test player comparison through the common entry point."""
    result = analyze_nba_data(
        StringIO(VALID_CSV),
        analysis="comparison",
        player_a="Player A",
        player_b="Player B",
    )

    assert len(result) == 2
    assert result[0]["pts"] == pytest.approx(20.0)
    assert result[1]["pts"] == pytest.approx(25.0)


def test_analyze_nba_data_career():
    """Test career analysis through the common entry point."""
    result = analyze_nba_data(
        StringIO(VALID_CSV),
        analysis="career",
        player_name="Player A",
    )

    assert len(result) == 1
    assert result[0]["season"] == "2022-23"


def test_analyze_nba_data_catalog():
    """Test catalog through the common entry point."""
    result = analyze_nba_data(
        StringIO(VALID_CSV),
        analysis="catalog",
    )

    assert result["seasons"] == ["2022-23"]
    assert result["player_names"] == [
        "Player A",
        "Player B",
    ]


def test_analyze_nba_data_invalid_analysis():
    """Test that unsupported analysis types are rejected."""
    with pytest.raises(ValueError, match="Invalid analysis type"):
        analyze_nba_data(
            StringIO(VALID_CSV),
            analysis="unknown",
        )


def test_analyze_nba_data_invalid_options():
    """Test that missing analysis parameters are rejected."""
    with pytest.raises(ValueError, match="Invalid options"):
        analyze_nba_data(
            StringIO(VALID_CSV),
            analysis="career",
        )


def test_analyze_nba_data_invalid_csv():
    """Test that invalid CSV data cannot bypass validation."""
    invalid_csv = VALID_CSV.replace(",20.0,", ",-20.0,", 1)

    with pytest.raises(ValueError, match="pts must be non-negative"):
        analyze_nba_data(StringIO(invalid_csv))
