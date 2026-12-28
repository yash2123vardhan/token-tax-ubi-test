"""Data has sources, the model adds up, SQL and the dashboard agree with Python, and the README matches the results."""
import csv
import json
import re
import shutil
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import model as m
import run_sql

STATUS = {"reported", "calculated", "estimate", "not found"}


@pytest.mark.parametrize("name", ["tax_laws", "ubi_cost_inputs", "ai_revenue", "ai_tax_bills", "revenue_actual", "cash_studies", "state_laws",
                                  "other_taxes", "income_tax_top1", "total_tax_rates", "votes", "rich_top10", "taxes_and_benefits", "income_tax_rates", "rates_paid"])
def test_every_row_has_a_source(name):
    for r in csv.DictReader((ROOT / "data" / f"{name}.csv").open()):
        assert r["source_link"].startswith("https://") and r["status"] in STATUS, r


def test_model_by_hand():
    c = replace(m.MIDDLE, ai_world=100, us_share=1.0, elasticity=1.0, avoided=0.0)
    assert m.token_revenue(0.25, c) == pytest.approx(20)  # 25% of sales that shrink from 100 to 80
    assert m.rate_needed(20, c) == pytest.approx(0.25)
    assert m.rate_needed(100, c) is None  # the ceiling can never be reached
    assert m.base_needed(20, 0.25, c) == pytest.approx(100)
    assert m.gross_cost(1000) == pytest.approx(12_000 * m.COST["adults"] / 1e9)


def test_steps_match_the_model():
    s = m.steps().set_index("step").result
    assert s["= net cost a year"] == f"${m.net_cost(500):,.0f}bn" and s["/ 1.10, because buyers buy less"] == f"${m.token_revenue(0.1):,.1f}bn"


def test_paid_and_received_add_up():
    t = m.paid_and_received()
    d = t[t.taxes_paid.notna()]
    assert (100 * d.taxes_paid / d.income - d.tax_rate).abs().max() < 0.15  # printed rate and printed dollars agree
    f = t[t.means_tested.notna()]
    assert (f.income - f.taxes_paid + f.means_tested - f.after_tax_and_benefits).abs().max() <= 100  # rounding
    assert (f.social_insurance + f.means_tested == f.benefits_received).all()
    assert t[t.status == "not found"].tax_rate.isna().all() and set(t.year) == set(range(2019, 2024))


def test_tax_rates_cover_every_year():
    r = pd.read_csv(ROOT / "data" / "income_tax_rates.csv")
    assert r.year.tolist() == list(range(1944, 2027)) and (r.top_rate > r.lowest_rate).all()


def test_votes_are_consistent():
    v = pd.read_csv(ROOT / "data" / "votes.csv").query("status == 'reported'")
    # Party counts can differ from the official total by one or two, because of the Speaker or the Vice President.
    assert ((v.yes_D + v.yes_R + v.yes_O - v.yea).abs() <= 2).all() and ((v.no_D + v.no_R + v.no_O - v.nay).abs() <= 2).all()
    assert set(v.law) <= set(m.laws().law)


def test_sql_matches_python():
    con, o = run_sql.connect(), m.run()
    ask = lambda f: con.sql((ROOT / "sql" / f"{f}.sql").read_text()).df()
    assert ask("01_cost_of_ubi").net_bn.tolist() == pytest.approx(o["cost"].net_bn.tolist(), abs=0.06)
    r = ask("02_token_tax_revenue")
    assert r.raises_bn.tolist() == pytest.approx([m.token_revenue(x / 100) for x in r.rate_pct], abs=0.006)
    assert ask("07_new_taxes_fell_short").shape[0] == len(o["predicted_actual"])
    for f in (ROOT / "sql").glob("*.sql"):
        assert len(ask(f.stem)) > 0


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node")
def test_dashboard_formulas_match_python():
    page = (ROOT / "docs" / "dashboard.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r'id="data">(.*?)</script>', page, re.S)[1])
    js = re.search(r"/\* model:start.*?\*/(.*?)/\* model:end \*/", page, re.S)[1]
    code = f"const D={json.dumps(data)};{js};console.log(JSON.stringify([M.net(500,true),M.raised(.1,1),M.raised(.02,1),M.needed(M.net(500,true),50),M.needed(M.net(500,true),1),M.adult(M.raised(.1,1))]))"
    got = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    c50 = replace(m.MIDDLE, ai_world=m.AI["all_2026"] * 50)
    want = [m.net_cost(500), m.token_revenue(0.1), m.token_revenue(0.02), m.rate_needed(m.net_cost(500), c50), None, m.per_adult_month(m.token_revenue(0.1))]
    assert got[4] is None and [g for g in got if g is not None] == pytest.approx([w for w in want if w is not None])


def test_readme_matches_results():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    o, r = m.run(), json.loads((ROOT / "output" / "results.json").read_text())
    for x in o["cost"].itertuples():
        assert f"| ${x.monthly:,} | ${x.gross_bn:,.0f}bn | ${x.net_bn:,.0f}bn | {x.net_pct_gdp:.1f}% |" in text
    for v in (f"${m.token_revenue(0.1):.0f} billion", f"${r['month_per_adult_10pct']:.2f}", f"{o['rates'].share_paid_by_10pct_tax.iloc[0]:.1f}%", f"{r['best_share_pct']:.1f}%",
              f"{o['breakeven'].query('rate_pct == 10 and monthly == 500').times_2026.iloc[0]:.0f} times"):
        assert v in text, v
    assert m.verdict(o)["claim_a"] == "holds"
    assert len(text.split()) < 900


def test_powerbi_files_are_valid_json():
    files = list((ROOT / "powerbi").rglob("*.json")) + list((ROOT / "powerbi").rglob("*.pbi[pr]"))
    assert len(files) > 15
    for f in files:
        json.loads(f.read_text(encoding="utf-8"))
