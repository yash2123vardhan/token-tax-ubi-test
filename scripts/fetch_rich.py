#!/usr/bin/env python3
"""The 10 richest people now and on 18 March 2020, near the bottom of the pandemic crash.

    python scripts/fetch_rich.py     # writes data/rich_top10.csv and .json

Source: Forbes real-time list, through the free, MIT-licensed copy at github.com/komed3/rtb-api. No key or account.
These are estimates of wealth, not income, and move with share prices every day.
"""
import csv
import json
import urllib.error
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
API = "https://raw.githubusercontent.com/komed3/rtb-api/main/api"
THEN = "2020-03-18"


def get(path: str) -> str:
    with urllib.request.urlopen(f"{API}/{path}", timeout=60) as r:
        return r.read().decode()


def then(uri: str) -> tuple[str, float] | None:
    """Last value on or before the comparison date, if the person was on file then."""
    rows = [x.split() for x in get(f"profile/{uri}/history").splitlines()]
    rows = [r for r in rows if len(r) >= 3 and r[0] <= THEN]
    return (rows[-1][0], float(rows[-1][2]) / 1000) if rows else None


def main() -> None:
    day = get("latest").strip()[:10]
    people = sorted(json.loads(get(f"list/rtb/{day}"))["list"], key=lambda p: -p["networth"])[:10]
    assert len(people) == 10 and all(p["networth"] > 10_000 for p in people), "list looks wrong"
    rows = []
    for p in people:
        t = then(p["uri"])
        rows.append({"rank": len(rows) + 1, "name": p["name"].replace(" & family", ""), "uri": p["uri"], "country": p.get("citizenship", ""),
                     "now_bn": round(p["networth"] / 1000, 1), "now_date": day, "then_bn": round(t[1], 1) if t else None,
                     "then_date": t[0] if t else None, "unit": "USD billion", "status": "estimate",
                     "source": "Forbes real-time list via komed3/rtb-api", "source_link": f"{API}/profile/{p['uri']}/history"})
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "rich_top10.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (OUT / "rich_top10.json").write_text(json.dumps({"date": day, "people": rows}, indent=1) + "\n")
    for r in rows:
        print(r["rank"], r["name"], r["then_bn"], r["now_bn"])


if __name__ == "__main__":
    main()
