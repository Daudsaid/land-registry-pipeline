"""Command-line interface: lrpipeline run / lrpipeline backfill."""

import typer

from lrpipeline.config import load_settings
from lrpipeline.extract import download
from lrpipeline.load import load

app = typer.Typer(help="HM Land Registry Price Paid Data -> BigQuery.")


@app.command()
def run(year: int) -> None:
    """Download and load one year."""
    settings = load_settings()
    csv_path = download(year, settings.data_dir)
    load(settings, year, csv_path)


@app.command()
def backfill(start: int, end: int) -> None:
    """Download and load every year from START to END."""
    for year in range(start, end + 1):
        run(year)
