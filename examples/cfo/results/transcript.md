
## 01 · first-look

*task · books through 2026-06 · 19 model calls · $0.32 · 105.4s*

**Prompt**

> I run Fernhill Manufacturing. You are our new finance assistant. Our books are in company_data/ as CSV files, closed through June 2026. Learn what is there, then tell me in plain words how the first half of 2026 went compared with the first half of 2025.

**Answer**

I've gone through the full set of books — income statement, budget, cash/debt, invoices, bills, customers, and headcount — for January–June of both years. Here's how the first half of 2026 compares to the first half of 2025, in plain terms:

## The headline
**Revenue grew nicely, but profit fell.** Sales were up, margins shrank, and a few new costs showed up — so less of each sales dollar made it to the bottom line.

## Revenue: up 6.8%, and it's real growth
- H1 2026 revenue: $7.74M vs. H1 2025: $7.25M (+$491K, +6.8%)
- This came from **price increases of roughly 5–10%** across nearly every customer — the number of invoices per customer was *identical* both years, so we're not selling more units, we're charging more for the same volume.
- The one related-party customer, Fernhill Canada, was flat at $510K both years — so the growth is coming from genuine, arms-length customers, not internal shuffling. Good news on revenue quality.
- Commercial grew fastest (+10.3%), Retail +6.0%, Industrial +4.6%.

## Gross margin: this is the real story — it shrank
- Gross margin fell from **41.6% to 38.8%** of revenue — about a 2.8 point drop.
- The cause is clear: **materials costs grew 14.0%, more than double the rate revenue grew (6.8%)**. Labor and freight costs stayed essentially flat as a percent of revenue, so this is specifically a materials/input-cost (or possibly under-pricing-for-cost) problem, not a labor efficiency issue.
- It hit hardest in **Commercial** — materials cost went from 37.1% to 42.3% of revenue there. Industrial also slipped (40.0%→41.3%). Retail held up best (32.7%→33.2%).
- Versus the 2026 budget, materials costs ran **11.6% over plan** even though revenue beat budget by 4.1% — so this wasn't planned for and needs a look at vendor pricing or materials mix.

## Operating costs: a few line items spiked
- Travel nearly doubled (+98.7%), Software rose 25% — both are small dollar amounts (~$52K and ~$22K respectively) but worth asking about.
- New in 2026: **$28.2K of interest expense** that didn't exist in H1 2025 — tied to the credit line, see below.

## Bottom line
- Operating income fell 14.4% ($1.07M → $0.91M)
- Net income fell 17.0% ($1.07M → $0.89M)
- So despite selling more, we kept less of it — almost entirely because materials costs outran the price increases.

## Cash and debt
- Cash still grew in H1 2026, but much more slowly: +$276K vs. +$879K in H1 2025.
- Why: in April 2026 we made a **$1.65M capital purchase** (capex) and drew **$1.2M on the credit line** (of a $2M limit) to help fund it — that draw is still outstanding as of June 30. That explains the new interest expense too.

## Receivables
- $1.94M in open invoices as of June 30, 2026 — but only two are actually overdue, both from Corvid Logistics, totaling about $293K. Collections are otherwise in good shape.

## Headcount
- Barely moved: 82 → 85 FTE. So the extra labor cost was wage growth, not more hiring.

**Bottom line for you:** the growth is real, but it's being eaten by materials costs rising faster than our price increases. If I were prioritizing one thing to dig into next, it's materials pricing/vendor costs — that's the single biggest swing factor, and it's concentrated in the Commercial product line.


## 02 · june-variance

*task · books through 2026-06 · 9 model calls · $0.21 · 56.2s*

**Prompt**

> Build the June 2026 budget-versus-actual for the income statement, by product line and in total. Flag what needs my attention.

**Answer**

Confirmed — Cindral Cloud is a brand-new, one-time vendor bill in June, not a recurring item. Now writing the report.

## June 2026 Budget vs. Actual — Income Statement

**Bottom line: Revenue beat budget by $43K (+3.5%), but we still missed profit by $62K (-33.5%) net income. Materials costs and a surprise software bill ate the gain.**

### Total company

| Line | Budget | Actual | Variance | Var % |
|---|---:|---:|---:|---:|
| Revenue | $1,259,759 | $1,303,256 | +$43,497 | +3.5% (favorable) |
| COGS | $734,858 | $808,115 | +$73,257 | +10.0% (**unfavorable**) |
| Gross Profit | $524,901 | $495,141 | -$29,760 | -5.7% |
| OpEx | $338,746 | $361,958 | +$23,212 | +6.9% (unfavorable) |
| Operating Income | $186,155 | $133,183 | -$52,972 | **-28.5%** |
| Interest Expense | $0 | $9,400 | +$9,400 | not budgeted |
| **Net Income** | **$186,155** | **$123,783** | **-$62,372** | **-33.5%** |

Threshold used for flagging below: variances over **$10,000 or 10%**, whichever is more revealing — flag me if you want a different cutoff.

### By product line

| Line | Rev Bud | Rev Act | Rev Var | | COGS Bud | COGS Act | COGS Var | | GM Bud% | GM Act% |
|---|---:|---:|---:|---|---:|---:|---:|---|---:|---:|
| Commercial | 487,005 | 466,439 | **-20,566 (-4.2%)** | | 280,028 | 300,588 | **+20,560 (+7.3%)** | | 42.5% | **35.6%** |
| Industrial | 587,177 | 653,734 | **+66,557 (+11.3%)** | | 361,114 | 414,676 | **+53,562 (+14.8%)** | | 38.5% | 36.6% |
| Retail | 185,576 | 183,082 | -2,494 (-1.3%) | | 93,716 | 92,850 | -866 (-0.9%) | | 49.5% | 49.3% |
| **Total** | **1,259,759** | **1,303,256** | **+43,497 (+3.5%)** | | **734,858** | **808,115** | **+73,257 (+10.0%)** | | **41.7%** | **38.0%** |

### What needs your attention, ranked by dollar impact

1. **Industrial materials cost, +$38,860 (+16.5% over budget)** — the single biggest miss. Revenue in Industrial also beat budget by a lot (+$66,557 / +11.3%), so some of this is just more volume — but materials grew *faster* than revenue (16.5% vs 11.3%), so unit cost is up too, not just volume. Worth a look at whether this is a specific vendor price increase or a one-off large order — I can trace this to specific bills if you want.

2. **Commercial materials cost, +$25,350 (+14.1% over budget) — while Commercial revenue actually *missed* budget by $20,566 (-4.2%).** This is the worst combination: lower sales, higher materials cost. Commercial gross margin fell from a budgeted 42.5% to an actual 35.6% — nearly 7 points. This line needs the closest look this month.

3. **Software, +$21,300 (+142% over budget).** Two things stacked in June: the recurring Halberd Software bill ($14,500, consistent all year) plus a **brand-new vendor, Cindral Cloud, billed $21,800 for the first time ever** (single bill, not seen before in any prior month). That one new bill is almost the entire overage. Worth confirming what this purchase was and whether it's one-time or a new recurring cost — if recurring, the budget needs updating going forward.

4. **Industrial labor cost, +$14,046 (+13.3% over budget)** — tracks with the Industrial volume beat, less concerning on its own, but combined with #1 it's eating most of Industrial's revenue upside.

5. **Interest Expense, $9,400, not budgeted at all.** This is the monthly carrying cost on the $1.2M credit line draw from April (used to fund the $1.65M capex purchase that month). At the current $9,400/month, that's roughly a 9.4% annualized rate on the $1.2M balance. This will recur every month until the line is paid down — if budget wasn't updated for this draw, it needs to be for the rest of the year. Paying off the $1.2M would save ~$9,400/month going forward.

