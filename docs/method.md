# Method, assumptions and limits

## The model

$$\text{Net cost} = 12\,m\,N\,(1-c) - B \qquad R(t) = t \cdot A \cdot s \cdot (1-\lambda) \cdot (1+t)^{-\varepsilon}$$

| Symbol | Meaning | Middle case | Basis |
|---|---|---:|---|
| $N$ | Adults in the US | 269.8 million | Census, July 2025 |
| $c$ | Part of the UBI taxed back | 14.1% | Average income tax rate in 2023, IRS. The rate on extra income is higher, so 25% is also tested |
| $B$ | Benefits replaced | $309bn | CBO 2026: SNAP, tax credits paid as cash, SSI, family support and foster care |
| $A$ | World AI model revenue | $138bn | One analyst's estimate for 2026 |
| $s$ | Part taxable in the US | 71% | Anthropic's US share, used for the whole industry |
| $\lambda$ | Lost to avoidance | 10% | This project's assumption. 0% and 30% are tested |
| $\varepsilon$ | Price sensitivity | 1.0 | Studies of single models or groups find 0.8 to 1.1. For the whole market it may be lower, so 0.5 and 2.0 are tested |

The model taxes **all** AI revenue, not only token sales. This favours the tax. At $\varepsilon = 1$ the tax can never raise more than $88bn a year. If buyers
barely react ($\varepsilon = 0.5$), a rate exists, but it is about 15,000%.

**2030 forecast.** Gartner expects a narrower market to grow 4.9 times from 2026 to 2030. That growth is applied to the full $138bn.

**Wealth tax.** 2% a year on the wealth of the richest 0.1% (Federal Reserve), with 30% avoided. A simple calculation, not a forecast.

## What each assumption does

Share of the net cost of a $500 UBI paid by a 10% token tax. The middle case is 0.7%.

| Assumption | Less favourable to the tax | More favourable |
|---|---:|---:|
| Size of AI (2030 forecast; 10 times 2026) | 3.6% | 7.4% |
| Benefits replaced (none; also half of Social Security) | 0.6% | 3.2% |
| US share (50%; 100%) | 0.5% | 1.0% |
| Avoidance (30%; none) | 0.6% | 0.8% |
| Taxed back (none; 25%) | 0.6% | 0.9% |
| Price sensitivity (2.0; 0.5) | 0.7% | 0.8% |

The size of AI matters most. For AI size, both columns are more favourable than today.

## Taxes paid and benefits received

- **Source.** Congressional Budget Office reports on household income for 2019 to 2022. The dollar figures for 2021 come through the Tax Foundation and for 2022 through
  FinObservatory. They agree with CBO's own printed rates and totals for 2021. The 2022 table was not checked against CBO's file.
- **Income** is before federal taxes and means-tested benefits, and already includes Social Security and Medicare. Each year is in that year's dollars.
- **Benefits received** are Social Security, Medicare, unemployment and similar insurance, plus Medicaid, food aid, SSI and other means-tested help.
- **Missing.** 2023 by group is only in [CBO's Excel file](https://www.cbo.gov/system/files/2026-09/62761-supp-data.xlsx), which could not be read automatically. Dollars for the top 1% in 2022 were not
  found. Both are left blank.
- **A conflict.** The Tax Foundation prints a 23.2% federal rate for the richest fifth in 2022. Its own parts add up to at least 25.6%, so 25.9%, from the dollar figures, is used.
- **What it does not show.** Averages hide age: retired people get most of Social Security and Medicare, and paid in earlier. State and sales taxes, public services, tax breaks
  and unsold share gains are left out.
- **Rates since 1945.** The left side of chart 10 is the rate set by law on the last dollar earned. The right side is what people paid. The studies use different definitions.

## The best case for a UBI

- It does not need a token tax. A value-added tax and a wealth tax together would cover about 74% of the $500 option in this simple model.
- The net cost is about a third lower than the total cost, because some of the money comes back.
- In a large US trial of $1,000 a month, taking part in work fell by about 4 points, not by half. That trial was a guaranteed income, not a UBI.
- If AI replaces a very large share of paid work, today's revenue figures say little about the future.

**The best answers to it:** replacing SNAP, SSI and tax credits would leave some poor families worse off. A VAT takes a larger share of income from poorer people. Large new taxes
have often raised less than promised, and no program this size has been tested.

## Data notes

- **Past tax laws** are government estimates for the first year, not actual receipts, and the series ends in 2012. Later laws and the 2025-26 tariffs are left out.
- **Votes** are the final recorded votes, picked by hand from Voteview. Three final votes were not found, probably because they were voice votes.
- **Bill text** was not read: Congress.gov blocks automated reading. Details come from the Congressional Research Service and news reports.
- **State bans** come from news and policy groups, and may miss some.
- **Some study figures** were read through automatic summaries of long papers. Check the original table before citing them.
- **The 10 richest** are Forbes estimates. March 2020 was near the bottom of a market crash, which makes the growth look larger. The list changes over time.
- **Wealth groups** are not the same people each year.
