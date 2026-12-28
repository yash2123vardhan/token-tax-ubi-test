#!/usr/bin/env python3
"""Put the data into the dashboard page: docs/dashboard.html, one file that works on its own.

    python scripts/build_dashboard.py
"""
import json

import pandas as pd

import model as m

NAMES = {"TopPt1": "Richest 0.1%", "RemainingTop1": "Rest of top 1%", "Next9": "Next 9%", "Next40": "Next 40%", "Bottom50": "Bottom half"}


num = lambda v: None if pd.isna(v) else round(float(v), 1)


def data() -> dict:
    o, c = m.run(), m.MIDDLE
    v = pd.read_csv(m.DATA / "votes.csv").query("chamber == 'House' and status == 'reported'").set_index("law")
    pct = lambda law, p: None if law not in v.index else round(100 * float(v.loc[law, f"yes_{p}"]) / float(v.loc[law, f"yes_{p}"] + v.loc[law, f"no_{p}"]))
    w = pd.read_csv(m.DATA / "wealth_by_group.csv").pivot(index="Date", columns="Category", values="Net worth")
    g = w / w.iloc[0]
    short = {"Sanders AI fund, his own estimate": "Sanders AI fund (his claim)", "2% yearly wealth tax on the top 0.1%, 30% avoided": "2% wealth tax, top 0.1%"}
    opts = [[short.get(r.option, r.option), round(r.raises_bn, 1)] for r in o["options"].itertuples() if "Token" not in r.option]
    bills = pd.read_csv(m.DATA / "ai_tax_bills.csv")
    return {"in": {"adults": m.COST["adults"], "ai_world": c.ai_world, "us_share": c.us_share, "avoided": c.avoided, "replaced": c.replaced,
                   "taxed_back": c.taxed_back, "net500gdp": round(100 * m.net_cost(500) / m.COST["gdp"], 2)},
            "options": opts, "rich": json.loads((m.DATA / "rich_top10.json").read_text()),
            "wealth": {"dates": list(w.index), "groups": [{"k": NAMES[k], "v": [round(x, 2) for x in g[k]]} for k in NAMES]},
            "laws": [[r.law, r.year, r.president_party, r.pct_gdp_first_year, pct(r.law, "D"), pct(r.law, "R")] for r in m.laws().itertuples()],
            "rates": pd.read_csv(m.DATA / "total_tax_rates.csv")[["group", "rate"]].values.tolist(),
            "paid": [{"y": r.year, "g": r.income_group, "tax": num(r.tax_rate), "paid": num(r.taxes_paid), "got": num(r.benefits_received), "gotp": num(r.received_pct)}
                     for r in sorted(m.paid_and_received().itertuples(), key=lambda r: (["Middle fifth", "Richest fifth", "Top 1%"].index(r.income_group), r.year))],
            "top": pd.read_csv(m.DATA / "income_tax_rates.csv").query("year >= 1945")[["year", "top_rate", "lowest_rate"]].astype(object).values.tolist(),
            "burden": pd.read_csv(m.DATA / "rates_paid.csv")[["income_group", "period", "rate"]].values.tolist(),
            "steps": m.steps()[["step", "result", "kind", "basis"]].values.tolist(),
            "bills": bills[["bill", "sponsor", "tax", "rate", "money_for", "cash_to_everyone"]].values.tolist()}


def main() -> None:
    page = (m.ROOT / "scripts" / "dashboard_template.html").read_text(encoding="utf-8")
    text = json.dumps(data(), separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    out = m.ROOT / "docs" / "dashboard.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page.replace("__DATA__", text), encoding="utf-8")
    print(out, len(text) // 1000, "kB of data")


if __name__ == "__main__":
    main()