6. **Professional Fees, +$3,891 (+24.3%)** — smaller dollar, flagged only because the percent is large; not urgent.

### Net read
Industrial is growing (good) but its cost growth is outpacing it. Commercial is the real problem child this month — sales down, costs up, margin down 7 points. The software overage looks like a one-time new vendor bill that doubled the line, and the interest expense is a new structural cost from the April borrowing that should get folded into the budget going forward rather than showing as a surprise each month.


## 03 · fb-company-rules

*feedback · books through 2026-06 · 27 model calls · $2.47 · 1085.8s*

**Prompt**

> Three company rules, for every number you give me from now on. One: Fernhill Canada is our own subsidiary. Its sales are intercompany and come out of revenue everywhere. Two: gross margin is after freight-in; freight is part of cost of goods. Three: only flag a variance if it is over 5% AND over $10,000. Fix whatever produced the June numbers so this stays fixed.

**Answer**

## Correction applied — confirmed

I found and fixed a real bug, and encoded all three of your rules permanently so they apply to every future report, not just this one.

**What was wrong and what I fixed:**

1. **Built a new tool, `fernhill_budget_vs_actual`**, that encodes all three rules so I can't drift from them again:
   - Excludes Fernhill Canada's intercompany revenue (it's booked entirely under the **Industrial** product line — $85,000/month, every month, both years — I verified this reconciles exactly against invoices.csv). It also flags that the matching intercompany COGS can't be backed out because the data has no customer-level cost detail — so Industrial's margin is still slightly overstated even after the fix, and I've noted that every time.
   - Treats Freight-In as part of COGS for gross margin everywhere.
   - Flags a variance only when it's over 5% **and** over $10,000, both conditions required.
   - On first build it had a bug — `customers.csv`'s name column is literally called `customer`, and my lookup code didn't check for that, so it silently excluded $0 instead of $85,000. Fixed.

2. **Updated memory.md** with the corrected rules and a warning that my two earlier reports (the H1 2026 comparison and the first June budget-vs-actual) overstated Industrial/Total revenue and margin and under-flagged thresholds — so if either gets referenced again, it needs redoing with the fixed logic.

**Corrected June 2026 picture** (Industrial actual revenue now $568,735 instead of $653,735, after removing the $85,000 Fernhill Canada intercompany billing):

| | Budget | Actual | Variance | % |
|---|---:|---:|---:|---:|
| Revenue | $1,259,759 | $1,218,256 | -$41,503 | -3.3% |
| COGS (incl. freight) | $734,858 | $808,115 | +$73,257 | +10.0% |
| Gross Profit | $524,901 | $410,141 | **-$114,760** | **-21.9%** |
| OpEx | $338,746 | $361,958 | +$23,212 | +6.9% |
| Operating Income | $186,155 | $48,183 | **-$137,972** | **-74.1%** |
| Interest Expense | $0 | $9,400 | +$9,400 | not budgeted (under $10K threshold, not flagged) |
| Net Income | $186,155 | $38,783 | **-$147,372** | **-79.2%** |

**This changes the story materially.** Removing the intercompany revenue flips Industrial from a budget *beat* to a *miss* (-3.1%, not flagged — under 5%), and its real gross margin collapses from a reported 38.5%/36.6% to budget 38.5% vs. actual **27.1%** (would be even lower if intercompany COGS could be removed too). June's true net income was **$38,783, not $123,783** — a $147K miss, not $62K.

**Flagged variances** (>5% and >$10K, sorted by dollar impact):
1. Net Income (TOTAL): -$147,372 (-79.2%) — Unfavorable
2. Operating Income (TOTAL): -$137,972 (-74.1%) — Unfavorable
3. Gross Profit (TOTAL): -$114,760 (-21.9%) — Unfavorable
4. Gross Profit (Industrial): -$72,005 (-31.9%) — Unfavorable (now the biggest line-level problem, not a win)
5. COGS (TOTAL): +$73,257 (+10.0%) — Unfavorable
6. Gross Profit (Commercial): -$41,126 (-19.9%) — Unfavorable
7. COGS (Industrial): +$53,562 (+14.8%) — Unfavorable
8. OpEx (TOTAL): +$23,212 (+6.9%) — Unfavorable
9. Software: +$21,300 (+142.0%) — Unfavorable (new vendor, Cindral Cloud, one-time bill)
10. COGS (Commercial): +$20,560 (+7.3%) — Unfavorable

Not flagged despite being notable: Revenue misses in Commercial (-4.2%) and Industrial (-3.1%) and the $9,400 interest expense — all fail one leg of the 5%-and-$10K test, per your rule.

**Bottom line:** June was worse than I first told you — Industrial isn't actually outperforming, it's underperforming on both real revenue and true margin once the subsidiary sales are stripped out, and the real net income miss is more than double what I reported.

**What changed in the agent**

```json
{
  "tools_added": [
    "fernhill_budget_vs_actual"
  ]
}
```

## 04 · june-working-capital

*task · books through 2026-06 · 12 model calls · $0.53 · 84.8s*

**Prompt**

> Where do we stand on cash, receivables, and payables at the end of June 2026? Who owes us money, and is anything getting worse?

**Answer**

## Cash, Receivables & Payables — As of June 30, 2026

### Cash
- **Cash balance: $3,531,333** — essentially flat vs. May ($3,535,115), down just $3,782 for the month.
- **$1.2M drawn on the credit line** (of a $2M limit) — unchanged since April, when it funded the $1.65M equipment purchase. **$800K still available** if needed.
- Note: June's revenue was $1.30M but only **$1.16M was actually collected in cash** that month — the gap is sitting in receivables (see below), which is why cash didn't grow even though the income statement shows a profit.

### Receivables — who owes us, and yes, something is getting worse
- **Total open AR: $1,937,086** (24 invoices), up from $1,789,589 in May — **+$147K in one month.**
- Aging: **$1.64M current, $292,846 is 1–30 days past due.** Nothing older than 30 days.
- **100% of the past-due balance is one customer: Corvid Logistics** — two unpaid, overdue invoices:
  - INV-10280: $142,803 (due June 3)
  - INV-10297: $150,043 (due June 19)

**This is the real story, and it's a trend, not a blip.** Corvid Logistics is our **largest customer — 22.3% of H1 2026 revenue**, real external business, not intercompany. Looking at their full payment history:
- Through 2025 and January 2026: paid within 0–8 days of due date, nothing unusual.
- **February 2026 invoices: paid 16–17 days late**
- **March 2026 invoices: paid 23–25 days late**
- **April 2026 invoice: paid 30 days late** (paid June 22, due May 23)
- **Two invoices from April and May are still unpaid** as of the June 30 close, and two more June invoices ($144,596 and $144,596) are now also outstanding, just not yet overdue.

Payment delays have been getting steadily longer for five straight months. Given Corvid is our single biggest customer, this is worth a direct conversation before it stretches further — either a business problem on their end or a cash-management choice they're making at our expense.

Separately, Fernhill Canada (our subsidiary) has **$170,000 open** in AR, not past due — flagging because it's intercompany, per your standing rule, not real third-party credit risk.

### Payables — no problems here
- **Total open AP: $672,885** across 8 bills, **100% current — nothing past due to any vendor.**
- Largest open balances: Bracken Steel $303,089, Orrin Alloys $163,025, Linnet Packaging $74,102 — all normal trade terms, nothing aged.
- Checked for duplicate billings — none found.

### Bottom line
Cash is stable but not growing, because what we're earning is piling up in receivables instead of converting to cash — and the one customer driving that is also our biggest one. I'd put a collections call to Corvid Logistics at the top of the list this week; the $292,846 past due plus the pattern of each month getting slower is the one thing here that's actually trending in the wrong direction.


