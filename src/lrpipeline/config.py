"""Settings for lrpipeline, read from environment variables / .env."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    project: str
    location: str
    dataset: str
    table: str
    data_dir: Path

    @property
    def table_id(self) -> str:
        return f"{self.project}.{self.dataset}.{self.table}"


def load_settings() -> Settings:
    project = os.environ.get("GCP_PROJECT")
    if not project:
        raise RuntimeError("GCP_PROJECT is not set. Add it to your .env file.")
    return Settings(
        project=project,
        location=os.environ.get("BQ_LOCATION", "europe-west2"),
        dataset=os.environ.get("BQ_DATASET", "raw"),
        table=os.environ.get("BQ_TABLE", "price_paid"),
        data_dir=Path(os.environ.get("DATA_DIR", "data")),
    )
