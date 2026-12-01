"""Integration tests for the mean command."""

from click.testing import CliRunner

from package_3r.scripts.package_3r_script import package_3r_cli


def test_command_prints_mean():
    """Check that the CLI prints the correct mean."""
    result = CliRunner().invoke(
        package_3r_cli,
        ["--mean", "10,20,30,40,50"],
    )

    assert result.exit_code == 0
    assert "Mean: 30.0" in result.output


def test_command_rejects_invalid_input():
    """Check that invalid numerical input is rejected."""
    result = CliRunner().invoke(
        package_3r_cli,
        ["--mean", "10,abc,30"],
    )

    assert result.exit_code == 2
    assert "comma-separated numbers" in result.output