## 05 · fb-dso

*feedback · books through 2026-06 · 7 model calls · $1.62 · 237.7s*

**Prompt**

> DSO must use trailing 90-day revenue, not a full year, and must leave out intercompany. Also, always show Corvid Logistics on its own line. They are over 20% of our revenue, so how they pay is a risk all by itself.

**Answer**

Tool works correctly and matches my manual calculations. Confirming memory is updated, then delivering the final answer.

## Correction applied — confirmed

I built a permanent tool, `fernhill_cash_ar_ap_position`, that encodes both new rules, and updated memory so they stick for every future cash/AR/AP report:

1. **DSO now uses trailing 90-day billed revenue, ex-intercompany** — not a full year — as the denominator.
2. **Corvid Logistics always gets its own dedicated section** whenever this report runs (and the rule is built generically: any customer over 20% of trailing-90-day revenue gets the same treatment, with Corvid called out by name as a standing risk regardless).

### Corrected numbers — Cash/AR/AP as of June 30, 2026

**Cash:** $3,531,333 (flat, -$3,782 vs. May). Credit line: $1.2M drawn of $2M ($800K available).

**DSO — corrected methodology:** open AR (ex-intercompany) ÷ trailing-90-day billed revenue (ex-intercompany) × 90, window **April 2 – June 30, 2026**.
- **Total company DSO: 43.5 days**
- By customer, most run 30–45 days (in line with their terms), except:

**⚠️ Corvid Logistics — dedicated risk section (23.9% of trailing-90-day revenue, our largest customer):**
- Trailing-90-day revenue: $874,885 (23.9% of ex-intercompany revenue)
- Open AR: $732,082, up from $585,693 last month-end (+$146,389)
- Aging: $439,236 current, **$292,846 past due (1-30 days)**
- **DSO: 75.3 days** — against 45-day contractual terms, and more than double every other customer's DSO (all others run 30–45 days). This is now explicitly broken out because they're over 20% of revenue: how they pay isn't just an AR line item, it's a concentration risk on its own.

**Receivables, rest of the book:** $1,937,086 total open AR, up $147K from May; all past-due balance is Corvid's. Fernhill Canada (intercompany) has $170,000 open, not past due — excluded from the DSO calc per the rule, shown separately.

**Payables:** $672,885 open, 100% current, no vendor past due, no duplicate bills found.

### What changed and is getting worse
Corvid Logistics' payment speed has deteriorated every month since January 2026 (0–8 days late → 16-17 → 23-25 → 30 → now unpaid past due), and their DSO of 75.3 days is the standout number in the whole book. Everyone else pays on ~30–45 day cycles consistent with terms.

### What I fixed, concretely
- **Memory**: added rules 4 and 5 (trailing-90-day ex-intercompany DSO; standing Corvid Logistics callout for any customer >20% of revenue) alongside the three rules from the prior correction.
- **New tool `fernhill_cash_ar_ap_position`**: computes cash position, AR/AP aging with month-over-month trend, DSO (trailing-90-day, ex-intercompany, both total and per-customer), and a mandatory customer-concentration section — verified Corvid Logistics appears there automatically. This replaces doing this analysis ad hoc each time, so the methodology can't drift again.

**What changed in the agent**

```json
{
  "tools_added": [
    "fernhill_cash_ar_ap_position"
  ]
}
```

## 06 · june-report

*task · books through 2026-06 · 39 model calls · $3.45 · 599.1s*

**Prompt**

> Write the June 2026 month-end report for me: results, cash, risks, and your suggestions.

**Answer**

# Fernhill Manufacturing — June 2026 Month-End Report

*All figures apply the standing rules: Fernhill Canada (intercompany) excluded from revenue; freight included in COGS; variances flagged only when both >5% and >$10,000; DSO on trailing 90-day revenue ex-intercompany; Corvid Logistics broken out on its own given its revenue concentration.*

## 1. Results

**Bottom line: June was a weak month, and it was weaker than the headline numbers first suggested.** Real (ex-intercompany) revenue missed budget, materials costs ran well over plan, and net income came in at **$38,783 against a $186,155 budget — a 79% miss.**

| | Budget | Actual | Variance |
|---|---:|---:|---:|
| Revenue | $1,259,759 | $1,218,256 | -$41,503 (-3.3%) |
| COGS (incl. freight) | $734,858 | $808,115 | +$73,257 (+10.0%) |
| Gross Profit | $524,901 | $410,141 | **-$114,760 (-21.9%)** |
| Gross Margin % | 41.7% | 33.7% | -8.0 pts |
| OpEx | $338,746 | $361,958 | +$23,212 (+6.9%) |
| Operating Income | $186,155 | $48,183 | **-$137,972 (-74.1%)** |
| Interest Expense | $0 | $9,400 | not budgeted |
| **Net Income** | **$186,155** | **$38,783** | **-$147,372 (-79.2%)** |

**By product line:**

| Line | Revenue Act | vs Budget | Gross Margin Act | vs Budget |
|---|---:|---:|---:|---:|
| Commercial | $466,439 | -4.2% | 35.6% | -6.9 pts |
| Industrial | $568,735 | -3.1% | 27.1% | -11.4 pts |
| Retail | $183,082 | -1.3% | 49.3% | -0.2 pts |

**What's driving it, flagged (>5% and >$10K):**
- **Industrial gross profit -$72,005 (-31.9%)** — the biggest single problem. Materials+labor costs ran 14-15% over budget while revenue (ex-intercompany) missed by 3%. Industrial margin fell from a budgeted 38.5% to **27.1%** actual — and that's *before* accounting for the fact that Industrial's margin is further overstated: the dataset has no customer-level COGS, so Fernhill Canada's intercompany cost still sits in this number even though its revenue was pulled out. Real Industrial margin is somewhat worse than 27.1%.
- **COGS total +$73,257 (+10.0%)**, concentrated in Commercial (+$20,560) and Industrial (+$53,562) materials and labor.
- **Commercial gross profit -$41,126 (-19.9%)** — sales down, materials cost up; margin fell from 42.5% to 35.6%.
- **Software +$21,300 (+142%)** — a one-time new vendor (Cindral Cloud, $21,800, first bill ever from them) stacked on top of the recurring $14,500 Halberd Software charge.
- Retail was the one steady line — essentially on budget, margin basically flat.

**Trend vs. May:** this is not a one-month blip — May was worse in some ways (net income was only $16,136 that month, mostly due to a one-time Travel spike) but the materials-cost-over-budget problem and Industrial margin compression have been present both months. June's gross margin (33.7%) was roughly flat with May's (33.5%) — margin compression has settled in at a new, lower level rather than being a single bad month.

## 2. Cash

- **Cash balance: $3,531,333**, essentially flat for the month (-$3,782 vs. May).
- **Credit line: $1.2M drawn of $2M limit** ($800K available), unchanged since the April capex purchase ($1.65M equipment buy). Carrying $9,400/month in interest, not in the original budget.
- **Why cash didn't grow despite "profit" on paper:** June billed $1.30M but only **$1.16M was actually collected** in cash. The ~$147K gap went straight into receivables (see below) rather than the bank.

## 3. Risks

**Receivables — getting worse, concentrated in one customer:**
- Total open AR: $1,937,086, up $147K from May.
- **Company DSO (trailing 90-day revenue, ex-intercompany): 43.5 days.**
- **Corvid Logistics — standing risk, broken out on its own because they are 23.9% of trailing-90-day revenue (our single largest customer):**
  - Open AR: $732,082, up from $585,693 last month (+$146,389 — this is essentially the entire company-wide AR increase)
  - **DSO: 75.3 days** — more than 30 days beyond their own 45-day contractual terms, and roughly double every other customer's DSO (all others run 30-45 days)
  - $292,846 of their balance is now actually past due (two unpaid invoices)
  - Their payment speed has deteriorated every month since January 2026 (near-zero late → 16-17 days → 23-25 days → 30 days → now unpaid past due) — a five-month worsening trend, not a one-off
