#!/usr/bin/env python3
"""Draw every chart from the data and model output.

    python scripts/charts.py            # all charts
    python scripts/charts.py --live     # only the 10 richest (daily job)
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

import model as m

INK, SOFT, GRID = "#191919", "#666666", "#e7e7e7"
BLUE, ORANGE, RED, GRAY = "#257de0", "#f47230", "#ec4647", "#b8b8b8"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.edgecolor": GRID, "text.color": INK, "axes.labelcolor": SOFT,
                     "xtick.color": SOFT, "ytick.color": INK, "axes.axisbelow": True, "text.parse_math": False})


def start(title: str, sub: str, size=(9.5, 5.4), **kw):
    fig, ax = plt.subplots(figsize=size, **kw)
    fig.text(0.015, 0.965, title, fontsize=13.5, weight="bold", va="top")
    fig.text(0.015, 0.905, sub, fontsize=10, color=SOFT, va="top")
    for a in np.atleast_1d(ax).flat:
        a.spines[["top", "right", "left", "bottom"]].set_visible(False)
        a.tick_params(length=0)
    return fig, ax


def save(fig, name: str, source: str, top=0.86, bottom=0.05) -> None:
    fig.text(0.015, 0.018, source, fontsize=8.5, color=SOFT)
    fig.tight_layout(rect=(0.005, bottom, 0.99, top))
    fig.savefig(m.OUT / f"{name}.png", dpi=160, facecolor="white")
    plt.close(fig)


def cost(o) -> None:
    t = m.laws().sort_values("pct_gdp_first_year", ascending=False)
    rows = [(f"UBI of ${r.monthly:,.0f} a month, net cost", r.net_pct_gdp, ORANGE) for r in o["cost"].itertuples()]
    pick = pd.concat([t[t.war_period == 1].head(2), t[t.war_period == 0].head(3), t[t.year == 1993]])
    rows += [(f"{r.law.replace('Tax Equity and Fiscal Responsibility Act', 'Tax Equity Act').replace('Revenue and Expenditure Control Act', 'Revenue Control Act').replace('Omnibus Budget Reconciliation Act', 'Budget Act')}"
              + (" (war)" if r.war_period else ""), r.pct_gdp_first_year, BLUE) for r in pick.itertuples()]
    rows += [("Token tax of 10%, all AI revenue", 100 * m.token_revenue(0.1) / m.COST["gdp"], RED)]
    rows.sort(key=lambda r: r[1])
    fig, ax = start("A 10% token tax is tiny beside the cost of any UBI", "Share of the US economy (GDP), %. Tax laws: government estimate for the first year")
    ax.barh([r[0] for r in rows], [r[1] for r in rows], color=[r[2] for r in rows], height=0.62)
    for i, r in enumerate(rows):
        ax.text(r[1] + 0.12, i, f"{r[1]:.2f}" if r[1] < 0.1 else f"{r[1]:.1f}", va="center")
    for c, l in ((ORANGE, "UBI cost"), (BLUE, "Past tax increase"), (RED, "Token tax")):
        ax.bar(0, 0, color=c, label=l)
    ax.legend(frameon=False, loc="lower right")
    ax.set_xticks([])
    ax.set_xlim(0, 13.5)
    save(fig, "01_cost_vs_past_taxes", "Sources: Census, CBO, US Treasury, Linley Gwennap. UBI cost is after replaced benefits and income tax. Middle case.")


def heatmap(o) -> None:
    r = o["rates"]
    cols = list(dict.fromkeys(r.ai_revenue))
    z = r.pivot(index="monthly", columns="ai_revenue", values="rate_needed_pct")[cols]
    fig, ax = start("Even with 10 times today's AI revenue, no token tax rate pays for a UBI", "Tax rate needed, by size of UBI and of AI revenue. Middle case", (9.5, 4.3))
    cmap = LinearSegmentedColormap.from_list("b", ["#cce3fd", "#257de0", "#0e3d7e"])
    for i, pay in enumerate(z.index):
        for j, c in enumerate(cols):
            v = z.loc[pay, c]
            none = pd.isna(v)
            shade = "#f1f1f1" if none else cmap(min(1, np.log10(v / 10) / 1.9))
            ax.add_patch(plt.Rectangle((j + 0.02, i + 0.03), 0.96, 0.94, color=shade))
            dark = not none and v > 35
            ax.text(j + 0.5, i + 0.5, "No rate\nis enough" if none else f"{v:,.0f}%", ha="center", va="center", color="white" if dark else SOFT if none else INK,
                    fontsize=10 if none else 13, weight="normal" if none else "bold")
    ax.set_xlim(0, len(cols)), ax.set_ylim(0, 3)
    ax.set_xticks(np.arange(len(cols)) + 0.5, [f"{c}\n(${r[r.ai_revenue == c].taxable_bn.iloc[0]:,.0f}bn taxable)" for c in cols], color=INK)
    ax.set_yticks(np.arange(3) + 0.5, [f"${p:,} a month" for p in z.index])
    save(fig, "02_rate_needed", "Assumes the tax is passed on to buyers, 10% is avoided and 71% of world AI revenue is taxable in the US.", 0.83, 0.06)


def predicted(o) -> None:
    p = o["predicted_actual"].sort_values("actual_pct_of_predicted", ascending=False)
    fig, ax = start("Four of these five new taxes raised less than predicted", "Actual revenue as % of the prediction for the same period", (9.5, 4.4))
    ax.barh([f"{r.tax} ({r.year})" + ("" if r.like_for_like == "yes" else "*") for r in p.itertuples()], p.actual_pct_of_predicted,
            color=[BLUE if x == "yes" else GRAY for x in p.like_for_like], height=0.55)
    ax.axvline(100, color=INK, lw=1.2, ls="--")
    ax.text(101, -0.72, "As predicted", fontsize=9.5, color=SOFT)
    for i, v in enumerate(p.actual_pct_of_predicted):
        ax.text(v + 1.5, i, f"{v:.0f}%", va="center")
    ax.set_xticks([])
    ax.set_xlim(0, 190), ax.set_ylim(-0.9, 4.5)
    save(fig, "03_predicted_vs_actual", "* Prediction is net and actual is gross, so not like for like. Not a random sample: shortfalls get written about more.\n"
         "Sources: CRS, TIGTA, Tax Foundation, Tax Notes, GAO.", 0.84, 0.1)


def parties() -> None:
    t = m.laws()
    v = pd.read_csv(m.DATA / "votes.csv").query("chamber == 'House' and status == 'reported'").merge(t[["law", "year"]], on="law")
    v["D"], v["R"] = 100 * v.yes_D / (v.yes_D + v.no_D), 100 * v.yes_R / (v.yes_R + v.no_R)
    fig, (a, b) = start("Big tax increases often won most of both parties. None has since 1986", "Every major increase from 1940 to 2012 in the Treasury series", (9.5, 6.6), nrows=2, sharex=True,
                        gridspec_kw={"height_ratios": [1, 1.25]})
    x = t.year + t.groupby("year").cumcount() * 0.9
    a.bar(x, t.pct_gdp_first_year, width=0.8, color=[BLUE if p == "Democratic" else RED for p in t.president_party])
    a.set_title("Size, % of GDP in the first year, by party of the president", loc="left", fontsize=10.5)
    a.annotate("1942: 5.0%", (1942, 5.04), (1944, 4.6), color=SOFT)
    for y, g in v.groupby("year"):
        for r in g.itertuples():
            b.plot([y, y], [r.D, r.R], color=GRID, lw=2, zorder=1)
    b.scatter(v.year, v.D, s=52, color=BLUE, label="Democrats", zorder=3, edgecolor="white")
    b.scatter(v.year, v.R, s=52, color=RED, label="Republicans", zorder=3, edgecolor="white", marker="D")
    b.axhline(50, color=SOFT, lw=0.8, ls=":")
    b.set_title("Share of each party voting yes in the House, %", loc="left", fontsize=10.5)
    b.set_ylim(-6, 107)
    b.set_yticks([0, 50, 100])
    b.legend(frameon=False, loc="lower left", ncols=2)
    for ax in (a, b):
        ax.grid(axis="y", color=GRID)
        ax.tick_params(axis="y", labelcolor=SOFT)
    b.tick_params(axis="x", labelcolor=INK)
    save(fig, "04_parties_and_tax_increases", "Sources: US Treasury Working Paper 81; Voteview. One law has no recorded House vote.", 0.88, 0.04)


def cash() -> None:
    s = pd.read_csv(m.DATA / "cash_studies.csv")
    fig, axes = start("Cash reduced work in US trials. Elsewhere the effect is unclear", "Effect on work, with 95% ranges where the study gives them", (9.5, 5.2), nrows=2, gridspec_kw={"height_ratios": [2, 5]})
    for ax, unit, title in zip(axes, ("percentage points", "percent of control group"), ("Having a job or taking part in work, percentage points", "Hours or days worked, % of the comparison group")):
        g = s[s.unit == unit].iloc[::-1].reset_index(drop=True)
        ax.axvline(0, color=INK, lw=1)
        for i, r in g.iterrows():
            c = ORANGE if r.kind in ("UBI", "universal dividend") else BLUE
            if pd.notna(r.low95):
                ax.plot([r.low95, r.high95], [i, i], color=c, lw=3, solid_capstyle="round", alpha=0.45)
            ax.scatter(r.effect, i, s=70, color=c, zorder=3, edgecolor="white")
            ax.text(18.5, i, f"{r.effect:+.1f}" + ("" if pd.notna(r.low95) else " (no range)"), va="center", ha="right")
        ax.set_yticks(range(len(g)), [f"{r.study}\n{r.kind}" for r in g.itertuples()], fontsize=9)
        ax.set_xlim(-19, 19), ax.set_ylim(-0.6, len(g) - 0.4)
        ax.set_title(title, loc="left", fontsize=10.5)
        ax.grid(axis="x", color=GRID)
    axes[0].scatter([], [], color=ORANGE, label="Everyone gets it")
    axes[0].scatter([], [], color=BLUE, label="Some people get it")
    axes[0].legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, -0.1), fontsize=9)
    save(fig, "05_cash_and_work", "The studies differ in amount, length, people and country, so they are not averaged. Sources: see data/cash_studies.csv.", 0.87, 0.04)


def richest() -> None:
    r = pd.read_csv(m.DATA / "rich_top10.csv")
    day, then = pd.Timestamp(r.now_date[0]), pd.Timestamp("2020-03-18")
    total = r.now_bn.sum() - r.then_bn.sum()
    complete = r.then_bn.notna().all()
    title = f"The 10 richest people are ${total / 1000:.1f} trillion richer than in March 2020" if complete else "The 10 richest people, now and in March 2020"
    fig, ax = start(title, f"Estimated wealth, $ billion. Updated daily: {day:%-d %B %Y}", (10.5, 6))
    x = np.arange(len(r))
    ax.bar(x - 0.2, r.then_bn.fillna(0), 0.38, color=GRAY, label=f"{then:%-d %B %Y}")
    ax.bar(x + 0.2, r.now_bn, 0.38, color=ORANGE, label=f"{day:%-d %B %Y}")
    pad = r.now_bn.max() * 0.012
    for i, p in r.iterrows():
        ax.text(i - 0.2, (0 if pd.isna(p.then_bn) else p.then_bn) + pad, "n/a" if pd.isna(p.then_bn) else f"{p.then_bn:.0f}", ha="center", color=SOFT, fontsize=9.5)
        ax.text(i + 0.2, p.now_bn + pad, f"{p.now_bn:,.0f}", ha="center", weight="bold", fontsize=10)
    ax.set_xticks(x, [n.replace(" ", "\n", 1) for n in r.name], color=INK)
    ax.set_yticks([])
    ax.legend(frameon=False, loc="upper right", fontsize=11)
    save(fig, "06_ten_richest", "March 2020 was near the bottom of a market crash, which makes the growth look larger. Wealth is mostly shares, not income.\n"
         "Not adjusted for inflation. Source: Forbes real-time list, through komed3/rtb-api (free, MIT licence).", 0.87, 0.08)


def wealth() -> None:
    w = pd.read_csv(m.DATA / "wealth_by_group.csv").pivot(index="Date", columns="Category", values="Net worth")
    names = {"TopPt1": "Richest 0.1%", "RemainingTop1": "Rest of the top 1%", "Next9": "Next 9%", "Next40": "Next 40%", "Bottom50": "Bottom half"}
    g = w / w.iloc[0]
    fig, (a, b) = start("The wealth of the richest 0.1% grew fastest. The top 1% also pay more of the income tax", "Left: US household wealth, times its 1989 level. Right: the top 1%", (11, 5.4), ncols=2, gridspec_kw={"width_ratios": [1.6, 1]})
    x = [int(d[:4]) + (int(d[-1]) - 1) / 4 for d in w.index]
    col = {"TopPt1": ORANGE, "RemainingTop1": "#8a8a8a", "Next9": "#8a8a8a", "Next40": "#8a8a8a", "Bottom50": BLUE}
    ends = sorted((g[k].iloc[-1], k) for k in names)
    y = [e[0] for e in ends]
    for i in range(1, len(y)):
        y[i] = max(y[i], y[i - 1] + 0.75)
    for (v, k), yy in zip(ends, y):
        a.plot(x, g[k], color=col[k], lw=2.4 if k in ("TopPt1", "Bottom50") else 1.3)
        a.text(x[-1] + 0.5, yy, f"{names[k]}: {v:.1f}x", va="center", fontsize=9.5)
    a.set_xlim(1989, 2042), a.set_xticks([1990, 2000, 2010, 2020]), a.set_ylim(0, 15)
    a.grid(axis="y", color=GRID), a.tick_params(axis="y", labelcolor=SOFT)
    t = pd.read_csv(m.DATA / "income_tax_top1.csv").set_index("year").loc[[2001, 2023]]
    for i, (c, lab, color) in enumerate((("top1_share_income", "Share of income", GRAY), ("top1_share_income_tax", "Share of income tax", ORANGE))):
        b.bar(np.arange(2) + (i - 0.5) * 0.4, t[c].astype(float), 0.37, color=color, label=lab)
        for j, v in enumerate(t[c].astype(float)):
            b.text(j + (i - 0.5) * 0.4, v + 0.8, f"{v:.0f}%", ha="center")
    b.set_xticks([0, 1], ["2001", "2023"], color=INK), b.set_yticks([]), b.set_ylim(0, 50)
    b.legend(frameon=False, loc="upper left", fontsize=9.5)
    save(fig, "07_wealth_and_tax", "Not adjusted for inflation. The people in each group change over time. Income tax only: it leaves out payroll, sales and other taxes.\n"
         "Sources: Federal Reserve Distributional Financial Accounts (2026 Q3); IRS through the Tax Foundation.", 0.87, 0.09)


def paid_received(o) -> None:
    t = o["paid_and_received"]
    raw = pd.read_csv(m.DATA / "taxes_and_benefits.csv").query("year == 2021").set_index("income_group")
    keep, times = raw.after_tax_and_benefits, raw.after_tax_and_benefits["Top 1%"] / raw.after_tax_and_benefits["Middle fifth"]
    fig = plt.figure(figsize=(12, 10.4))
    ax = fig.subplot_mosaic("aaaa..bbbbbb\ncccccdddeeee", height_ratios=[1.45, 1])
    a, b, c_, d_, e = (ax[k] for k in "abcde")
    fig.text(0.015, 0.982, f"The top 1% pay a higher federal tax rate, and still keep about {times:.0f} times what the middle fifth keeps", fontsize=13.5, weight="bold", va="top")
    fig.text(0.015, 0.947, "US households. Top: federal tax and benefits, % of income before federal tax and means-tested benefits. Bottom: who has more", fontsize=10, color=SOFT, va="top")
    for x in ax.values():
        x.spines[["top", "right", "left", "bottom"]].set_visible(False)
        x.tick_params(length=0)
    for g, c in (("Top 1%", ORANGE), ("Richest fifth", GRAY), ("Middle fifth", BLUE)):
        d = t[(t.income_group == g) & t.tax_rate.notna()]
        a.plot(d.year, d.tax_rate, color=c, lw=2.4, marker="o", ms=7, mec="white")
        a.text(2022.12, d.tax_rate.iloc[-1], f"{g}\n{d.tax_rate.iloc[-1]:.1f}%", va="center", fontsize=10)
        a.text(2019, d.tax_rate.iloc[0] + 1.3, f"{d.tax_rate.iloc[0]:.0f}%", ha="center", fontsize=9.5, color=SOFT)
    a.set_title("Federal tax paid, 2019 to 2022", loc="left", fontsize=11)
    a.set_xlim(2018.8, 2023.4), a.set_ylim(0, 36), a.set_xticks([2019, 2020, 2021, 2022]), a.set_yticks([0, 10, 20, 30])
    a.grid(axis="y", color=GRID), a.tick_params(axis="y", labelcolor=SOFT)
    a.text(2020.5, 3.6, "Pandemic payments\ncut the middle's tax", ha="center", va="center", fontsize=9, color=SOFT)
    d = t[t.benefits_received.notna()].copy()
    d["k"] = d.income_group.map({"Middle fifth": 0, "Richest fifth": 1, "Top 1%": 2})
    d, y, ticks = d.sort_values(["k", "year"]), 0.0, []
    for r in d.itertuples():
        for off, pct, usd, c in ((0, r.tax_rate, r.taxes_paid, ORANGE), (0.4, r.received_pct, r.benefits_received, BLUE)):
            b.barh(y + off, pct, 0.37, color=c)
            b.text(pct + 0.5, y + off, f"{pct:.1f}%  (${usd:,.0f})", va="center", fontsize=9.5)
        ticks.append((y + 0.2, f"{r.income_group}\n{r.year}"))
        y += 1.15
    b.set_yticks([q for q, _ in ticks], [s for _, s in ticks]), b.set_xticks([]), b.set_xlim(0, 41), b.set_ylim(y - 0.4, -0.35)
    b.set_title("Per household", loc="left", fontsize=11)
    b.barh(-9, 0, color=ORANGE, label="Federal tax paid"), b.barh(-9, 0, color=BLUE, label="Benefits received")
    b.legend(frameon=False, loc="lower right", bbox_to_anchor=(1.01, 0.985), ncols=2, fontsize=10)
    groups = ["Middle fifth", "Richest fifth", "Top 1%"]
    for i, (col, lab, color) in enumerate(((raw.income, "Before", GRAY), (keep, "After federal tax and means-tested benefits", BLUE))):
        for j, g in enumerate(groups):
            v = col[g]
            c_.bar(j + (i - 0.5) * 0.4, v, 0.37, color=color, label=lab if j == 0 else None)
            c_.text(j + (i - 0.5) * 0.4, v + 60000, f"${v / 1e6:.1f}m" if v >= 1e6 else f"${v / 1000:,.0f}k", ha="center", fontsize=9.5)
    c_.set_xticks(range(3), groups, color=INK), c_.set_yticks([]), c_.set_ylim(0, 4100000)
    c_.set_title("Average income per household, 2021", loc="left", fontsize=11)
    c_.legend(frameon=False, loc="upper left", fontsize=9)
    w = pd.read_csv(m.DATA / "wealth_by_group.csv")
    quarter = w.Date.max()
    w = w[w.Date == quarter].set_index("Category")["Net worth"]
    for j, (v, color) in enumerate((((w.TopPt1 + w.RemainingTop1) / w.sum(), ORANGE), (w.Bottom50 / w.sum(), BLUE))):
        d_.bar(j, 100 * v, 0.6, color=color)
        d_.text(j, 100 * v + 0.6, f"{100 * v:.0f}%" if v > 0.1 else f"{100 * v:.1f}%", ha="center")
    d_.set_xticks([0, 1], ["Top 1%", "Bottom half"], color=INK), d_.set_yticks([]), d_.set_ylim(0, 37)
    d_.set_title(f"Share of all wealth, {quarter.replace(':', ' ')}", loc="left", fontsize=11)
    sh = pd.read_csv(m.DATA / "top1_share.csv")
    for i, (col, lab, color) in enumerate((("before_transfers_and_taxes", "Before", GRAY), ("after_transfers_and_taxes", "After transfers and taxes", ORANGE))):
        e.bar(np.arange(2) + (i - 0.5) * 0.4, sh[col], 0.37, color=color, label=lab)
        for j, v in enumerate(sh[col]):
            e.text(j + (i - 0.5) * 0.4, v + 0.4, f"{v:.0f}%", ha="center")
    e.set_xticks([0, 1], [str(y) for y in sh.year], color=INK), e.set_yticks([]), e.set_ylim(0, 25)
    e.set_title("Top 1% share of all income", loc="left", fontsize=11)
    e.legend(frameon=False, loc="upper left", fontsize=9)
    fig.text(0.015, 0.012, "Benefits are Social Security, Medicare, Medicaid, food aid and similar. Much of it goes to retired people, who paid in when they worked.\n"
             "State and sales taxes, defence, roads and schools are left out. A rise in the value of shares that have not been sold is not counted as income.\n"
             "2023 is only in a CBO Excel file that could not be read here. 2022 dollars for the top 1% were not found.\n"
             "Sources: CBO, partly through the Tax Foundation and FinObservatory; Federal Reserve Distributional Financial Accounts.", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=0.045, right=0.985, top=0.895, bottom=0.11, hspace=0.3, wspace=0.6)
    fig.savefig(m.OUT / "09_paid_and_received.png", dpi=160, facecolor="white")
    plt.close(fig)


def rates_since_1945() -> None:
    t = pd.read_csv(m.DATA / "income_tax_rates.csv").query("year >= 1945")
    p = pd.read_csv(m.DATA / "rates_paid.csv")
    fig, (a, b) = start("The top tax rate fell from 94% to 37%, but the top 1% really paid about 42% in the 1950s", "Left: rate on the last dollar earned, by law. Right: share of income really paid", (12, 5.8), ncols=2, gridspec_kw={"width_ratios": [1.5, 1]})
    for c, col, lab in (("top_rate", ORANGE, "Highest rate"), ("lowest_rate", BLUE, "Lowest rate")):
        a.step(t.year, t[c], where="post", color=col, lw=2.4)
        a.text(2027.5, t[c].iloc[-1], f"{lab}\n{t[c].iloc[-1]:.0f}%", va="center", fontsize=10)
        a.text(1945, t[c].iloc[0] + 2.5, f"{t[c].iloc[0]:.0f}%", fontsize=10)
    a.set_title("US income tax rates since the Second World War", loc="left", fontsize=11)
    a.set_xlim(1944, 2045), a.set_ylim(0, 102), a.set_xticks([1950, 1970, 1990, 2010, 2026]), a.set_yticks([0, 25, 50, 75, 100])
    a.grid(axis="y", color=GRID), a.tick_params(axis="y", labelcolor=SOFT)
    rows, y = [("Top 1%", "All taxes"), ("Middle fifth", "Federal taxes")], 0.0
    for g, taxes in rows:
        d = p[(p.income_group == g)]
        for r, c in zip(d.itertuples(), (GRAY, ORANGE if g == "Top 1%" else BLUE)):
            b.barh(y, r.rate, 0.6, color=c)
            b.text(r.rate + 0.8, y, f"{r.rate:.1f}%", va="center")
            b.text(-0.8, y, "1950s" if r.period == "1950-1959" else r.period, va="center", ha="right")
            y += 0.7
        b.text(0, y - 1.95, f"{g}: {taxes.lower()}", fontsize=10.5, weight="bold")
        y += 0.8
    b.set_xticks([]), b.set_yticks([]), b.set_xlim(-6, 50), b.set_ylim(y - 0.9, -0.9)
    b.set_title("Rate really paid, % of income", loc="left", fontsize=11, pad=12)
    save(fig, "10_tax_rates_since_1945", "Few people reached the 91% bracket, and much of their income was taxed at lower rates. The two groups on the right come from different studies and count different taxes, so do not\n"
         "compare them with each other. Sources: Tax Policy Center, National Taxpayers Union Foundation, Piketty and others through the Tax Foundation, Splinter (2020).", 0.87, 0.08)


def options(o) -> None:
    d = o["options"].sort_values("raises_bn")
    fig, ax = start("Other taxes come much closer to paying for a UBI than a token tax does", f"Raised in a year, as % of the net cost of a $500 monthly UBI (${m.net_cost(500):,.0f} billion)", (9.8, 4.7))
    ax.barh(d.option, d.share_of_500_ubi_pct, color=[RED if "Token" in x else BLUE for x in d.option], height=0.6)
    for i, r in enumerate(d.itertuples()):
        ax.text(r.share_of_500_ubi_pct + 0.6, i, f"{r.share_of_500_ubi_pct:.1f}%  (${r.raises_bn:,.0f}bn)", va="center")
    ax.set_xticks([]), ax.set_xlim(0, 56)
    save(fig, "08_other_ways_to_pay", "VAT and carbon tax: CBO estimates for 2030. Sanders fund: his own claim, not checked by others. Wealth tax: simple model by this project.\n"
         "Sources: CBO, Joint Committee on Taxation, Federal Reserve, The Next Web.", 0.85, 0.09)


def main() -> None:
    m.OUT.mkdir(exist_ok=True)
    richest()
    if "--live" in sys.argv:
        return
    o = m.run()
    cost(o), heatmap(o), predicted(o), parties(), cash(), wealth(), options(o), paid_received(o), rates_since_1945()


if __name__ == "__main__":
    main()
