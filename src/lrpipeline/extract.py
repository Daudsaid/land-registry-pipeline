"""Extract stage: download Land Registry Price Paid CSVs."""

from pathlib import Path

import httpx

BASE_URL = "https://price-paid-data.publicdata.landregistry.gov.uk"


def build_url(year: int) -> str:
    return f"{BASE_URL}/pp-{year}.csv"


def download(year: int, data_dir: Path) -> Path:
    dest = data_dir / f"pp-{year}.csv"

    # Already have it? Don't download again.
    if dest.exists():
        print(f"Already have {dest}, skipping")
        return dest

    print(f"Downloading {year}...")
    data_dir.mkdir(parents=True, exist_ok=True)
    with httpx.stream("GET", build_url(year), follow_redirects=True, timeout=60) as response:
        response.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in response.iter_bytes():
                f.write(chunk)

    return dest
