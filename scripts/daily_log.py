#!/usr/bin/env python3
"""Update the 10 richest and add one dated row to data/daily_log.csv, so that a day-by-day record builds up.

    python scripts/daily_log.py

A second run on the same day replaces that day's row. If the source cannot be reached, the row says so and its values stay blank: old values are
never repeated as if they were new.
"""
import csv
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import fetch_rich

LOG = Path(__file__).resolve().parents[1] / "data" / "daily_log.csv"
FIELDS = ["date", "forbes_date", "top10_total_bn", "richest", "richest_bn", "tenth_bn", "source_ok"]


def row(today: str, people: list[dict] | None) -> dict:
    if not people:
        return {**dict.fromkeys(FIELDS, ""), "date": today, "source_ok": "no"}
    wealth = [float(p["now_bn"]) for p in people]
    return {"date": today, "forbes_date": people[0]["now_date"], "top10_total_bn": round(sum(wealth), 1), "richest": people[0]["name"],
            "richest_bn": wealth[0], "tenth_bn": wealth[-1], "source_ok": "yes"}


def save(new: dict, log: Path = LOG) -> None:
    old = list(csv.DictReader(log.open())) if log.exists() else []
    if new["source_ok"] == "no" and any(r["date"] == new["date"] and r["source_ok"] == "yes" for r in old):
        return  # keep the good row from earlier today
    rows = sorted([r for r in old if r["date"] != new["date"]] + [new], key=lambda r: r["date"])
    with log.open("w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    today, people = datetime.now(ZoneInfo("America/Chicago")).date().isoformat(), None
    try:
        fetch_rich.main()
        people = list(csv.DictReader((LOG.parent / "rich_top10.csv").open()))
    except Exception as e:  # any network or format problem is recorded, not hidden
        print("The source could not be read:", e)
    new = row(today, people)
    save(new)
    print(new)


if __name__ == "__main__":
    main()
