"""Download yearly Price Paid CSV files once; existing files are kept."""

from __future__ import annotations

import urllib.request
from pathlib import Path

from src.core.ukppd_config import SOURCE_URL


def build_file_name(year: int) -> str:
    """Official file name for one year."""
    return f"pp-{year}.csv"


def download_missing_years(raw_dir: Path, years: tuple[int, ...]) -> list[Path]:
    """Fetch years not yet on disk and return the paths of every requested year."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for year in years:
        target = raw_dir / build_file_name(year)
        if not target.exists():
            urllib.request.urlretrieve(SOURCE_URL.format(year=year), target)
        paths.append(target)
    return paths
