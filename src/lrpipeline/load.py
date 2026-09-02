"""Load stage: COPY the raw Price Paid Data CSV into Postgres via psql."""

import logging
import subprocess
from pathlib import Path

from lrpipeline.config import Settings

logger = logging.getLogger(__name__)

COLUMNS = [
    "transaction_id",
    "price",
    "date_of_transfer",
    "postcode",
    "property_type",
    "old_new",
    "duration",
    "paon",
    "saon",
    "street",
    "locality",
    "town_city",
    "district",
    "county",
    "ppd_category_type",
    "record_status",
]


def load(settings: Settings, csv_path: Path) -> None:
    """Load `csv_path` into raw.<table> by shelling out to psql's COPY.

    psycopg's COPY API was observed to be dramatically slower than psql's
    native \\copy on this setup (minutes vs. seconds for the same file) —
    shelling out to psql sidesteps that and matches proven performance.
    """
    table = f"{settings.raw_schema}.{settings.raw_table}"
    columns_sql = ", ".join(COLUMNS)
    copy_sql = f"COPY {table} ({columns_sql}) FROM STDIN WITH (FORMAT csv)"

    logger.info("Loading %s into %s via psql", csv_path, table)

    with open(csv_path, "rb") as f:
        result = subprocess.run(
            [
                "psql",
                settings.postgres.dsn,
                "-c",
                copy_sql,
            ],
            stdin=f,
            capture_output=True,
            text=True,
        )

    if result.returncode != 0:
        raise RuntimeError(f"psql COPY failed: {result.stderr}")

    logger.info("Load complete: %s (%s)", table, result.stdout.strip())