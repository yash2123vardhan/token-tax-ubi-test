# Could a tax on AI tokens fund a basic income?

**No, not at any realistic rate.** A 10% tax on all generative AI revenue would raise about $8 billion a year in the US. That is $2.48 per adult a month, or 0.7% of the net cost of
even a small basic income of $500 a month. **But this does not show that a basic income is impossible:** other taxes come much closer.

![Cost of a basic income against past tax increases and a token tax](output/01_cost_vs_past_taxes.png)

**[Dashboard](docs/dashboard.html)** (download and open it): move the sliders, see the 10 richest people with live data, and follow every step of the sums.

## Where the numbers come from

| Step | Result | What it is |
|---|---:|---|
| 269.8 million adults x $500 x 12 months | $1,619bn | Official count, then arithmetic |
| Less income tax on it (14.1%) and the benefits it replaces ($309bn) | **$1,081bn** | Official amounts, **my choice** to use them |
| World AI model revenue in 2026 | $138bn | **One analyst's estimate.** No official figure exists |
| 71% of it in the US, taxed at 10% | $9.8bn | US share from one company. **10% is a test rate,** not a real tax. The House bill starts at 2% |
| Less avoidance (10%) and lost sales | **$8.0bn** | **Assumptions** |

**The answer does not depend on my assumptions.** Taxing *all* world AI revenue at 10%, with nothing lost, gives $13.8 billion: 1.3% of the cost.

| Basic income, a month | Total cost | Net cost | Net, % of GDP |
|---:|---:|---:|---:|
| $500 | $1,619bn | $1,081bn | 3.4% |
| $1,000 | $3,237bn | $2,472bn | 7.7% |
| $1,500 | $4,856bn | $3,862bn | 12.1% |

## The three claims

The [plan](PLAN.md) set the limits for being wrong before anything was calculated.

| Claim | Result | Why |
|---|---|---|
| **A. The money is not there** | **Holds** | A 10% tax pays 0.7% of the smallest option, and 3.6% with the 2030 AI forecast. AI revenue would have to be about 135 times larger |
| **B. A token tax is hard to design** | **Weakened** | Tokens are hard to define, but Congress's researchers say a tax on sales value avoids much of that |
| **C. Neither party is likely to pass it soon** | **Holds for now** | All five AI tax bills are in committee with no Republican sponsor. Only one, from Sanders, would pay people cash, and it is not a token tax |

**Where the original idea was too strong.** A $500 basic income (3.4% of GDP) costs *less* than the 1942 wartime tax increase raised (5.0%). A 5% value-added tax would cover about
43% of it.

## Who pays, and who receives

![Federal tax paid, benefits received, income and wealth by group](output/09_paid_and_received.png)

- **Middle fifth, 2022:** paid $12,600 in federal tax and received $24,000 in benefits. Much of that is Social Security and Medicare for retired people, who paid in earlier.
- **Top 1%, 2021:** paid $931,400 and received $17,700. It still had about $2.2 million on average after federal tax and means-tested benefits, about 25 times the middle fifth's $86,300.
- **Wealth, 2026 Q3:** the top 1% held about 29% of household wealth, and the bottom half about 2.5%.
- **Over time:** the top 1% share of income after transfers and taxes rose from 7% in 1979 to 14% in 2022 (CBO).
- **Since 1945** the top tax rate fell from 94% to 37%, and the lowest from 23% to 10%. The top 1% really paid about 42% of income in the 1950s and 36% in 2014, counting all taxes.
  [Chart](output/10_tax_rates_since_1945.png)

## The richest, updated daily

![The 10 richest people, now and in March 2020](output/06_ten_richest.png)

The wealth of the richest 0.1% is 13.6 times its 1989 level. For the bottom half it is 6.5 times. Neither is adjusted for inflation.

An automatic job adds one row a day to [`daily_log.csv`](data/daily_log.csv), which builds a record of these estimates over time.

More: [all charts](output), [12 SQL queries](sql), [Power BI report](powerbi), [method and limits](docs/method.md).

## How sure are we?

- **Very sure** that a token tax cannot fund a basic income today.
- **Less sure** about AI revenue, because nobody publishes a full figure.
- **Missing:** taxes and benefits by group for 2023 are left blank until CBO's file is added.
- **Not tested:** how a basic income or a big new tax would change prices, work and growth.

## Run it

```bash
pip install -r requirements.txt
python scripts/model.py            # results
python scripts/run_sql.py          # the 12 SQL queries
python scripts/charts.py           # charts
python scripts/build_dashboard.py  # dashboard
python -m pytest
```

**Conflict of interest:** this project was built with Claude, made by Anthropic, an AI company that a token tax would affect. Everything is public so that others can check it.
This is research, not tax or political advice.
