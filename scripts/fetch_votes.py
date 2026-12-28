#!/usr/bin/env python3
"""Party votes on past tax laws, from Voteview (UCLA). Writes data/votes.csv.

    python scripts/fetch_votes.py

Counts votes actually cast by party on the final recorded vote for each law.
"""
import io
import time
import urllib.request
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"
BASE = "https://voteview.com/static/data/out"
LAWS = [  # law, congress, bill, date signed
    ("Revenue Act of 1940", 76, "HR10039", "1940-06-25"), ("Second Revenue Act of 1940", 76, "HR10413", "1940-10-08"),
    ("Revenue Act of 1941", 77, "HR5417", "1941-09-20"), ("Revenue Act of 1942", 77, "HR7378", "1942-10-21"),
    ("Current Tax Payment Act of 1943", 78, "HR2570", "1943-06-09"), ("Revenue Act of 1943", 78, "HR3687", "1944-02-25"),
    ("Revenue Act of 1950", 81, "HR8920", "1950-09-23"), ("Excess Profits Tax of 1950", 81, "HR9827", "1951-01-03"),
    ("Revenue Act of 1951", 82, "HR4473", "1951-10-20"), ("Tax Adjustment Act of 1966", 89, "HR12752", "1966-03-15"),
    ("Revenue and Expenditure Control Act of 1968", 90, "HR15414", "1968-06-28"), ("Tax Reform Act of 1969", 91, "HR13270", "1969-12-30"),
    ("Crude Oil Windfall Profit Tax Act of 1980", 96, "HR3919", "1980-04-02"),
    ("Tax Equity and Fiscal Responsibility Act of 1982", 97, "HR4961", "1982-09-03"),
    ("Social Security Amendments of 1983", 98, "HR1900", "1983-04-20"), ("Deficit Reduction Act of 1984", 98, "HR4170", "1984-07-18"),
    ("Tax Reform Act of 1986", 99, "HR3838", "1986-10-22"), ("Omnibus Budget Reconciliation Act of 1987", 100, "HR3545", "1987-12-22"),
    ("Omnibus Budget Reconciliation Act of 1990", 101, "HR5835", "1990-11-05"),
    ("Omnibus Budget Reconciliation Act of 1993", 103, "HR2264", "1993-08-10"),
    ("Patient Protection and Affordable Health Care Act of 2010", 111, "HR3590", "2010-03-23")]
PARTY = {100: "D", 200: "R"}


def get(path: str) -> pd.DataFrame:
    for i in range(4):
        try:
            req = urllib.request.Request(f"{BASE}/{path}", headers={"User-Agent": "token-tax-ubi-test (open research project)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return pd.read_csv(io.BytesIO(r.read()), low_memory=False)
        except OSError:
            if i == 3:
                raise
            time.sleep(5 * (i + 1))


# Final recorded vote on each law, picked by hand from all roll calls near the signing date: (House, Senate).
# None means no recorded final vote was found, usually because it passed by voice vote.
FINAL = {
    "Revenue Act of 1940": (176, 222), "Second Revenue Act of 1940": (None, 254), "Revenue Act of 1941": (59, 77),
    "Revenue Act of 1942": (140, 174), "Current Tax Payment Act of 1943": (44, 45), "Revenue Act of 1943": (106, 158),
    "Revenue Act of 1950": (263, None), "Excess Profits Tax of 1950": (266, None), "Revenue Act of 1951": (107, 184),
    "Tax Adjustment Act of 1966": (221, 284), "Revenue and Expenditure Control Act of 1968": (357, 468),
    "Tax Reform Act of 1969": (175, 244), "Crude Oil Windfall Profit Tax Act of 1980": (800, 575),
    "Tax Equity and Fiscal Responsibility Act of 1982": (642, 834), "Social Security Amendments of 1983": (43, 54),
    "Deficit Reduction Act of 1984": (743, 532), "Tax Reform Act of 1986": (818, 677),
    "Omnibus Budget Reconciliation Act of 1987": (485, 419), "Omnibus Budget Reconciliation Act of 1990": (871, 638),
    "Omnibus Budget Reconciliation Act of 1993": (391, 247), "Patient Protection and Affordable Health Care Act of 2010": (1150, 396)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows, cache = [], {}
    for law, cong, bill, signed in LAWS:
        for (ch, name), roll in zip((("H", "House"), ("S", "Senate")), FINAL[law]):
            if (cong, ch) not in cache:
                cache[cong, ch] = [get(f"{kind}/{ch}{cong:03d}_{kind}.csv") for kind in ("rollcalls", "votes", "members")]
                time.sleep(1)
            rc, votes, mem = cache[cong, ch]
            seats = mem[mem.chamber == name].drop_duplicates("icpsr").party_code
            base = {"law": law, "bill": bill, "signed": signed, "chamber": name, "congress": cong,
                    "majority": "Democratic" if (seats == 100).sum() > (seats == 200).sum() else "Republican"}
            if roll is None:
                rows.append({**base, "status": "not found", "source_link": "https://voteview.com/data"})
                continue
            r = rc[rc.rollnumber == roll].iloc[0]
            v = votes[votes.rollnumber == roll].merge(mem[["icpsr", "party_code"]].drop_duplicates("icpsr"), on="icpsr")
            v["p"] = v.party_code.map(PARTY).fillna("O")
            n = {f"{k}_{p}": int(((v.p == p) & (v.cast_code == code)).sum())  # votes cast only: no pairs or announcements
                 for k, code in (("yes", 1), ("no", 6)) for p in "DRO"}
            rows.append({**base, "roll": roll, "vote_date": r.date, **n, "yea": int(r.yea_count), "nay": int(r.nay_count),
                         "status": "reported", "source_link": f"https://voteview.com/rollcall/R{ch}{cong:03d}{roll:04d}"})
    df = pd.DataFrame(rows)
    for c in ("roll", "yes_D", "yes_R", "yes_O", "no_D", "no_R", "no_O", "yea", "nay"):
        df[c] = df[c].astype("Int64")
    df.to_csv(OUT / "votes.csv", index=False)
    print(df.to_string())


if __name__ == "__main__":
    main()
