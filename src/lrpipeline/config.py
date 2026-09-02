"""Central configuration for lrpipeline, loaded from environment variables."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


@dataclass(frozen=True)
class PostgresConfig:
    host: str
    port: int
    user: str
    password: str
    dbname: str

    @property
    def dsn(self) -> str:
        return (
            f"postgresql://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.dbname}"
            f"?connect_timeout=10"
        )


@dataclass(frozen=True)
class Settings:
    postgres: PostgresConfig
    land_registry_url: str
    raw_schema: str
    raw_table: str


def load_settings() -> Settings:
    return Settings(
        postgres=PostgresConfig(
            host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
            port=int(os.environ.get("POSTGRES_PORT", "5432")),
            user=_require("POSTGRES_USER"),
            password=_require("POSTGRES_PASSWORD"),
            dbname=_require("POSTGRES_DB"),
        ),
        land_registry_url=os.environ.get(
            "LAND_REGISTRY_URL",
            "https://price-paid-data.publicdata.landregistry.gov.uk/pp-complete.csv",
        ),
        raw_schema=os.environ.get("RAW_SCHEMA", "raw"),
        raw_table=os.environ.get("RAW_TABLE", "price_paid"),
    )