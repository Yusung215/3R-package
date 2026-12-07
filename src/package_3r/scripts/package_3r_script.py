"""Command-line interface for the package_3r package."""

import json
from pathlib import Path

import click

from package_3r.nba_analysis import analyze_nba_data
from package_3r.package_3r import calculate_mean, hello_world


def _run_nba_analysis(input_path, analysis, options):
    """Run NBA analysis and print JSON results."""
    try:
        result = analyze_nba_data(
            input_path,
            analysis=analysis,
            **options,
        )
        click.echo(
            json.dumps(
                result,
                indent=2,
                sort_keys=True,
                allow_nan=False,
            )
        )
    except (ValueError, OSError) as error:
        raise click.ClickException(str(error)) from error


@click.command()
@click.option(
    "--message",
    default=None,
    help="Type a message to say.",
)
@click.option(
    "--mean",
    default=None,
    help="Calculate the mean of comma-separated numbers.",
)
@click.option(
    "--input",
    "input_path",
    type=click.Path(
        exists=True,
        dir_okay=False,
        path_type=Path,
    ),
    help="Path to an NBA CSV file.",
)
@click.option(
    "--analysis",
    type=click.Choice(["overview", "rankings", "comparison", "career", "catalog"]),
    help="Analysis type. Defaults to overview.",
)
@click.option("--season", help="NBA season, for example 2022-23.")
@click.option(
    "--metric",
    type=click.Choice(["pts", "reb", "ast", "ts_pct"]),
    help="Ranking metric.",
)
@click.option(
    "--min-games",
    type=int,
    help="Minimum number of games played.",
)
@click.option(
    "--top-n",
    type=int,
    help="Number of ranked players to return.",
)
@click.option("--player-a", help="First player for comparison.")
@click.option("--player-b", help="Second player for comparison.")
@click.option("--player-name", help="Player for career analysis.")
@click.version_option(package_name="3R-package")
def package_3r_cli(message, mean, input_path=None, analysis=None, **options):
    """Analyze NBA data or run the original package commands."""
    options = {key: value for key, value in options.items() if value is not None}

    if input_path is not None:
        if message is not None or mean is not None:
            raise click.UsageError(
                "--input cannot be combined with --message or --mean."
            )

        _run_nba_analysis(
            input_path,
            analysis or "overview",
            options,
        )
        return

    if analysis is not None or options:
        raise click.UsageError("NBA analysis options require --input.")

    if mean is not None:
        try:
            values = [float(x.strip()) for x in mean.split(",")]
        except ValueError as exc:
            raise click.BadParameter(
                "Please enter comma-separated numbers.",
                param_hint="--mean",
            ) from exc

        result = calculate_mean(values)
        click.echo(f"Mean: {result}")
        return

    if message is not None:
        click.echo(hello_world(message))
        return

    click.echo(click.get_current_context().get_help())
