"""Integration tests for the NBA command-line interface."""

import json
import subprocess
from importlib.metadata import version
from pathlib import Path

import pytest

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data" / "sample_nba.csv"


def run_cli(*args):
    """Execute the installed command-line tool."""
    return subprocess.run(
        ["3R-package", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_nba_cli_overview():
    """Test the complete CSV-to-JSON overview workflow."""
    result = run_cli("--input", str(SAMPLE_CSV))

    assert result.returncode == 0

    data = json.loads(result.stdout)

    assert data["season"] == "2022-23"
    assert data["player_records"] == 4
    assert data["team_count"] == 2
    assert data["average_age"] == pytest.approx(26.0)
    assert data["average_pts"] == pytest.approx(25.0)
    assert data["average_reb"] == pytest.approx(8.75)
    assert data["average_ast"] == pytest.approx(7.25)


def test_nba_cli_rankings():
    """Test rankings through the installed CLI."""
    result = run_cli(
        "--input",
        str(SAMPLE_CSV),
        "--analysis",
        "rankings",
        "--metric",
        "pts",
        "--min-games",
        "30",
        "--top-n",
        "2",
    )

    assert result.returncode == 0

    data = json.loads(result.stdout)

    assert len(data) == 2
    assert data[0]["player_name"] == "Player B"
    assert data[1]["player_name"] == "Player A"
    assert data[0]["pts"] == pytest.approx(25.0)


def test_nba_cli_comparison():
    """Test player comparison through the installed CLI."""
    result = run_cli(
        "--input",
        str(SAMPLE_CSV),
        "--analysis",
        "comparison",
        "--player-a",
        "Player A",
        "--player-b",
        "Player B",
    )

    assert result.returncode == 0

    data = json.loads(result.stdout)

    assert len(data) == 2
    assert data[0]["pts"] == pytest.approx(20.0)
    assert data[1]["pts"] == pytest.approx(25.0)


def test_nba_cli_career():
    """Test chronological career records through the CLI."""
    result = run_cli(
        "--input",
        str(SAMPLE_CSV),
        "--analysis",
        "career",
        "--player-name",
        "Player A",
    )

    assert result.returncode == 0

    data = json.loads(result.stdout)

    assert [row["season"] for row in data] == [
        "2021-22",
        "2022-23",
    ]


def test_nba_cli_catalog():
    """Test dataset catalog output."""
    result = run_cli(
        "--input",
        str(SAMPLE_CSV),
        "--analysis",
        "catalog",
    )

    assert result.returncode == 0

    data = json.loads(result.stdout)

    assert data["seasons"] == ["2021-22", "2022-23"]
    assert len(data["player_names"]) == 5


def test_nba_cli_invalid_csv(tmp_path):
    """Test that invalid CSV data produces a clear error."""
    invalid_file = tmp_path / "invalid.csv"

    content = SAMPLE_CSV.read_text(encoding="utf-8")
    content = content.replace(",20.0,", ",-20.0,", 1)

    invalid_file.write_text(content, encoding="utf-8")

    result = run_cli("--input", str(invalid_file))

    assert result.returncode == 1
    assert "pts must be non-negative" in result.stderr


def test_nba_cli_invalid_season():
    """Test error handling for an unavailable season."""
    result = run_cli(
        "--input",
        str(SAMPLE_CSV),
        "--season",
        "1900-01",
    )

    assert result.returncode == 1
    assert "Season not found" in result.stderr


def test_nba_cli_missing_input():
    """Test analysis options without an input file."""
    result = run_cli("--analysis", "rankings")

    assert result.returncode == 2
    assert "require --input" in result.stderr


def test_cli_version():
    """Test that the CLI reports the installed package version."""
    result = run_cli("--version")

    assert result.returncode == 0
    assert result.stdout.strip() == (f"3R-package, version {version('3R-package')}")
