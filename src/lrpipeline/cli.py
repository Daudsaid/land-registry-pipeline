"""Command-line interface for lrpipeline: extract and load commands."""

import logging
from pathlib import Path

import typer

from lrpipeline.config import load_settings
from lrpipeline.extract import download
from lrpipeline.load import load as load_csv

app = typer.Typer(help="HM Land Registry Price Paid Data ELT pipeline.")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)


@app.command()
def extract(
    year: int = typer.Option(
        None, help="Year to download (e.g. 2026). If omitted, downloads the full 1995-present file."
    ),
    force: bool = typer.Option(
        False, "--force", help="Re-download even if the file already exists."
    ),
) -> None:
    """Download Price Paid Data from HM Land Registry."""
    settings = load_settings()

    if year is not None:
        url = f"https://price-paid-data.publicdata.landregistry.gov.uk/pp-{year}.csv"
        dest = Path(f"data/pp-{year}.csv")
    else:
        url = settings.land_registry_url
        dest = Path("data/pp-complete.csv")

    result_path = download(url=url, dest=dest, force=force)
    typer.echo(f"Downloaded to {result_path}")


@app.command()
def load(
    csv_path: Path = typer.Argument(..., help="Path to the CSV file to load into Postgres."),
) -> None:
    """Load a downloaded CSV into the raw Postgres table."""
    settings = load_settings()
    load_csv(settings=settings, csv_path=csv_path)
    typer.echo(f"Loaded {csv_path} into {settings.raw_schema}.{settings.raw_table}")


@app.command()
def backfill(
    start_year: int = typer.Option(..., help="First year to backfill (inclusive)."),
    end_year: int = typer.Option(..., help="Last year to backfill (inclusive)."),
) -> None:
    """Download and load a range of years in sequence."""
    settings = load_settings()

    for year in range(start_year, end_year + 1):
        url = f"https://price-paid-data.publicdata.landregistry.gov.uk/pp-{year}.csv"
        dest = Path(f"data/pp-{year}.csv")

        typer.echo(f"=== Year {year} ===")
        download(url=url, dest=dest)
        load_csv(settings=settings, csv_path=dest)

    typer.echo(f"Backfill complete for years {start_year}-{end_year}")


if __name__ == "__main__":
    app()
