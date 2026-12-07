"""Integration tests for the NBA FastAPI interface."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from package_3r.api import app
from package_3r.nba_analysis import analyze_nba_data

client = TestClient(app)

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data" / "sample_nba.csv"


def upload_sample(params=None):
    """Upload the committed sample CSV to the API."""
    with SAMPLE_CSV.open("rb") as file:
        return client.post(
            "/predict",
            params=params,
            files={
                "file": (
                    "sample_nba.csv",
                    file,
                    "text/csv",
                )
            },
        )


def test_health():
    """Test the backend health endpoint."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_overview():
    """Test the complete CSV-to-JSON API workflow."""
    response = upload_sample()

    assert response.status_code == 200

    result = response.json()

    assert result["season"] == "2022-23"
    assert result["player_records"] == 4
    assert result["team_count"] == 2
    assert result["average_age"] == pytest.approx(26.0)
    assert result["average_pts"] == pytest.approx(25.0)
    assert result["average_reb"] == pytest.approx(8.75)
    assert result["average_ast"] == pytest.approx(7.25)


@pytest.mark.parametrize(
    "options",
    [
        {
            "analysis": "rankings",
            "metric": "pts",
            "top_n": 2,
        },
        {
            "analysis": "comparison",
            "player_a": "Player A",
            "player_b": "Player B",
        },
        {
            "analysis": "career",
            "player_name": "Player A",
        },
        {
            "analysis": "catalog",
        },
    ],
)
def test_predict_analysis_modes(options):
    """Test that API and package analysis results agree."""
    response = upload_sample(options)

    assert response.status_code == 200

    expected = analyze_nba_data(SAMPLE_CSV, **options)

    assert response.json() == expected


@pytest.mark.parametrize(
    "old,new,error_message",
    [
        (
            ",pts,",
            ",points,",
            "Missing required columns: pts",
        ),
        (
            ",20.0,",
            ",-20.0,",
            "pts must be non-negative",
        ),
        (
            ",20.0,",
            ",abc,",
            "pts must contain finite numbers",
        ),
    ],
)
def test_predict_invalid_csv(old, new, error_message):
    """Test rejection of invalid CSV data."""
    content = SAMPLE_CSV.read_text(encoding="utf-8")
    content = content.replace(old, new, 1)

    response = client.post(
        "/predict",
        files={
            "file": (
                "invalid.csv",
                content.encode("utf-8"),
                "text/csv",
            )
        },
    )

    assert response.status_code == 422
    assert error_message in response.json()["detail"]


@pytest.mark.parametrize(
    "options,error_message",
    [
        (
            {"analysis": "unknown"},
            "Invalid analysis type",
        ),
        (
            {"analysis": "career"},
            "Invalid options",
        ),
    ],
)
def test_predict_invalid_options(options, error_message):
    """Test invalid analysis options."""
    response = upload_sample(options)

    assert response.status_code == 422
    assert error_message in response.json()["detail"]


def test_predict_missing_file():
    """Test requests without an uploaded CSV."""
    response = client.post("/predict")

    assert response.status_code == 422


def test_predict_invalid_query_type():
    """Test automatic validation of query parameter types."""
    response = upload_sample({"top_n": "abc"})

    assert response.status_code == 422


@pytest.mark.parametrize(
    "options, field, error_type",
    [
        (
            {"analysis": "rankings", "metric": "pts", "top_nn": 5},
            "top_nn",
            "extra_forbidden",
        ),
        (
            {"analysis": "rankings", "metric": "pts", "min_games": "abc"},
            "min_games",
            "int_parsing",
        ),
    ],
)
def test_predict_query_field_validation(options, field, error_type):
    """Verify rejection of unknown fields and invalid query types."""
    response = upload_sample(options)

    assert response.status_code == 422

    errors = response.json()["detail"]

    assert any(
        error["loc"][-1] == field and error["type"] == error_type for error in errors
    )


@pytest.mark.parametrize(
    "options",
    [
        {
            "analysis": "rankings",
            "metric": "pts",
            "top_n": 2,
            "min_games": 0,
        },
        {
            "analysis": "rankings",
            "metric": "salary",
            "top_n": 2,
        },
        {
            "analysis": "comparison",
            "player_a": "Player A",
            "player_b": "Player A",
        },
    ],
)
def test_predict_invalid_domain_options(options):
    """Verify rejection of invalid NBA analysis conditions."""
    response = upload_sample(options)

    assert response.status_code == 422

    detail = response.json()["detail"]

    assert isinstance(detail, str)
    assert detail.strip()
