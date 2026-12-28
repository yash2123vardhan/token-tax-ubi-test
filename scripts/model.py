#!/usr/bin/env python3
"""Could a tax on AI tokens fund a universal basic income? The model behind every number in this folder.

    python scripts/model.py     # writes output/*.csv and output/results.json

The plan and its limits for being proved wrong are in PLAN.md.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "output"
PAYMENTS = (500, 1000, 1500)  # dollars a month


def values(name: str) -> dict[str, float]:
    return pd.read_csv(DATA / f"{name}.csv").set_index("key").value.astype(float).to_dict()


COST, AI, OTHER = values("ubi_cost_inputs"), values("ai_revenue"), values("other_taxes")
REPLACED = COST["snap"] + COST["credits"] + COST["ssi"] + COST["family"]  # income-tested benefits, $bn
GROWTH_2030 = AI["gartner_2030"] / AI["gartner_2026"]  # forecast growth of a narrower market, applied to all AI revenue


@dataclass(frozen=True)
class Case:
    """Middle case. `source` for each value is in docs/method.md."""

    ai_world: float = AI["all_2026"]          # AI model revenue, $bn a year
    us_share: float = AI["us_share"] / 100    # part a US tax can reach
    elasticity: float = 1.0                   # how much buying falls when the price rises
    avoided: float = 0.10                     # part lost to avoidance
    replaced: float = REPLACED                # benefits the UBI replaces, $bn
    taxed_back: float = 0.141                 # part of the UBI collected back as income tax


MIDDLE = Case()


def gross_cost(monthly: float) -> float:
    return 12 * monthly * COST["adults"] / 1e9


def net_cost(monthly: float, c: Case = MIDDLE) -> float:
    return gross_cost(monthly) * (1 - c.taxed_back) - c.replaced


def tax_base(c: Case = MIDDLE) -> float:
    return c.ai_world * c.us_share


def token_revenue(rate: float, c: Case = MIDDLE) -> float:
    """$bn a year. The tax is passed on to buyers, who then buy less."""
    return rate * tax_base(c) * (1 - c.avoided) * (1 + rate) ** -c.elasticity


def most_it_can_raise(c: Case = MIDDLE) -> float:
    """The ceiling. With elasticity below 1 there is no ceiling, because buyers keep paying."""
    if c.elasticity < 1:
        return float("inf")
    if c.elasticity == 1:
        return tax_base(c) * (1 - c.avoided)  # approached as the rate grows without limit
    return token_revenue(1 / (c.elasticity - 1), c)


def rate_needed(target: float, c: Case = MIDDLE) -> float | None:
    """Smallest rate that raises `target`, or None if no rate can."""
    if target >= most_it_can_raise(c):
        return None
    hi = 1 / (c.elasticity - 1) if c.elasticity > 1 else 1.0
    while token_revenue(hi, c) < target:
        hi *= 2
    lo = 0.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if token_revenue(mid, c) < target else (lo, mid)
    return hi


def base_needed(target: float, rate: float, c: Case = MIDDLE) -> float:
    """Taxable AI revenue at which a given rate raises `target`."""
    return target * (1 + rate) ** c.elasticity / (rate * (1 - c.avoided))


def per_adult_month(total_bn: float) -> float:
    return total_bn * 1e9 / COST["adults"] / 12


def laws() -> pd.DataFrame:
    return pd.read_csv(DATA / "tax_laws.csv")


def run() -> dict[str, pd.DataFrame]:
    gdp = COST["gdp"]
    biggest, t = laws().pct_gdp_first_year.max(), laws()
    peace = t[t.war_period == 0].pct_gdp_first_year.max()
    out = {}
    out["cost"] = pd.DataFrame([{"monthly": m, "gross_bn": gross_cost(m), "net_bn": net_cost(m), "gross_pct_gdp": 100 * gross_cost(m) / gdp,
                                 "net_pct_gdp": 100 * net_cost(m) / gdp, "times_1942_act": 100 * net_cost(m) / gdp / biggest,
                                 "times_largest_other_act": 100 * net_cost(m) / gdp / peace} for m in PAYMENTS])
    bases = {"2026": 1.0, "2030 forecast": GROWTH_2030, "10 times 2026": 10.0, "50 times 2026": 50.0, "100 times 2026": 100.0}
    out["rates"] = pd.DataFrame([{"ai_revenue": name, "multiple": k, "taxable_bn": tax_base(c), "monthly": m,
                                  "rate_needed_pct": None if (r := rate_needed(net_cost(m), c)) is None else 100 * r,
                                  "share_paid_by_10pct_tax": 100 * token_revenue(0.10, c) / net_cost(m)}
                                 for name, k in bases.items() for c in [replace(MIDDLE, ai_world=AI["all_2026"] * k)] for m in PAYMENTS])
    tests = {"AI revenue: 2030 forecast, 10 times 2026": ("ai_world", AI["all_2026"] * GROWTH_2030, AI["all_2026"] * 10),
             "US share: 50%, 100%": ("us_share", 0.5, 1.0), "Price sensitivity: 2.0, 0.5": ("elasticity", 2.0, 0.5),
             "Avoidance: 30%, none": ("avoided", 0.3, 0.0), "Benefits replaced: none, also half of Social Security": ("replaced", 0.0, REPLACED + COST["social_security"] * 0.5),
             "Taxed back: none, 25%": ("taxed_back", 0.0, 0.25)}
    share = lambda c: 100 * token_revenue(0.10, c) / net_cost(500, c)
    out["sensitivity"] = pd.DataFrame([{"assumption": n, "middle_share_pct": share(MIDDLE), "low_share_pct": share(replace(MIDDLE, **{f: a})),
                                        "high_share_pct": share(replace(MIDDLE, **{f: b}))} for n, (f, a, b) in tests.items()])
    out["breakeven"] = pd.DataFrame([{"rate_pct": 100 * r, "monthly": m, "taxable_needed_bn": base_needed(net_cost(m), r),
                                      "times_2026": base_needed(net_cost(m), r) / tax_base(), "pct_gdp": 100 * base_needed(net_cost(m), r) / gdp}
                                     for r in (0.02, 0.05, 0.10) for m in PAYMENTS])
    w = pd.read_csv(DATA / "wealth_by_group.csv")
    top = w[(w.Date == w.Date.max()) & (w.Category == "TopPt1")]["Net worth"].iloc[0] / 1000
    options = {"Token tax, 2% (H.R. 10044 today)": token_revenue(0.02), "Token tax, 10%": token_revenue(0.10),
               "Token tax, 10%, 2030 forecast": token_revenue(0.10, replace(MIDDLE, ai_world=AI["all_2026"] * GROWTH_2030)),
               "Carbon tax, $25 a ton": OTHER["carbon25"], "Sanders AI fund, his own estimate": OTHER["ai_fund"],
               "2% yearly wealth tax on the top 0.1%, 30% avoided": 0.02 * top * 0.7, "Value-added tax, 5%": OTHER["vat5"]}
    out["options"] = pd.DataFrame([{"option": k, "raises_bn": v, "share_of_500_ubi_pct": 100 * v / net_cost(500), "per_adult_month": per_adult_month(v)}
                                   for k, v in options.items()])
    out["steps"] = steps()
    out["paid_and_received"] = paid_and_received()[["year", "income_group", "income", "taxes_paid", "benefits_received", "tax_rate", "received_pct", "per_dollar_paid", "status"]]
    p = pd.read_csv(DATA / "revenue_actual.csv")
    out["predicted_actual"] = p.assign(actual_pct_of_predicted=100 * p.actual / p.predicted)[["tax", "year", "predicted", "actual", "actual_pct_of_predicted", "like_for_like"]]
    return out


def steps(monthly: float = 500, rate: float = 0.10, c: Case = MIDDLE) -> pd.DataFrame:
    """The whole calculation, one line at a time, saying where each number comes from."""
    gross, usd, after_avoid = gross_cost(monthly), tax_base(c), rate * tax_base(c) * (1 - c.avoided)
    rows = [("Cost", "Adults in the US", f"{COST['adults'] / 1e6:.1f} million", "Official figure", "Census, July 2025"),
            ("Cost", f"x ${monthly:,} x 12 months", f"${gross:,.0f}bn", "Arithmetic", "Total cost"),
            ("Cost", f"- {100 * c.taxed_back:.1f}% comes back as income tax", f"-${gross * c.taxed_back:,.0f}bn", "Assumption", "Uses the average income tax rate in 2023, from the IRS"),
            ("Cost", "- benefits it replaces", f"-${c.replaced:,.0f}bn", "Assumption", "Amounts are CBO's for 2026. Which benefits to replace is this project's choice"),
            ("Cost", "= net cost a year", f"${net_cost(monthly, c):,.0f}bn", "Arithmetic", ""),
            ("Tax", "AI model revenue, world, 2026", f"${c.ai_world:,.0f}bn", "Estimate", "One analyst, Linley Gwennap. No official figure exists"),
            ("Tax", f"x {100 * c.us_share:.0f}% taxable in the US", f"${usd:,.0f}bn", "Assumption", "Anthropic's US share, used for every company"),
            ("Tax", f"x {100 * rate:.0f}% tax", f"${rate * usd:,.1f}bn", "Test rate", "Chosen to give the tax a fair chance. H.R. 10044 starts at 2%"),
            ("Tax", f"- {100 * c.avoided:.0f}% avoided", f"${after_avoid:,.1f}bn", "Assumption", "0% and 30% are also tested"),
            ("Tax", f"/ {1 + rate:.2f}, because buyers buy less", f"${token_revenue(rate, c):,.1f}bn", "Assumption", "Based on price studies"),
            ("Tax", "Share of the net cost paid", f"{100 * token_revenue(rate, c) / net_cost(monthly, c):.1f}%", "Arithmetic", ""),
            ("Check", f"{100 * rate:.0f}% of ALL world AI revenue, with none of the tax assumptions", f"${rate * c.ai_world:,.1f}bn", "Arithmetic", f"Pays {100 * rate * c.ai_world / net_cost(monthly, c):.1f}% of the net cost, so the answer does not depend on them")]
    return pd.DataFrame(rows, columns=["part", "step", "result", "kind", "basis"])


def paid_and_received() -> pd.DataFrame:
    """Federal taxes paid and benefits received per household, as % of income before both."""
    t = pd.read_csv(DATA / "taxes_and_benefits.csv")
    t["received_pct"] = 100 * t.benefits_received / t.income
    t["per_dollar_paid"] = t.benefits_received / t.taxes_paid
    return t


def verdict(o: dict[str, pd.DataFrame]) -> dict:
    """Claim A, judged by the limits set in PLAN.md before the results were known."""
    r = o["rates"][(o["rates"].monthly == 500) & o["rates"].ai_revenue.isin(["2026", "2030 forecast"])]
    best = float(r.share_paid_by_10pct_tax.max())
    return {"claim_a": "wrong" if best >= 100 else "weaker" if best >= 25 else "holds", "best_share_pct": best}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    o = run()
    for name, df in o.items():
        df.round(4).to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n")
        print(f"\n== {name}\n{df.round(2).to_string(index=False)}")
    res = {**verdict(o), "tax_base_2026_bn": tax_base(), "ceiling_2026_bn": most_it_can_raise(), "revenue_10pct_bn": token_revenue(0.1),
           "revenue_2pct_bn": token_revenue(0.02), "month_per_adult_10pct": per_adult_month(token_revenue(0.1)), "growth_2030": GROWTH_2030,
           "replaced_bn": REPLACED, "net_500_bn": net_cost(500), "gross_500_bn": gross_cost(500),
           "rate_if_buyers_barely_react_pct": 100 * rate_needed(net_cost(500), replace(MIDDLE, elasticity=0.5)),
           "vat_plus_wealth_share_pct": float(o["options"].set_index("option").share_of_500_ubi_pct.iloc[-2:].sum())}
    (OUT / "results.json").write_text(json.dumps({k: round(v, 4) if isinstance(v, float) else v for k, v in res.items()}, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