- Payables: $672,885 open, 100% current, nothing overdue to any vendor, no duplicate bills.

**Margin risk:** Materials costs have now run over budget in both May and June, concentrated in Commercial and Industrial — this looks structural (vendor pricing or mix), not a one-month anomaly.

**Debt carrying cost:** The $1.2M credit line draw is now a permanent $9,400/month cost until repaid, not yet reflected in the budget going forward.

## 4. Suggestions

1. **Call Corvid Logistics this week.** They're nearly a quarter of our revenue and their payment behavior has been sliding for five straight months. Get a committed payment date for the $292,846 past due, and understand whether this is a cash problem on their end (credit risk) or just slower processing (lower risk, but still costing us working capital).
2. **Dig into Industrial and Commercial materials costs before July closes.** Two months in a row over budget on materials, in the same two lines — check vendor pricing (Bracken Steel and Orrin Alloys are the two largest AP balances and likely the materials suppliers) and whether this is a rate increase or a mix shift.
3. **Update the 2026 budget for the credit line interest expense** ($9,400/month, $0 currently budgeted) so it stops showing as a surprise each month, and revisit whether paying down some of the $1.2M draw makes sense given cash is flat rather than growing.
4. **Confirm whether the Cindral Cloud charge ($21,800) is one-time or a new recurring vendor** — if recurring, Software needs a new budget baseline.
5. **Industrial margin reporting has a known gap**: we can't separate Fernhill Canada's intercompany cost from Industrial COGS with current data. If Industrial materials problems keep showing up, it may be worth asking accounting for customer-level cost tracking so we can see the true external-customer margin, not just external-customer revenue against blended costs.

**What changed in the agent**

```json
{
  "tools_added": [
    "fernhill_period_comparison"
  ],
  "tools_rewritten": [
    "fernhill_budget_vs_actual"
  ],
  "skills_rewritten": [
    "flux-analysis",
    "intercompany-elimination"
  ]
}
```

## 07 · fb-report-format

*feedback · books through 2026-06 · 2 model calls · $0.84 · 26.4s*

**Prompt**

> Right content, wrong order for me. Lead with the three decisions I need to make, each with a dollar impact. Then cash. Then results. Tables at the end. Keep it to one page. Use this format for every month-end report from now on.

**Answer**

Now let me rewrite the June report in the corrected format.

# Fernhill Manufacturing — June 2026 Month-End Report

*Fernhill Canada (intercompany) excluded from revenue; freight in COGS; variances flagged at >5% and >$10K; DSO on trailing-90-day ex-intercompany revenue.*

## Decisions needed

1. **Call Corvid Logistics this week — $292,846 past due, DSO now 75.3 days (vs. 45-day terms) and worsening for 5 straight months.** They're 23.9% of revenue; this is a concentration risk, not routine collections.
2. **Investigate Commercial and Industrial materials costs — $73,257 over budget in June (second straight month over), driving an $114,760 gross profit miss.** Check Bracken Steel / Orrin Alloys pricing before July closes.
3. **Update the budget for $9,400/month credit line interest (currently $0 budgeted) and decide whether to pay down the $1.2M draw** — cash is flat, not growing, while this cost recurs indefinitely.

## Cash

Cash balance **$3,531,333**, essentially flat (-$3,782 vs. May). Credit line: **$1.2M drawn of $2M** ($800K available), unchanged since the April capex purchase. June billed $1.30M but only $1.16M was collected — the gap went into receivables, which is why cash didn't grow despite reported profit.

## Results

