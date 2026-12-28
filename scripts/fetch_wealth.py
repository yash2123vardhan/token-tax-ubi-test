#!/usr/bin/env python3
"""US household wealth by group since 1989, from the Federal Reserve's Distributional Financial Accounts.

    python scripts/fetch_wealth.py     # writes data/wealth_by_group.csv
"""
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"
URL = "https://www.federalreserve.gov/releases/z1/dataviz/download/zips/dfa.zip"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(URL, headers={"User-Agent": "token-tax-ubi-test (open research project)"})
    with urllib.request.urlopen(req, timeout=180) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    print(z.namelist())
    name = next(n for n in z.namelist() if n.endswith("dfa-networth-levels.csv"))
    df = pd.read_csv(z.open(name))
    print(df.columns.tolist(), df.Category.unique(), df.Date.iloc[-1])
    keep = [c for c in ("Date", "Category", "Net worth", "Household count") if c in df]
    df[keep].to_csv(OUT / "wealth_by_group.csv", index=False)


if __name__ == "__main__":
    main()
