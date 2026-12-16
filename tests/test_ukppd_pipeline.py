"""Unit tests for UKPPD landing, update-record handling and headline numbers."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd
import pytest

from src.core.ukppd_contracts import ReportTables, UkppdDataError
from src.ingestion.landing_loader import land_new_files
from src.ingestion.ppd_downloader import build_file_name
from src.reporting.report_queries import compute_headline_numbers, compute_mix_adjusted_change

ROOT = Path(__file__).resolve().parent.parent
DATABASE = ROOT / "data" / "ukppd.duckdb"
ROW = '"{{{tid}}}","{price}","2024-03-01 00:00","AB1 2CD","T","N","F","1","","HIGH ST","","TOWN","DIST","COUNTY","A","{status}"'


def _toy_csv(path: Path, rows: list[tuple[str, int, str]]) -> Path:
    path.write_text("\n".join(ROW.format(tid=t, price=p, status=s) for t, p, s in rows) + "\n", encoding="utf-8")
    return path


def test_file_name() -> None:
    assert build_file_name(2024) == "pp-2024.csv"


def test_landing_is_idempotent(tmp_path: Path) -> None:
    source = _toy_csv(tmp_path / "pp-2024.csv", [("X1", 100000, "A"), ("X2", 200000, "A")])
    database = tmp_path / "w.duckdb"
    assert land_new_files(database, [source]).loaded == ("pp-2024.csv",)
    assert land_new_files(database, [source]).skipped == ("pp-2024.csv",)
    with duckdb.connect(str(database)) as connection:
        assert connection.execute("select sum(price) from raw.price_paid").fetchone()[0] == 300000


def test_wrong_width_is_rejected(tmp_path: Path) -> None:
    bad = tmp_path / "pp-2099.csv"
    bad.write_text('"a","b"\n', encoding="utf-8")
    with pytest.raises(UkppdDataError):
        land_new_files(tmp_path / "w.duckdb", [bad])


def test_update_records_latest_wins_and_deletes_drop(tmp_path: Path) -> None:
    first = _toy_csv(tmp_path / "pp-2024.csv", [("X1", 100000, "A"), ("X2", 200000, "A")])
    update = _toy_csv(tmp_path / "pp-monthly-2025-01.csv", [("X1", 110000, "C"), ("X2", 200000, "D")])
    database = tmp_path / "w.duckdb"
    land_new_files(database, [first, update])
    sql = (ROOT / "warehouse" / "models" / "staging" / "stg_price_paid.sql").read_text(encoding="utf-8")
    sql = sql.replace("{{ source('raw', 'price_paid') }}", "raw.price_paid").split("\n", 2)[2]
    with duckdb.connect(str(database)) as connection:
        rows = connection.execute(sql).df()
    assert list(rows["transaction_id"]) == ["X1"] and rows["price"].iloc[0] == 110000


def test_mix_adjusted_change_uses_base_weights() -> None:
    mix = pd.DataFrame({"median_change_pct": [10.0, 0.0], "share_2023_pct": [25.0, 75.0]})
    assert compute_mix_adjusted_change(mix) == 2.5


@pytest.mark.skipif(not DATABASE.exists(), reason="warehouse not built (run main.py)")
def test_built_marts() -> None:
    with duckdb.connect(str(DATABASE)) as connection:
        assert connection.execute("select count(*) from marts.fct_sales").fetchone()[0] == 1794981
        months = connection.execute("select count(*) from marts.mart_monthly_market").fetchone()[0]
    assert months == 24
