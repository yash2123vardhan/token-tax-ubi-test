"""The daily log keeps one honest row a day."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import daily_log as d

PEOPLE = [{"name": f"P{i}", "now_bn": str(100 - i), "now_date": "2026-01-02"} for i in range(10)]
read = lambda f: list(csv.DictReader(f.open()))


def test_one_row_a_day(tmp_path):
    f = tmp_path / "log.csv"
    d.save(d.row("2026-01-02", PEOPLE), f)
    d.save(d.row("2026-01-02", PEOPLE), f)
    assert len(read(f)) == 1 and read(f)[0]["top10_total_bn"] == "955.0"
    d.save(d.row("2026-01-02", None), f)
    assert read(f)[0]["source_ok"] == "yes"  # a later failure does not erase a good row
    d.save(d.row("2026-01-03", None), f)
    assert len(read(f)) == 2 and read(f)[1]["top10_total_bn"] == ""  # a failed day is blank, not a copy of the day before


def test_saved_log_has_no_repeated_days():
    days = [r["date"] for r in read(ROOT / "data" / "daily_log.csv")]
    assert days == sorted(set(days)) and days
