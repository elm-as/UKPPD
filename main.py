"""End-to-end CLI for UKPPD: download, idempotent landing, dbt build with tests, figures and HTML report."""

from __future__ import annotations

import json
from pathlib import Path

from src.core.ukppd_config import YEARS, UkppdPipelineConfig
from src.ingestion.landing_loader import land_new_files
from src.ingestion.ppd_downloader import download_missing_years
from src.reporting.html_report import write_html_report
from src.reporting.report_figures import render_report_figures
from src.reporting.report_queries import compute_headline_numbers, read_report_tables
from src.transformation.dbt_runner import run_dbt_build


def execute_ukppd_pipeline(root_dir: Path) -> dict:
    """Run every stage and return a summary dictionary."""
    config = UkppdPipelineConfig.create_default(root_dir)
    files = download_missing_years(config.paths.raw_dir, YEARS)
    load = land_new_files(config.paths.database_path, files)
    nodes = run_dbt_build(config.paths.dbt_dir, config.paths.database_path)
    tables = read_report_tables(config.paths.database_path)
    kpis = compute_headline_numbers(tables)
    figures = render_report_figures(tables, config.paths.images_dir, config.theme)
    report = write_html_report(tables, kpis, (figures, config.paths.report_path))
    return {"loaded": list(load.loaded), "skipped": list(load.skipped), "dbt_nodes": nodes, "kpis": kpis,
            "report": str(report.relative_to(config.paths.project_root))}


if __name__ == "__main__":
    print(json.dumps(execute_ukppd_pipeline(Path(__file__).parent), indent=2))
