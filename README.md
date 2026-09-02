# Land Registry Pipeline

An end-to-end ELT pipeline that extracts UK property transaction data from HM Land Registry's Price Paid Data, loads it into PostgreSQL, and transforms it with dbt into a Kimball-style star schema ready for analysis.

**Scale:** 5.36 million real property transactions across 2021–2026, sourced from HM Land Registry's public dataset.

---

## Table of Contents

- [Architecture](#architecture)
- [Why ELT, not ETL](#why-elt-not-etl)
- [Data Modeling Decisions](#data-modeling-decisions)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup](#setup)
- [Usage](#usage)
- [Testing](#testing)
- [Engineering Notes: What Actually Happened](#engineering-notes-what-actually-happened)
- [Sample Insights](#sample-insights)
- [Contact](#contact)

---

## Architecture

```
HM Land Registry (CSV)
        │
        ▼
   extract.py  ──── streams download to disk (chunked, resumable via skip-if-exists)
        │
        ▼
   Postgres: raw.price_paid  ──── permissive TEXT columns, faithful copy of source
        │
        ▼
   dbt staging (view)        ──── casts types, cleans blanks/nulls
        │
        ▼
   dbt intermediate (table)  ──── deduplicates transaction_id, resolves data anomalies
        │
        ▼
   dbt marts (Kimball star schema)
        │
        ├── fct_price_paid       (fact: price, keys)
        ├── dim_date              (2,002 rows)
        ├── dim_property_type     (5 rows)
        └── dim_geography         (1.13M rows)
```

Everything downstream of `raw.price_paid` is version-controlled SQL, tested, and rebuildable from scratch with one command.

---

## Why ELT, not ETL

The pipeline was originally scoped as EtLT — a light Polars transform between extract and load. That step was deliberately dropped in favor of pure ELT:

- The raw CSV is already close to analysis-ready; a Python transform step added complexity without much benefit.
- Loading data untouched into Postgres, then transforming entirely in-warehouse via dbt, keeps every transformation as version-controlled, testable SQL — visible in `git diff`, covered by `dbt test`, and reproducible by anyone who clones the repo.
- It collapses the pipeline to three simple stages: **Extract** (Python) → **Load** (Python) → **Transform** (dbt) — each with a single, clear responsibility.

## Data Modeling Decisions

### Raw layer: deliberately permissive

`raw.price_paid` stores every column as `TEXT`, with no constraints. This is intentional: if the load step encounters a malformed row, a strict schema would reject the entire batch. A permissive raw layer accepts anything the source sends, and all casting/validation happens visibly in dbt's staging layer — where failures are easy to see, test, and debug.

### The load method: psql, not a database driver

`load.py` loads via `subprocess` calling `psql`'s native `COPY`, rather than using `psycopg`'s Python-level `Copy` API. This was a deliberate engineering trade-off, not the original plan — see [Engineering Notes](#engineering-notes-what-actually-happened) for why.

### A real data quality issue, found and resolved

During exploratory analysis, `transaction_id` — expected to be a unique GUID per HM Land Registry's own documentation — was found to repeat in 6 out of 5,356,851 rows. Investigation showed each pair shared the same `transaction_id`, price, and postcode, with `date_of_transfer` offset by almost exactly one year — a source-data quirk, not a pipeline bug.

The intermediate layer resolves this with a `ROW_NUMBER() OVER (PARTITION BY transaction_id ORDER BY date_of_transfer ASC)` window function, keeping the earliest occurrence. This is also the mechanism designed to resolve HM Land Registry's official add/change/delete (`record_status` = A/C/D) record lifecycle, should future data pulls contain non-'A' records.

A `unique` + `not_null` dbt test on `transaction_id` in the intermediate model turns this from a silent risk into an enforced, CI-checkable guarantee.

### Marts: Kimball star schema, not a wide table

The first version of the marts layer was a single wide, denormalized fact table with all descriptive columns inline. It was deliberately rebuilt as a proper Kimball star schema — a slim fact table (`fct_price_paid`) referencing three dimension tables (`dim_date`, `dim_property_type`, `dim_geography`) via surrogate keys generated with `dbt_utils.generate_surrogate_key`.

Reasoning:
- Dimensions are reusable — `dim_geography` could serve a future dataset (e.g. rental prices) without duplicating logic.
- Referential integrity between fact and dimensions is enforced via dbt's `relationships` tests, something a wide table can't express.
- It's the industry-standard, portfolio-recognizable pattern for demonstrating dimensional modeling knowledge.

Both approaches were built and verified to produce identical aggregate results before the wide table was retired.

---

## Tech Stack

| Concern | Tool |
|---|---|
| Extract | Python, `httpx` (streaming download) |
| Load | Python, `psql` (via `subprocess`), `psycopg` |
| CLI | `typer` |
| Transform | `dbt-postgres` |
| Database | PostgreSQL 16 (Docker) |
| Containerization | Docker, Docker Compose |
| Exploration | Polars, Jupyter |
| Testing | `dbt test` (22 tests), `pytest` (scaffolded) |

---

## Project Structure

```
land-registry-pipeline/
├── src/lrpipeline/
│   ├── config.py       # env-based settings, PostgresConfig, Settings
│   ├── extract.py      # streaming download with skip-if-exists
│   ├── load.py          # COPY into Postgres via psql subprocess
│   └── cli.py            # `lrpipeline extract|load|backfill`
├── dbt/
│   ├── models/
│   │   ├── staging/     # 1:1 typed view over raw
│   │   ├── intermediate/ # dedup / A-C-D resolution
│   │   └── marts/        # Kimball star schema
│   └── snapshots/
├── notebooks/
│   └── explore.ipynb    # Polars-based exploratory analysis
├── tests/
├── docker-compose.yml    # postgres + app services
├── Dockerfile
└── pyproject.toml
```

---

## Setup

```bash
# 1. Clone and enter the project
git clone <repo-url>
cd land-registry-pipeline

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,dbt]"

# 3. Configure environment
cp .env.example .env
# edit .env if needed — defaults work with the Docker Compose setup below

# 4. Start Postgres
docker compose up -d

# 5. Apply the raw schema
docker compose exec -T postgres psql -U lrpipeline -d lrpipeline < sql/raw_schema.sql

# 6. Configure dbt's connection profile (outside the repo, per dbt convention)
mkdir -p ~/.dbt
cp dbt/profiles.example.yml ~/.dbt/profiles.yml
```

---

## Usage

**Backfill several years of data:**
```bash
lrpipeline backfill --start-year 2021 --end-year 2026
```

**Or run stages individually:**
```bash
lrpipeline extract --year 2026
lrpipeline load data/pp-2026.csv
```

**Run the full dbt transform:**
```bash
cd dbt
dbt run
```

**Run everything in Docker, no local Python needed:**
```bash
docker compose run --rm app backfill --start-year 2021 --end-year 2026
```

---

## Testing

```bash
cd dbt
dbt test
```

22 tests covering: not-null and uniqueness constraints across every layer, `accepted_values` on property type codes, and `relationships` tests validating every foreign key in the star schema actually resolves — the closest dbt gets to enforced referential integrity on a database that doesn't declare real foreign keys.

---

## Engineering Notes: What Actually Happened

Real projects hit real problems. Documenting them here rather than pretending the path was smooth:

**psycopg's COPY was mysteriously slow.** Loading via `psycopg`'s native `Copy` API — both row-by-row and byte-streamed — took 3+ minutes for a file that loaded in ~1.3 seconds via a bare `psql` shell-out. Diagnosed by ruling out Postgres itself, Docker's network bridge, and the file (`psql` proved all three were fine), narrowing the problem specifically to the psycopg client on this environment. Solution: `load.py` shells out to `psql` via `subprocess`, matching the proven-fast path — a legitimate, common approach for bulk loads in production pipelines.

**A Python 3.14 editable-install bug caused recurring import failures.** `pip install -e .`'s default editable-install mechanism intermittently failed to add the package to `sys.path`, despite `pip show` confirming a correct install. Root-caused to a `.pth` file processing issue specific to this very-new Python version. Fixed by installing with the legacy compat mode: `pip install -e . --config-settings editable_mode=compat`.

**VS Code's Jupyter kernel timed out — but the kernel wasn't broken.** Cold-start kernel imports genuinely took ~2 minutes (confirmed via a standalone Jupyter Lab launch, which succeeded), while VS Code's default kernel-start timeout is 60 seconds. Diagnosed via direct log analysis rather than guesswork. Fixed with a longer `jupyter.kernelStartTimeout`, and by connecting VS Code to an already-running Jupyter server rather than letting it spawn a raw kernel — sidestepping an unrelated extension bug (`ERR_INVALID_URL`) in the raw-kernel-spawn code path.

**A `python:3.12-slim` base image, not the newest Python.** Given the above, the container deliberately runs the well-established Python 3.12 rather than 3.14 — the same reasoning that motivated fixing the local dev environment also motivated not shipping the same untested edge cases in production.

---

## Sample Insights

Average price by property type and year, queried directly from the star schema:

| Year | Detached | Semi-Detached | Terraced | Flat |
|---|---|---|---|---|
| 2021 | £479,072 | £295,615 | £277,370 | £315,398 |
| 2022 | £521,391 | £315,991 | £293,874 | £328,393 |
| 2023 | £517,034 | £312,871 | £283,816 | £338,058 |
| 2024 | £505,409 | £314,463 | £291,134 | £335,594 |
| 2025 | £512,055 | £321,784 | £294,194 | £316,504 |
| 2026* | £482,193 | £314,555 | £276,199 | £270,347 |

\* 2026 covers January–June only; partial-year figures.

2022 marks a clear peak across most categories, consistent with the tail end of the UK's post-pandemic housing boom, followed by a cooldown aligned with 2023's mortgage rate rises.

---

## Contact

**Daud Abdi** — Associate Data Engineer, London, UK

Email: [daudsaidabdi@gmail.com](mailto:daudsaidabdi@gmail.com)
GitHub: [github.com/Daudsaid](https://github.com/Daudsaid)
LinkedIn: [linkedin.com/in/daudabdi0506](https://linkedin.com/in/daudabdi0506)
Website: [daudabdi.com](https://daudabdi.com)
