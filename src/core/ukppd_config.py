"""Frozen configuration: source URL, years, column names, paths and report theme for UKPPD."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

SOURCE_URL: str = "http://prod1.publicdata.landregistry.gov.uk.s3-website-eu-west-1.amazonaws.com/pp-{year}.csv"
YEARS: tuple[int, ...] = (2023, 2024)
COLUMNS: tuple[str, ...] = ("transaction_id", "price", "transfer_date", "postcode", "property_type", "new_build", "tenure",
                            "paon", "saon", "street", "locality", "town", "district", "county", "ppd_category",
                            "record_status")
RAW_SCHEMA: str = "raw"
RAW_TABLE: str = "price_paid"
MANIFEST_TABLE: str = "load_manifest"


@dataclass(frozen=True)
class UkppdPathConfig:
    """Filesystem paths for raw files, the DuckDB warehouse, the dbt project and outputs."""

    project_root: Path
    raw_dir: Path
    database_path: Path
    dbt_dir: Path
    images_dir: Path
    report_path: Path


@dataclass(frozen=True)
class PlotThemeConfig:
    """Report palette."""

    page_bg: str = "#F8FAFC"
    surface_bg: str = "#FFFFFF"
    navy: str = "#111827"
    amber: str = "#D97706"
    teal: str = "#0F766E"
    rose: str = "#BE123C"
    slate: str = "#64748B"
    dpi: int = 200


@dataclass(frozen=True)
class UkppdPipelineConfig:
    """Master immutable configuration for UKPPD."""

    paths: UkppdPathConfig
    theme: PlotThemeConfig

    @classmethod
    def create_default(cls, root_dir: Path) -> UkppdPipelineConfig:
        """Build default frozen configuration anchored at project root."""
        root = root_dir.resolve()
        paths = UkppdPathConfig(project_root=root, raw_dir=root / "data" / "raw",
                                database_path=root / "data" / "ukppd.duckdb", dbt_dir=root / "warehouse",
                                images_dir=root / "images", report_path=root / "reports" / "ukppd_market_report.html")
        return cls(paths=paths, theme=PlotThemeConfig())
