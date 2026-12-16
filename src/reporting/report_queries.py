"""Read the dbt marts back from DuckDB and derive the headline numbers."""

from __future__ import annotations

from pathlib import Path

import duckdb

from src.core.ukppd_contracts import ReportTables

MARTS = {"category_df": "mart_category_effect", "monthly_df": "mart_monthly_market", "mix_df": "mart_mix_adjusted_change",
         "county_df": "mart_county_change"}


def read_report_tables(database_path: Path) -> ReportTables:
    """Load every mart used by the report."""
    with duckdb.connect(str(database_path)) as connection:
        frames = {key: connection.sql(f"select * from marts.{name}").df() for key, name in MARTS.items()}
        frames["national"] = connection.sql("""
            select transfer_year, median(price) as median_price from marts.fct_sales
            where is_standard_sale group by 1 order by 1""").df()
    national = frames.pop("national")
    mix = frames["mix_df"].assign(national_2023=national["median_price"].iloc[0], national_2024=national["median_price"].iloc[1])
    return ReportTables(category_df=frames["category_df"], monthly_df=frames["monthly_df"], mix_df=mix,
                        county_df=frames["county_df"])


def compute_mix_adjusted_change(mix_df) -> float:
    """Weighted mean of per-type median changes, weights fixed at 2023 shares."""
    return float((mix_df["median_change_pct"] * mix_df["share_2023_pct"]).sum() / mix_df["share_2023_pct"].sum())


def compute_headline_numbers(tables: ReportTables) -> dict:
    """KPIs shown at the top of the report and in the README."""
    category = tables.category_df.groupby("ppd_category")[["sales", "mean_price"]].agg({"sales": "sum", "mean_price": "mean"})
    mix = tables.mix_df
    raw_change = 100 * (mix["national_2024"].iloc[0] / mix["national_2023"].iloc[0] - 1)
    return {
        "sales": int(category["sales"].sum()),
        "category_b_pct": round(100 * float(category.loc["B", "sales"] / category["sales"].sum()), 1),
        "mean_a": round(float(category.loc["A", "mean_price"])),
        "mean_b": round(float(category.loc["B", "mean_price"])),
        "median_change_raw_pct": round(float(raw_change), 2),
        "median_change_mix_adjusted_pct": round(compute_mix_adjusted_change(mix), 2),
    }
