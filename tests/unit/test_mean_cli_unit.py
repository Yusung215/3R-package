"""Unit tests for CLI argument handling."""

from unittest.mock import Mock

import click
import pytest

from package_3r.scripts import package_3r_script


def test_cli_converts_values(monkeypatch, capsys):
    """Check numeric conversion and function dispatch."""
    mock_mean = Mock(return_value=2.5)

    monkeypatch.setattr(
        package_3r_script,
        "calculate_mean",
        mock_mean,
    )

    package_3r_script.package_3r_cli.callback(
        message=None,
        mean="1,2,3,4",
    )

    mock_mean.assert_called_once_with([1.0, 2.0, 3.0, 4.0])
    assert "Mean: 2.5" in capsys.readouterr().out


def test_cli_rejects_non_numeric_values():
    """Check that invalid strings raise BadParameter."""
    with pytest.raises(
        click.BadParameter,
        match="comma-separated numbers",
    ):
        package_3r_script.package_3r_cli.callback(
            message=None,
            mean="1,abc,3",
        )