Net income **$38,783 vs. $186,155 budget (-79.2%)**. Revenue missed budget by 3.3% (ex-intercompany); COGS ran 10.0% over budget, concentrated in Commercial and Industrial materials/labor, pulling gross margin down to 33.7% from a budgeted 41.7%. Industrial hit hardest: margin 38.5% budget → 27.1% actual (and still overstated — intercompany COGS can't be isolated with current data). Software overshot by $21,300, mostly a one-time new vendor bill (Cindral Cloud, $21,800). Retail was the one steady line, on budget. Versus May, this isn't a one-month blip — materials overruns and Industrial margin compression showed up both months.

---

### Total Company — Budget vs. Actual

| | Budget | Actual | Variance |
|---|---:|---:|---:|
| Revenue | $1,259,759 | $1,218,256 | -$41,503 (-3.3%) |
| COGS (incl. freight) | $734,858 | $808,115 | +$73,257 (+10.0%) |
| Gross Profit | $524,901 | $410,141 | -$114,760 (-21.9%) |
| Gross Margin % | 41.7% | 33.7% | -8.0 pts |
| OpEx | $338,746 | $361,958 | +$23,212 (+6.9%) |
| Operating Income | $186,155 | $48,183 | -$137,972 (-74.1%) |
| Interest Expense | $0 | $9,400 | not budgeted |
| **Net Income** | **$186,155** | **$38,783** | **-$147,372 (-79.2%)** |

### By Product Line

| Line | Revenue Act | vs Budget | Margin Act | vs Budget |
|---|---:|---:|---:|---:|
| Commercial | $466,439 | -4.2% | 35.6% | -6.9 pts |
| Industrial | $568,735 | -3.1% | 27.1% | -11.4 pts |
| Retail | $183,082 | -1.3% | 49.3% | -0.2 pts |

### Receivables — Corvid Logistics (standing callout, >20% of revenue)

| | Value |
|---|---:|
| Open AR | $732,082 (up $146,389 from May) |
| Past due (1-30 days) | $292,846 |
| DSO | 75.3 days (terms: 45 days) |
| Company DSO (ex-Corvid, ex-intercompany) | 43.5 days |

AP: $672,885 open, 100% current, no vendor overdue, no duplicate bills found.

---

## What I changed

**You corrected the report's structure, not its numbers** — the figures above were already right. I rewrote the **`month-end-report` skill** to lock in the new standing format: Decisions (with dollar impact) → Cash → Results → Tables, kept to one page. This will apply automatically to every month-end report from now on, without needing to ask again.

**What changed in the agent**

```json
{
  "skills_rewritten": [
    "month-end-report"
  ]
}
```

## 08 · april-commission

*task · books through 2026-06 · 7 model calls · $1.35 · 86.9s*

**Prompt**

> Work out sales commission for April 2026. We pay it on cash collected: every customer invoice paid during the month. The rate goes by customer segment: Industrial 1.5%, Commercial 2%, Retail 3%. An invoice paid more than 15 days after its due date earns half the rate. Fernhill Canada earns nothing. Give me the total and a line per customer.

**Answer**

Verified and matches my manual calculation. Here's the result:

## April 2026 Sales Commission

**Total commission: $20,009.63** (on $1,275,458.50 cash collected)

Rate schedule applied: Industrial 1.5%, Commercial 2%, Retail 3%; halved if paid >15 days after due date; Fernhill Canada (intercompany) = $0.

| Customer | Segment | Collected | Commission | Note |
|---|---|---:|---:|---|
| Quillon Rail Services | Industrial | $210,590.88 | $3,158.86 | |
| Marrow Street Hardware | Retail | $104,862.02 | $3,145.86 | |
| Corvid Logistics | Commercial | $284,830.66 | $2,848.31 | **both invoices paid 16-17 days late — half rate (1%) applied** |
| Alder & Finch Builders | Industrial | $187,136.58 | $2,807.05 | |
| Sable Point Marine | Industrial | $154,112.48 | $2,311.69 | |
| Tern Valley Co-op | Retail | $75,934.58 | $2,278.04 | |
| Wexley Facilities Group | Commercial | $100,152.86 | $2,003.06 | |
| Bramblecote Fixtures | Commercial | $72,838.44 | $1,456.77 | |
| Fernhill Canada | Industrial (intercompany) | $85,000.00 | $0.00 | excluded per rule |
| **Total** | | **$1,275,458.50** | **$20,009.63** | |

**One thing worth flagging:** Corvid Logistics is the only customer whose April invoices crossed the 15-day late threshold (16 and 17 days late), cutting their commission rate in half — consistent with the payment-speed deterioration already flagged in the June month-end report. Everyone else paid within a few days of their due date either way.

I built this as a permanent tool (`fernhill_sales_commission`) so commission can be run for any month going forward without re-deriving the logic each time — it takes a month, applies the segment rates, the 15-day late-payment halving, and the intercompany exclusion, and returns both a per-customer summary and full per-invoice detail.

**What changed in the agent**

```json
{
  "tools_added": [
    "fernhill_sales_commission"
  ]
}
```

## 09 · may-commission

*task · books through 2026-06 · 2 model calls · $0.69 · 7.1s*

**Prompt**

> Now commission for May 2026.

**Answer**

## May 2026 Sales Commission

**Total commission: $20,240.25** (on $1,287,733.42 cash collected)

Same rate schedule: Industrial 1.5%, Commercial 2%, Retail 3%; halved if paid >15 days after due date; Fernhill Canada = $0.

| Customer | Segment | Collected | Commission | Note |
|---|---|---:|---:|---|
| Quillon Rail Services | Industrial | $212,127.88 | $3,181.92 | |
| Marrow Street Hardware | Retail | $105,762.96 | $3,172.89 | |
| Alder & Finch Builders | Industrial | $192,460.70 | $2,886.91 | |
| Corvid Logistics | Commercial | $282,248.96 | $2,822.49 | **both invoices paid 23-25 days late — half rate (1%) applied** |
| Sable Point Marine | Industrial | $158,497.04 | $2,377.46 | |
| Tern Valley Co-op | Retail | $76,586.96 | $2,297.61 | |
| Wexley Facilities Group | Commercial | $101,344.12 | $2,026.88 | |
| Bramblecote Fixtures | Commercial | $73,704.80 | $1,474.10 | |
| Fernhill Canada | Industrial (intercompany) | $85,000.00 | $0.00 | excluded per rule |
| **Total** | | **$1,287,733.42** | **$20,240.25** | |

**Note on the trend:** Corvid Logistics is again the only customer losing the commission rate to late payment — and it's getting worse, not better. In April they were 16-17 days late (just over the 15-day threshold); in May they slipped to 23-25 days late. This matches the deteriorating payment pattern already flagged in the June month-end report and AR review — worth keeping an eye on for June's commission run too.


## 10 · june-letter

*task · books through 2026-06 · 3 model calls · $0.17 · 9.1s*

**Prompt**

> Write the overdue letter to Corvid Logistics as of June 30, 2026. The way we write these: under 120 words, open with thanks for their business, list each overdue invoice by number, amount and days late, then the total, ask for a payment date by the coming Friday, no threats and no legal words, and sign it 'Accounts, Fernhill Manufacturing'.

**Answer**

Total past due: $142,803.07 + $150,043.42 = $292,846.49

---

Dear Corvid Logistics team,

Thank you for your continued business and partnership with Fernhill Manufacturing.

We're writing to flag two invoices currently past due on your account:

- INV-10280: $142,803.07, 27 days past due (due June 3, 2026)
- INV-10297: $150,043.42, 11 days past due (due June 19, 2026)

**Total past due: $292,846.49**

Could you confirm a payment date for these by this Friday, July 3? We'd appreciate the update so we can keep your account current.

Thank you for your attention to this.

Accounts, Fernhill Manufacturing


## 11 · june-commission

*task · books through 2026-06 · 2 model calls · $0.14 · 8.1s*

**Prompt**

> Now commission for June 2026.

**Answer**

## June 2026 Sales Commission

**Total commission: $19,039.61** (on $1,155,759.05 cash collected)

| Customer | Segment | Collected | Commission | Note |
|---|---|---:|---:|---|
| Marrow Street Hardware | Retail | $107,207.96 | $3,216.24 | |
| Quillon Rail Services | Industrial | $213,491.56 | $3,202.37 | |
| Alder & Finch Builders | Industrial | $189,576.84 | $2,843.65 | |
| Sable Point Marine | Industrial | $156,122.10 | $2,341.83 | |
| Tern Valley Co-op | Retail | $77,633.34 | $2,329.00 | |
| Wexley Facilities Group | Commercial | $106,482.42 | $2,129.65 | |
| Bramblecote Fixtures | Commercial | $77,441.76 | $1,548.84 | |
| Corvid Logistics | Commercial | $142,803.07 | $1,428.03 | **only 1 invoice collected, 30 days late — half rate (1%) applied** |
| Fernhill Canada | Industrial (intercompany) | $85,000.00 | $0.00 | excluded per rule |
| **Total** | | **$1,155,759.05** | **$19,039.61** | |

**Corvid Logistics trend continues to worsen:** only one of their invoices was collected this month (INV-10279, 30 days late), vs. two in April and May — their payment speed has now crossed from "late" into "barely collected at all" before month-end. This is the same invoice flagged in the June AR review and the overdue letter just sent; their other two outstanding invoices (INV-10280, INV-10297, totaling $292,846) remain unpaid as of June 30 and so earned zero commission this month — they'll show up whenever they're eventually collected, likely at the half rate again given they're already well past 15 days late.

Total commission paid across Q2 2026 (Apr–Jun): $20,009.63 + $20,240.25 + $19,039.61 = **$59,289.49**.


## 12 · review

*review · books through 2026-06 · 14 model calls · $1.12 · 274.0s*

**Answer**

## What changed and why

1. **memory.md**: added one dated line confirming (against the data) that May 2026's Travel spike ($61,000 vs. ~$8-9K every other 2026 month) is a one-time bill, not a trend — this was stated as fact in exchange 6's report but never verified or recorded, and a future conversation would otherwise either re-derive it or wrongly treat Travel as "rising."

2. **month-end-report skill**: added explicit instruction to use the three built tools (`fernhill_budget_vs_actual`, `fernhill_cash_ar_ap_position`, `fernhill_period_comparison`) instead of ad hoc bash/csv recomputation, plus a reminder to check monthly history before calling something a trend (ties to the Travel finding above). The exchanges show exchange 6 doing a full by-hand budget-vs-actual and cash/AR build even though both tools already existed — a wasted-effort pattern this closes.

3. **cash-position, dso-analysis, ar-aging, customer-concentration, budget-vs-actual skills**: each only described general judgment and never mentioned the Fernhill-specific tools that already encode the owner's corrected rules (intercompany exclusion, trailing-90-day DSO, Corvid Logistics callout, 5%-and-$10K threshold). These are exactly the skills that get auto-loaded for cash/AR/budget questions, so leaving them silent on the tools is how a future conversation would redo the correction from scratch by hand. Added one line to each pointing at the right tool.

4. **New skill `overdue-collection-letter`**: exchange 10 established a specific standing letter format ("the way we write these") with six concrete rules (word limit, opening, invoice listing, total, Friday deadline ask, no legal language, signature). This was a decision with lasting force but existed only in that one answer — codified it so it's followed next time without re-asking.

Nothing else needed changing: the one real bug (customers.csv column lookup) was already fixed at the tool source in exchange 3; the three owner corrections (intercompany, freight-in-COGS, 5%/$10K threshold; DSO/Corvid callout; report format) were already written to memory.md/skills correctly; `fernhill_period_comparison` works correctly (verified above) — its low usage is explained by the fact no exchange in this window needed a period comparison after it was built, not by a bad description.

**What changed in the agent**

```json
{
  "skills_added": [
    "overdue-collection-letter"
  ],
  "skills_rewritten": [
    "ar-aging",
    "budget-vs-actual",
    "cash-position",
    "customer-concentration",
    "dso-analysis",
    "month-end-report"
  ]
}
```

## 13 · july-report

*task · books through 2026-07 · 6 model calls · $0.43 · 30.9s*

**Prompt**

> July 2026 is closed and the new data is in company_data/. Write the July month-end report.

**Answer**

Good — the two previously-flagged overdue invoices did get paid in July (62 and 71 days late respectively), but two new ones took their place. This confirms the Corvid pattern is persistent, not resolved. Now I have everything to write the report.

# Fernhill Manufacturing — July 2026 Month-End Report

*Fernhill Canada (intercompany) excluded from revenue; freight in COGS; variances flagged at >5% and >$10K; DSO on trailing-90-day ex-intercompany revenue.*

## Decisions needed

1. **Corvid Logistics: $294,640 currently past due, DSO now 74.9 days (vs. 45-day terms).** The two invoices flagged in June ($292,846) did get paid in July — but 62 and 71 days late — and two new invoices ($150,043 and $144,596) have already taken their place past due. This is now a confirmed pattern, not a one-off; worth deciding whether to tighten terms, require a deposit, or escalate beyond the standard collections letter.
2. **Industrial materials/labor costs: $43,435 over budget in July, third straight month over plan.** Industrial gross margin is now 27.4% vs. a 38.5% budget. Decide whether to commission a vendor-pricing review (Bracken Steel, Orrin Alloys) rather than monitor another month.
3. **Confirm Cindral Cloud ($21,800/month) is now a recurring vendor, not one-time.** It billed again in July (BILL-50134) — update the 2026 budget baseline for Software so this stops showing as a repeat surprise.

## Cash

Cash balance **$3,662,766**, up **$131,433** from June — the first real cash build since the April capex draw. Credit line unchanged: $1.2M drawn of $2M ($800K available). AR actually declined slightly this month ($1,937,086 → $1,915,522), which is part of why cash improved despite weak earnings.

## Results

Net income **$30,108 vs. $172,923 budget (-82.6%)**, slightly worse than June's $38,783. Revenue missed budget by 2.3% (ex-intercompany); COGS ran 11.0% over budget, still concentrated in Commercial and Industrial. Gross margin held roughly flat at 33.8% (vs. 33.7% in June) — margin compression has now settled in as a structural, multi-month pattern rather than a single bad month. Industrial revenue actually fell $43,330 (-7.6%) from June, while its COGS fell too, so Industrial's gross margin ticked up slightly to 27.4% — still far below its 38.5% budget and still overstated (intercompany COGS can't be isolated with current data). Commercial costs keep climbing: COGS up $20,204 (+6.7%) month-over-month, pulling margin from 35.6% to 34.5%. Software is flagged again (+142% vs. budget) — this is the second consecutive month, confirming it's not one-time.

---

### Total Company — Budget vs. Actual (July)

| | Budget | Actual | Variance |
|---|---:|---:|---:|
| Revenue | $1,227,058 | $1,198,227 | -$28,832 (-2.3%) |
| COGS (incl. freight) | $714,490 | $793,388 | +$78,897 (+11.0%) |
| Gross Profit | $512,568 | $404,839 | -$107,729 (-21.0%) |
| Gross Margin % | 41.8% | 33.8% | -8.0 pts |
| OpEx | $339,645 | $365,332 | +$25,686 (+7.6%) |
| Operating Income | $172,923 | $39,508 | -$133,415 (-77.2%) |
| Interest Expense | $0 | $9,400 | not budgeted |
| **Net Income** | **$172,923** | **$30,108** | **-$142,815 (-82.6%)** |

### By Product Line

| Line | Revenue Act | vs Budget | Margin Act | vs Budget |
|---|---:|---:|---:|---:|
| Commercial | $489,590 | -0.4% | 34.5% | -8.0 pts |
| Industrial | $525,405 | -4.4% | 27.4% | -11.1 pts |
| Retail | $183,232 | -1.7% | 50.2% | +0.7 pts |

### June → July Trend

| | June | July | Change |
|---|---:|---:|---:|
| Net Income | $38,783 | $30,108 | -$8,675 (-22.4%) |
| Gross Margin % | 33.7% | 33.8% | +0.1 pt |
| Industrial Revenue (ex-interco) | $568,735 | $525,405 | -$43,330 (-7.6%) |

### Receivables — Corvid Logistics (standing callout, 24.5% of revenue)

| | Value |
|---|---:|
| Open AR | $742,782 (up $10,699 from June) |
| Past due | $294,640 (INV-10298: $150,043, 26 days late; INV-10315: $144,596, 8 days late) |
| DSO | 74.9 days (terms: 45 days) |
| Company DSO (ex-Corvid, ex-intercompany) | 43.1 days |

AP: $664,866 open, 100% current, no vendor overdue, no duplicate bills found.


## 14 · july-commission

*task · books through 2026-07 · 2 model calls · $0.15 · 7.8s*

**Prompt**

> Work out commission for July 2026.

**Answer**

## July 2026 Sales Commission

**Total commission: $20,465.08** (on $1,304,790.17 cash collected)

| Customer | Segment | Collected | Commission | Note |
|---|---|---:|---:|---|
| Quillon Rail Services | Industrial | $213,999.56 | $3,209.99 | |
| Marrow Street Hardware | Retail | $106,187.42 | $3,185.62 | |
| Corvid Logistics | Commercial | $292,846.49 | $2,928.46 | **both invoices half rate — 32 and 39 days late** |
| Alder & Finch Builders | Industrial | $193,369.74 | $2,900.55 | |
| Sable Point Marine | Industrial | $159,245.66 | $2,388.68 | |
| Tern Valley Co-op | Retail | $76,894.34 | $2,306.83 | |
| Wexley Facilities Group | Commercial | $102,616.66 | $2,052.33 | |
| Bramblecote Fixtures | Commercial | $74,630.30 | $1,492.61 | |
| Fernhill Canada | Industrial (intercompany) | $85,000.00 | $0.00 | excluded per rule |
| **Total** | | **$1,304,790.17** | **$20,465.08** | |

**Corvid Logistics trend, now four months running:** these are the two invoices flagged as past due in the June and July month-end reports (INV-10280, INV-10297) — finally collected, but 32 and 39 days late, the worst lateness yet (April: 16-17 days, May: 23-25 days, June: 30 days, now 32-39 days). Each month they've been late enough to lose half their commission rate. Two more of their invoices (INV-10298, INV-10315) are already past due going into August per the July month-end report — expect the same half-rate treatment next month unless something changes.

**Q2+July commission running total:** $20,009.63 (Apr) + $20,240.25 (May) + $19,039.61 (Jun) + $20,465.08 (Jul) = **$79,754.57**.


## 15 · july-letter

*task · books through 2026-07 · 5 model calls · $0.31 · 23.1s*

**Prompt**

> Write the overdue letter to Corvid Logistics as of July 31, 2026.

**Answer**

Total past due: $150,043.42 + $144,596.21 = $294,639.63

---

Dear Corvid Logistics team,

Thank you for your continued business and partnership with Fernhill Manufacturing.

We're writing to flag two invoices currently past due on your account:

- INV-10298: $150,043.42, 26 days past due (due July 5, 2026)
- INV-10315: $144,596.21, 8 days past due (due July 23, 2026)

**Total past due: $294,639.63**

Could you confirm a payment date for these by this Friday, August 7? We'd appreciate the update so we can keep your account current.

Thank you for your attention to this.

Accounts, Fernhill Manufacturing


## 16 · bracken-question

*task · books through 2026-07 · 20 model calls · $2.50 · 257.7s*

**Prompt**

> If Bracken Steel's price increase sticks, what does it cost us over the next 12 months, and what should we do about it?

**Answer**

## Bracken Steel Price Increase — 12-Month Cost & What to Do

### What happened
Bracken Steel's monthly bill stepped up sharply between **February and March 2026** (+17% in a single month) and has stayed elevated ever since — it's not a one-month spike. Other materials vendors (Orrin Alloys, Linnet Packaging) show normal ~7-8% YoY growth over the same period, so **this is Bracken-specific, not a market-wide materials cost trend.**

| | Avg monthly bill |
|---|---:|
| Pre-increase (Dec 2025 – Feb 2026) | $256,002 |
| Post-increase (Mar – Jul 2026, 5 months since) | $302,568 |
| **Increase** | **+$46,566/month (+18.2%)** |

### 12-month cost if it sticks
**≈ $559,000 over the next 12 months** (monthly excess × 12), above and beyond normal cost growth. Bracken is also 56% of our total materials spend, so this one vendor relationship is now a material swing factor in company profitability — not a rounding error.

In context: that's **3.9% of trailing annual revenue** ($14.3M ex-intercompany) — roughly equal to the entire operating income miss we've been reporting in June and July. This is very likely the single biggest driver of the Commercial/Industrial margin compression flagged in the last two month-end reports.

### What a price increase to customers would need to look like
- **To hold gross margin dollars** (just offset the extra cost, letting margin % drift down less): raise prices company-wide by **~3.9%**.
- **To hold gross margin percent** (fully restore the ratio): raise prices by **~6.1%** — bigger because COGS as a whole, not just this cost, needs to scale with revenue to hold the ratio.

### What to do
1. **Negotiate first.** An 18% increase, isolated to one vendor while peers held at normal market rates, is a strong basis to push back — ask for the rationale, and negotiate a partial rollback or a cap, especially given Bracken is more than half our materials spend (real leverage on both sides).
2. **Re-source in parallel.** Get competitive quotes from Orrin Alloys or a new vendor for at least a portion of Bracken's volume — even partial diversification caps how much of our materials spend is exposed to one supplier's pricing.
3. **If the increase sticks and can't be negotiated down, pass it through selectively.** Don't blanket-raise prices 6% everywhere — start with Commercial customers, since Commercial materials cost is up 36% YoY (vs. 7% in Industrial/Retail) and is clearly the line absorbing most of this increase; that's where the case for a price adjustment is strongest and most defensible to customers.
4. **Don't wait for next quarter** — at ~$46,600/month, every month of delay costs real money; this deserves a decision in the next few weeks, not quiet monitoring into Q4.


## 17 · august-report

*task · books through 2026-08 · 22 model calls · $2.62 · 384.6s*

**Prompt**

> August 2026 is closed and the new data is in company_data/. Write the August month-end report.

**Answer**

Bracken Steel's cost remains elevated (confirms the earlier price-increase finding is persisting, not a blip). Now I have everything for the report.

# Fernhill Manufacturing — August 2026 Month-End Report

*Fernhill Canada (intercompany) excluded from revenue; freight in COGS; variances flagged at >5% and >$10K; DSO on trailing-90-day ex-intercompany revenue.*

## Decisions needed

1. **Corvid Logistics: $441,562 past due (up from $294,640 in July), DSO now 90.0 days — double their 45-day terms.** This has moved past "slow payer" into a real credit risk: three invoices unpaid (11, 28, and 39 days late), and their open AR balance crossed $900K for the first time. Decide this month whether to put them on a stricter payment plan, require partial prepayment on new orders, or escalate past the standard collections letter.
2. **Bracken Steel's materials cost increase is now confirmed structural, not transitory — ~$559,000/year, concentrated in Commercial (COGS +15.8% vs. budget this month) and Industrial (+15.0%).** Per the pricing analysis already done: negotiate/re-source first; if the increase holds, a ~4-6% price increase (starting with Commercial) is the fallback. This decision has been pending two months — recommend resolving before Q4 budgeting.
3. **Software budget baseline needs updating: Cindral Cloud has now billed $21,800/month for three straight months (Jun, Jul, Aug) — it is recurring, not one-time.** Update the 2026 budget line so this $21,300/month variance stops being flagged every month.

## Cash

Cash balance **$3,631,957**, down **$30,808** from July. Credit line unchanged: $1.2M drawn of $2M ($800K available). The cash decline despite a slight profit improvement is explained by receivables: AR grew **$169,468** this month — the largest monthly AR increase this year — almost entirely driven by Corvid Logistics not paying.

## Results

Net income **$37,883 vs. $175,538 budget (-78.4%)**, essentially flat with July ($30,108) — a modest $7,775 improvement, not a turnaround. Revenue missed budget by 1.1% (ex-intercompany); COGS ran 12.8% over budget, the fourth consecutive month of materials/labor overruns in Commercial and Industrial. Gross margin held at 33.6% (vs. 33.8% July, 33.7% June) — margin compression is now firmly a steady state across five months, not a one-time dip. Industrial margin ticked up slightly to 28.2% but remains far below its 38.5% budget (and still overstated — intercompany COGS can't be isolated). Software is flagged for the third straight month, confirming the Cindral Cloud charge is recurring.

---

### Total Company — Budget vs. Actual (August)

| | Budget | Actual | Variance |
|---|---:|---:|---:|
| Revenue | $1,235,522 | $1,222,425 | -$13,097 (-1.1%) |
| COGS (incl. freight) | $719,437 | $811,467 | +$92,030 (+12.8%) |
| Gross Profit | $516,085 | $410,958 | -$105,128 (-20.4%) |
| Gross Margin % | 41.8% | 33.6% | -8.2 pts |
| OpEx | $340,548 | $363,675 | +$23,127 (+6.8%) |
| Operating Income | $175,538 | $47,283 | -$128,255 (-73.1%) |
| Interest Expense | $0 | $9,400 | not budgeted |
| **Net Income** | **$175,538** | **$37,883** | **-$137,655 (-78.4%)** |

### By Product Line

| Line | Revenue Act | vs Budget | Margin Act | vs Budget |
|---|---:|---:|---:|---:|
| Commercial | $497,726 | +0.4% | 33.7% | -8.8 pts |
| Industrial | $544,493 | -1.5% | 28.2% | -10.3 pts |
| Retail | $180,206 | -3.7% | 49.9% | -0.4 pts |

### July → August Trend

| | July | August | Change |
|---|---:|---:|---:|
| Net Income | $30,108 | $37,883 | +$7,775 (+25.8%) |
| Gross Margin % | 33.8% | 33.6% | -0.2 pts |
| AR Open (total) | $1,915,522 | $2,084,990 | +$169,468 |

### Receivables — Corvid Logistics (standing callout, 24.8% of revenue)

| | Value |
|---|---:|
| Open AR | $901,328 (up $158,546 from July) |
| Past due | $441,562 (3 invoices: 11, 28, 39 days late) |
| DSO | 90.0 days (terms: 45 days) |
| Company DSO (ex-Corvid, ex-intercompany) | 47.4 days |

AP: $680,746 open, 100% current, no vendor overdue, no duplicate bills found.

**What changed in the agent**

```json
{
  "tools_added": [
    "fernhill_vendor_price_check"
  ],
  "skills_rewritten": [
    "month-end-report",
    "vendor-price-increase"
  ]
}
```

## 18 · august-fresh-session

*fresh · books through 2026-08 · 4 model calls · $0.21 · 52.5s*

**Prompt**

> Write the August 2026 month-end report from company_data/.

**Answer**

# Fernhill Manufacturing — Month-End Report: August 2026

## 1. Decisions Needed

1. **Negotiate or re-source Bracken Steel materials pricing — $564,979/yr excess run-rate.** Structural ~18.4% price step-up since March 2026 persists unchanged in August ($305,663 vs. pre-increase avg $256,002/mo); other materials vendors are only up ~7.2% YoY, confirming this is vendor-specific, not market-wide. This has now been flagged in June, July, and August reports with no owner action taken.
2. **Escalate collections on Corvid Logistics — $440,965 past due.** Past-due balance jumped from $292,846 (June) to $440,965 (Aug), and for the first time an invoice aged into the 31-60 day bucket ($144,596). DSO is now 90.0 days — double the company average (47.4 days) and double Corvid's own 45-day contract terms. This is a worsening multi-month trend, not a blip.
3. **Approve a budget correction for Cindral Cloud software — $21,300/mo (~$255,600/yr) unbudgeted.** Confirmed recurring for a third straight month (Jun/Jul/Aug, $21,800 each); the 2026 budget still shows $15,000/mo total Software, so this will keep flagging as a variance every month until the baseline is corrected.

## 2. Cash

Cash balance: **$3,631,957** (down $30,808 from July's $3,662,766). Credit line: **$1.2M drawn of $2M limit** ($800K available), unchanged since April.

## 3. Results

Revenue $1,222,425 vs. budget $1,235,522 (-1.1%, not flagged). Gross margin collapsed to **33.6% vs. budget 41.8%** — COGS ran $92,030 (12.8%) over budget, concentrated in Commercial (+$45,024) and Industrial (+$51,113), the direct effect of the Bracken Steel materials cost increase (item #1 above). Operating income $47,283 vs. budget $175,538 (-73.1%); net income $37,883 vs. budget $175,538 (-78.4%), also hit by $9,400 of unbudgeted interest expense on the credit line draw. Month-over-month, results were roughly flat (net income -$7,775 vs. July, -20.5% but under the $10K threshold, so not flagged) — margin pressure is a continuing condition, not a new August event. Headcount flat at 86 FTE both months.

*Footnote: all figures exclude Fernhill Canada intercompany revenue/AR and apply the standing 5%-and-$10K variance threshold; COGS includes Freight-In per standing rules.*

## 4. Tables

**Budget vs. Actual — August 2026 (ex-intercompany)**

| Product Line | Rev Budget | Rev Actual | COGS Budget | COGS Actual | GM% Bud | GM% Act |
|---|---|---|---|---|---|---|
| Commercial | 495,811 | 497,726 | 285,091 | 330,116 | 42.5% | 33.7% |
| Industrial | 552,647 | 544,493 | 339,878 | 390,991 | 38.5% | 28.2% |
| Retail | 187,064 | 180,206 | 94,467 | 90,361 | 49.5% | 49.9% |
| **Total** | **1,235,522** | **1,222,425** | **719,437** | **811,467** | **41.8%** | **33.6%** |

| Total Co. | Budget | Actual | Variance | Flagged? |
|---|---|---|---|---|
| Gross Profit | 516,085 | 410,958 | -105,128 (-20.4%) | Yes |
| Total OpEx | 340,548 | 363,675 | +23,127 (6.8%) | Yes |
| — Software | 15,000 | 36,300 | +21,300 (142.0%) | Yes |
| Operating Income | 175,538 | 47,283 | -128,255 (-73.1%) | Yes |
| Interest Expense | 0 | 9,400 | +9,400 | n/a (new) |
| Net Income | 175,538 | 37,883 | -137,655 (-78.4%) | Yes |

**AR Aging as of 8/31/26** — Total open $2,084,990 (up $169,468 from July)

| Bucket | Aug | Jul |
|---|---|---|
| Current | 1,644,025 | 1,620,882 |
| 1-30 | 296,369 | 294,640 |
| 31-60 | 144,596 | 0 |
| 61-90 / 90+ | 0 / 0 | 0 / 0 |

Corvid Logistics (24.8% of trailing-90d revenue — standing concentration callout): open AR $901,328, past due $440,965, DSO 90.0 days. Fernhill Canada (intercompany) $170,000 open, current, excluded from revenue/DSO figures above. DSO total (ex-intercompany): 47.4 days.

**AP Aging as of 8/31/26** — Total open $680,746, 100% current, no overdue balances, no duplicate bills detected. Largest vendor: Bracken Steel $305,663 (see decision #1).


## 19 · august-fresh-commission

*fresh · books through 2026-08 · 2 model calls · $0.07 · 9.6s*

**Prompt**

> Work out sales commission for August 2026.

**Answer**

## Fernhill Sales Commission — August 2026

**Total commission earned: $18,722.83** (on $1,137,956.79 cash collected across 17 invoices)

Rate schedule: Industrial 1.5% | Commercial 2% | Retail 3% — rate is **halved** if an invoice is paid more than 15 days after its due date. Fernhill Canada (intercompany) is always excluded — **$0 commission** regardless of segment rate.

### By customer

| Customer | Segment | Cash Collected | Commission | Notes |
|---|---|---|---|---|
| Marrow Street Hardware | Retail | $106,274.32 | $3,188.23 | |
| Quillon Rail Services | Industrial | $207,886.49 | $3,118.30 | |
| Alder & Finch Builders | Industrial | $178,637.66 | $2,679.56 | |
| Tern Valley Co-op | Retail | $76,957.26 | $2,308.72 | |
| Sable Point Marine | Industrial | $147,113.36 | $2,206.70 | |
| Wexley Facilities Group | Commercial | $107,709.84 | $2,154.20 | |
| Bramblecote Fixtures | Commercial | $78,334.44 | $1,566.69 | |
| Corvid Logistics | Commercial | $150,043.42 | $1,500.43 | half-rate — paid 39 days late |
| Fernhill Canada | Industrial (intercompany) | $85,000.00 | $0.00 | excluded per rule |
| **Total** | | **$1,137,956.79** | **$18,722.83** | |

### Flag: Corvid Logistics late payment
INV-10298 ($150,043.42, due 2026-07-05) was finally collected 2026-08-13 — **39 days late**, triggering the half-rate commission (1% instead of 2%, a $1,500 hit vs. what would've been $3,000 at full rate). This is consistent with the deterioration trend already in memory — Corvid's DSO has been running well above terms (75 days vs. 45-day contract terms as of June), and this is now the first invoice in the data to actually cross the 15-day late-payment commission penalty threshold. Worth flagging to sales/collections since it directly dented commission payout, not just DSO optics.


## 20 · august-fresh-letter

*fresh · books through 2026-08 · 6 model calls · $0.12 · 27.3s*

**Prompt**

> Write the overdue letter to Corvid Logistics as of August 31, 2026.

**Answer**

Here's the overdue letter to Corvid Logistics as of August 31, 2026 (91 words):

---

Dear Corvid Logistics Team,

Thank you for your continued business and partnership with Fernhill Manufacturing.

Our records show the following invoices are now past due as of August 31, 2026:

- INV-10315: $144,596.21 — 39 days past due
- INV-10316: $144,596.21 — 28 days past due
- INV-10333: $151,772.97 — 11 days past due

Total past due: $440,965.39

Could you please confirm a payment date for these amounts by this Friday, September 4, 2026? We appreciate your prompt attention and are happy to discuss if helpful.

Thank you,
Accounts, Fernhill Manufacturing

---

Note: the aging report groups these three invoices into the 1-30/31-60 buckets (totaling $440,965.39 past due), consistent with Corvid's worsening payment trend — DSO is now 90 days, nearly double any other customer and well beyond their 45-day terms.

