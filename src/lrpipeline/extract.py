"""Extract stage: download the HM Land Registry Price Paid Data CSV."""

import logging
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

CHUNK_SIZE = 1024 * 1024  # 1 MB per chunk
LOG_EVERY_PCT = 5  # only log progress every 5% instead of every chunk


def download(
    url: str,
    dest: Path,
    force: bool = False,
) -> Path:
    """Stream-download `url` to `dest`, skipping if the file already exists.

    Streaming (rather than loading the whole response into memory) matters
    here because the complete Price Paid Data file is ~5.3GB.
    """
    if dest.exists() and not force:
        logger.info("File already exists at %s, skipping download (use force=True to re-download)", dest)
        return dest

    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_dest = dest.with_suffix(dest.suffix + ".part")

    logger.info("Downloading %s to %s", url, dest)

    with httpx.stream("GET", url, follow_redirects=True, timeout=60.0) as response:
        response.raise_for_status()
        total = int(response.headers.get("content-length", 0))
        downloaded = 0
        last_logged_pct = -LOG_EVERY_PCT

        with open(tmp_dest, "wb") as f:
            for chunk in response.iter_bytes(chunk_size=CHUNK_SIZE):
                f.write(chunk)
                downloaded += len(chunk)
                if total:
                    pct = downloaded / total * 100
                    if pct - last_logged_pct >= LOG_EVERY_PCT:
                        logger.info("Downloaded %.0f%% (%d / %d bytes)", pct, downloaded, total)
                        last_logged_pct = pct

    tmp_dest.rename(dest)
    logger.info("Download complete: %s", dest)
    return dest