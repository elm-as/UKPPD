"""Immutable contracts and custom exceptions for UKPPD."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


class UkppdDataError(ValueError):
    """Raised when a source file is missing or fails schema checks."""


class UkppdBuildError(RuntimeError):
    """Raised when the dbt build fails."""


@dataclass(frozen=True)
class LoadResult:
    """Outcome of one landing run: files loaded now and files skipped as already present."""

    loaded: tuple[str, ...]
    skipped: tuple[str, ...]


@dataclass(frozen=True)
class ReportTables:
    """Mart tables read back for the report."""

    category_df: pd.DataFrame
    monthly_df: pd.DataFrame
    mix_df: pd.DataFrame
    county_df: pd.DataFrame
