#!/usr/bin/env python3
"""Run every query in sql/ on the CSV files with DuckDB, and save each answer in output/sql/.

    python scripts/run_sql.py
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]


def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    for f in sorted((ROOT / "data").glob("*.csv")):
        con.execute(f"CREATE TABLE {f.stem} AS SELECT * FROM read_csv('{f}', header = true)")
    return con


def main() -> None:
    con, out = connect(), ROOT / "output" / "sql"
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted((ROOT / "sql").glob("*.sql")):
        text = f.read_text()
        df = con.sql(text).df()
        df.to_csv(out / f"{f.stem}.csv", index=False, lineterminator="\n")
        print(f"\n{text.splitlines()[0]}\n{df.to_string(index=False)}")


if __name__ == "__main__":
    main()
