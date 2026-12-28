# Plan: could a tax on AI tokens fund a universal basic income in the US?

Written on 28 December 2026, before any cost, tax rate or comparison was calculated. Later changes will be listed at the end, with the reason.

**What had already been seen.** To choose sources, the author read the Treasury table of past tax laws, the main lines of the federal budget and one
estimate of AI revenue. The plan is therefore not blind to the size of these numbers.

## 1. Question and hypothesis

**Question:** could a federal tax on AI tokens realistically fund a universal basic income (UBI)?

**Hypothesis:** no. It is split into three claims that need different evidence and are judged separately.

| Claim | Kind of claim | Evidence used |
|---|---|---|
| A. The cost is far larger than a token tax could raise | Fact and estimate | Census, CBO, AI revenue estimates |
| B. A token tax is hard to design and enforce | Argument, based on expert reports | Congressional Research Service (CRS), Bipartisan Policy Center |
| C. Neither party is likely to pass it soon | Judgement about politics | Bills, sponsors, votes, state laws |

"Too expensive" does not prove "bad policy", and "unlikely today" does not prove either one.

## 2. Definitions

- **UBI:** the same cash for every adult, with no income test and no work rule. Here: all US residents aged 18 and over.
- **Guaranteed income:** cash for some people, usually with low incomes. Most US trials tested this, not UBI.
- **Negative income tax:** cash that shrinks as income rises.
- **Jobs program:** pay for work. H.R. 10044 funds this, not UBI.
- **Token:** the small unit of text or data that an AI model reads or writes. Many services charge per token.

## 3. What would prove the hypothesis wrong

These limits are set now, so that they cannot be moved later.

| Claim | Wrong if |
|---|---|
| A | In the middle case, a token tax of **10% or less** pays the **net** cost of a $500 monthly UBI, using AI revenue in 2026 or a sourced forecast for 2030 |
| A, weaker version | It pays at least **one quarter** of that cost. Then "cannot fund" becomes "can only help to fund" |
| B | Experts describe a workable definition and collection method, and none of the main problems lacks a proposed answer |
| C | A token tax or UBI bill has passed a committee, or has sponsors from both parties |

If AI revenue would have to grow a great deal, the project reports how much. It does not call that impossible.

## 4. Data

| File | Main source | Known problem |
|---|---|---|
| `tax_laws.csv` | US Treasury, Working Paper 81, updated tables (2013); House and Senate records for votes | Ends in 2012. Laws after that need CBO or Joint Committee on Taxation figures, which are not fully comparable |
| `revenue_actual.csv` | CBO and Treasury reviews of past laws | Probably only a few laws have both figures. The Treasury table holds **estimates**, not actual revenue |
| `ubi_cost_inputs.csv` | Census (adults), CBO February 2026 baseline, BEA (GDP) | Some programs, such as SNAP, are not in CBO's summary table |
| `ai_tax_bills.csv` | CRS report R49520; the bills themselves | Congress.gov refuses automated reading. Bill text must come from another official source or be checked by hand |
| `ai_revenue.csv` | Company filings where they exist; analyst estimates | The weakest data. Most figures are estimates, cover the whole world, and mix subscriptions with token sales |
| `cash_studies.csv` | Original papers | Studies differ in amount, length and people, so they are not averaged |
| `state_laws.csv` | State legislatures; news reports where needed | May miss bills that failed quietly |

Every row has a source, link, date checked and status: `reported`, `calculated`, `estimate` or `not found`.

## 5. Method

**Cost.** For a monthly payment $m$ and $N$ adults:

$$\text{Gross} = 12\,m\,N \qquad \text{Net} = \text{Gross} - \text{benefits replaced} - \text{extra income tax collected on the UBI}$$

Three versions: nothing replaced; some income-tested benefits replaced; the payment also taxed as income. Social Security and Medicare are
**not** replaced in the main case, because UBI plans differ on this. It is tested separately.

**Token tax.** With rate $t$, taxable AI revenue $B$, price sensitivity $\varepsilon$ and share lost to avoidance $\lambda$:

$$R(t) = t\,B\,(1-\lambda)\,(1+t)^{-\varepsilon}$$

This assumes the tax is passed on to buyers in full. The rate needed is the smallest $t$ where $R(t)$ equals the net cost. If no such rate
exists, the result is "cannot be reached at any rate", together with the highest amount the tax could raise.

**Base.** The main case taxes **all** generative AI revenue, not only token sales. This favours the tax. A token-only base is a second case.

**Past tax increases.** Compared as % of GDP, using the first-year figure and the four-year average where Treasury gives both. War years (1940-45 and
1950-51) are shown separately.

**Assumptions to be tested** (values will be sourced where a source exists, and otherwise marked as the author's assumption)

| Assumption | Low | Middle | High |
|---|---|---|---|
| Monthly payment | $500 | $1,000 | $1,500 |
| Share of world AI revenue that is taxable in the US | to be sourced | to be sourced | 100% |
| Price sensitivity $\varepsilon$ | 0.5 | 1.0 | 2.0 |
| Share lost to avoidance $\lambda$ | 0% | 10% | 30% |
| AI revenue | 2026 | sourced 2030 forecast | 10 times 2026 |

**No significance tests** on past tax laws or on predicted against actual revenue. There are too few cases, and laws are not random samples.

## 6. The other side

The strongest case for UBI is tested, not only described. At least two of these go through the same cost model: a value-added tax, a carbon tax,
a public wealth fund, a smaller payment, or very large AI growth. Supporters and critics from **both** parties are covered, including Nixon's
Family Assistance Plan and Milton Friedman's negative income tax.

## 7. Limits known in advance

- The answer depends on AI revenue, which nobody publishes in full.
- The model ignores wider effects: how a UBI changes work, prices and growth, or how AI changes other tax revenue.
- "Unlikely to pass" can change after an election.
- Built with Claude, made by Anthropic. **A token tax would affect Anthropic,** so this is a real conflict of interest. All data, code and
  assumptions are public so that others can check them.

## 8. Five most important sources

1. US Treasury, [Revenue Effects of Major Tax Bills, updated tables](https://home.treasury.gov/system/files/131/WP81-Table2013.pdf) (Tempalski)
2. Congressional Budget Office, [Budget and Economic Outlook 2026 to 2036, key numbers](https://www.cbo.gov/system/files/2026-02/61882-By-the-Numbers.pdf) (February 2026)
3. Congressional Research Service, [Taxing AI: Alternative Approaches, R49520](https://www.congress.gov/crs-product/R49520) (Gravelle, November 2026)
4. Linley Gwennap, [GenAI Customer Revenue Tops $100 Billion](https://linleyonai.substack.com/p/genai-customer-revenue-tops-100-billion) (November 2026, one analyst's estimate)
5. Vivalt and others, [The Employment Effects of a Guaranteed Income, NBER 32719](https://www.nber.org/papers/w32719) (revised January 2026)

## Changes after the plan was saved

- **Wealth and tax of the richest was added,** at the author's request, with a chart that updates daily.
- **A wealth tax was added** to the other ways to pay, using the same Federal Reserve data.
- **The Sanders bill promises cash dividends.** This was found after the plan was written. It is not a token tax, but it is reported.
- **AI revenue in 2030** uses the growth rate from a forecast of a narrower market, because no forecast of the full market was found.
- **Taxes paid and benefits received by income group,** and tax rates since the Second World War, were added at the author's request.
- The limits in section 3 were not changed.
