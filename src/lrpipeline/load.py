"""Load stage: upload a year's CSV into BigQuery raw.price_paid."""

import gzip
import shutil
from pathlib import Path

from google.cloud import bigquery

from lrpipeline.config import Settings

COLUMNS = [
    "transaction_id", "price", "date_of_transfer", "postcode", "property_type",
    "old_new", "duration", "paon", "saon", "street", "locality", "town_city",
    "district", "county", "ppd_category_type", "record_status",
]
SCHEMA = [bigquery.SchemaField(name, "STRING") for name in COLUMNS]


def rows_for_year(client: bigquery.Client, settings: Settings, year: int) -> int:
    """How many rows for this year are already in BigQuery?"""
    sql = f"""
        select count(*) from `{settings.table_id}`
        where substr(date_of_transfer, 1, 4) = '{year}'
    """
    try:
        return list(client.query(sql).result())[0][0]
    except Exception:
        return 0  # table doesn't exist yet


def load(settings: Settings, year: int, csv_path: Path) -> None:
    client = bigquery.Client(project=settings.project, location=settings.location)

    # Already loaded? Don't load again.
    existing = rows_for_year(client, settings, year)
    if existing > 0:
        print(f"{year} already in BigQuery ({existing:,} rows), skipping")
        return

    # Compress first so the upload is ~4x smaller.
    gz_path = csv_path.with_suffix(".csv.gz")
    if not gz_path.exists():
        print(f"Compressing {csv_path}...")
        with open(csv_path, "rb") as src, gzip.open(gz_path, "wb") as dst:
            shutil.copyfileobj(src, dst)

    print(f"Uploading {year}...")
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,
        schema=SCHEMA,
        write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
    )
    with open(gz_path, "rb") as f:
        job = client.load_table_from_file(f, settings.table_id, job_config=job_config)
    job.result()  # wait until BigQuery says DONE

    print(f"Loaded {job.output_rows:,} rows for {year}")
