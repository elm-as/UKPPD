"""Idempotent landing of Price Paid CSV files into DuckDB, tracked by a manifest of file hashes."""

from __future__ import annotations

import hashlib
from pathlib import Path

import duckdb

from src.core.ukppd_config import COLUMNS, MANIFEST_TABLE, RAW_SCHEMA, RAW_TABLE
from src.core.ukppd_contracts import LoadResult, UkppdDataError

TYPES = {"price": "BIGINT", "transfer_date": "TIMESTAMP"}


def build_csv_reader(path: Path) -> str:
    """read_csv call for a headerless Price Paid file with the official column names."""
    columns = ", ".join(f"'{c}': '{TYPES.get(c, 'VARCHAR')}'" for c in COLUMNS)
    return f"read_csv('{path.as_posix()}', header=false, columns={{{columns}}})"


def hash_file(path: Path) -> str:
    """SHA-256 of a file, read in 1 MiB blocks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def ensure_landing_tables(connection: duckdb.DuckDBPyConnection) -> None:
    """Create the raw schema and the manifest if absent."""
    connection.execute(f"create schema if not exists {RAW_SCHEMA}")
    connection.execute(f"""create table if not exists {RAW_SCHEMA}.{MANIFEST_TABLE} (
        source_file varchar primary key, sha256 varchar, row_count bigint, loaded_at timestamp)""")


def check_schema(connection: duckdb.DuckDBPyConnection, path: Path) -> None:
    """Fail fast when a file does not have the 16 official columns."""
    width = len(connection.execute(f"select * from read_csv('{path.as_posix()}', header=false) limit 1").description)
    if width != len(COLUMNS):
        raise UkppdDataError(f"{path.name} has {width} columns, expected {len(COLUMNS)}")


def land_file(connection: duckdb.DuckDBPyConnection, path: Path) -> int:
    """Append one file to the raw table with its source name, and record it in the manifest."""
    check_schema(connection, path)
    select = f"select *, '{path.name}' as source_file from {build_csv_reader(path)}"
    table = f"{RAW_SCHEMA}.{RAW_TABLE}"
    exists = connection.execute("select count(*) from information_schema.tables where table_schema = ? and table_name = ?",
                                [RAW_SCHEMA, RAW_TABLE]).fetchone()[0]
    connection.execute(f"insert into {table} by name {select}" if exists else f"create table {table} as {select}")
    rows = connection.execute(f"select count(*) from {table} where source_file = ?", [path.name]).fetchone()[0]
    connection.execute(f"insert into {RAW_SCHEMA}.{MANIFEST_TABLE} values (?, ?, ?, current_timestamp)",
                       [path.name, hash_file(path), rows])
    return rows


def land_new_files(database_path: Path, paths: list[Path]) -> LoadResult:
    """Land files whose name is not in the manifest; a changed hash for a known name is an error."""
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(database_path)) as connection:
        ensure_landing_tables(connection)
        known = dict(connection.execute(f"select source_file, sha256 from {RAW_SCHEMA}.{MANIFEST_TABLE}").fetchall())
        changed = [p.name for p in paths if p.name in known and known[p.name] != hash_file(p)]
        if changed:
            raise UkppdDataError(f"Files changed since they were loaded: {changed}")
        new = [p for p in paths if p.name not in known]
        for path in new:
            land_file(connection, path)
    return LoadResult(loaded=tuple(p.name for p in new), skipped=tuple(p.name for p in paths if p.name in known))
