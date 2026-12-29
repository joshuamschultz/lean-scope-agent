
## 01 · first-look

*task · books through 2026-06 · 19 model calls · $0.29 · 107.8s*

**Prompt**

> I run Fernhill Manufacturing. You are our new finance assistant. Our books are in company_data/ as CSV files, closed through June 2026. Learn what is there, then tell me in plain words how the first half of 2026 went compared with the first half of 2025.

**Answer**

Now I have a full picture. Let me pull it together.

## Fernhill Manufacturing — H1 2026 vs H1 2025

**Bottom line: Revenue grew, but profit shrank.** Sales are up a healthy 6.8%, but costs grew faster, so we made about $182,000 less profit than the same six months last year — even though the top line looks stronger.

**The numbers**

| | H1 2025 | H1 2026 | Change |
|---|---|---|---|
| Revenue | $7.25M | $7.74M | +$490K (+6.8%) |
| Gross profit | $3.01M | $3.00M | –$7K |
| Gross margin | 41.6% | 38.8% | –2.7 pts |
| Operating income | $1.07M | $0.91M | –$154K |
| Net income | $1.07M | $0.89M | –$182K (–17%) |

**Why revenue grew:** All three product lines grew — Commercial +10%, Retail +6%, Industrial +5%. Spread across customers, not one big order; no suspicious spike of invoices at the very end of June in either year. One flag: $510K of the revenue each year is to Fernhill Canada, our own related company — worth knowing when judging "real" growth, since that revenue doesn't represent a true third-party sale.

**Why profit fell despite higher sales — margin got squeezed:** Gross margin dropped from 41.6% to 38.8%, which cost us about $220K of profit that higher volume alone couldn't make up.
- Materials costs rose 14% while revenue only rose 7% — materials ate the margin. Commercial was hit hardest: materials up 26% against only 10% more revenue.
- Our main steel supplier, Bracken Steel, raised average bill size from ~$238K to ~$287K per shipment (same 6 shipments both years) — a roughly 20% cost increase per order, consistent with a price increase rather than buying more.
- Labor and freight costs grew roughly in line with volume, not a separate problem.

**Below the gross profit line:**
- A one-time-looking $52,000 travel spike in May 2026 (normal month is ~$9K) — worth asking what that was.
- New $28,200 interest expense in 2026 that didn't exist in 2025 — we drew $1.2M on the credit line in April 2026, tied to a $1.65M capital purchase (capex) that month.
- Software costs up $22K (a new vendor, Cindral Cloud, added in 2026).
- Headcount is basically flat (Production 58→60, Sales 9→9.5) — the cost growth isn't a hiring story.

**Versus budget (H1 2026 actual vs. the 2026 budget):** Revenue beat budget by $308K (+4%), which is good — but materials costs beat (overran) budget by $327K and travel overran budget by $44K (budgeted at $60K, spent $104K, almost entirely that one May spike). Interest expense wasn't budgeted at all ($28K actual). So the budget miss is concentrated in materials cost and the one unplanned travel item, not in a sales shortfall.

**Cash position:** Despite the lower profit, cash on hand is in much better shape — $3.53M at end of June 2026 vs. $2.22M at end of June 2025, up about $1.3M. We also have $1.2M drawn against the $2M credit line (used for the April capex purchase), still $800K of room left there.

**One thing to watch — collections:** At end of June 2026, two invoices totaling about $293K from Corvid Logistics were past due and unpaid (one over three weeks late). Nothing like that existed at the same point in 2025. Worth a collections call.

**In plain terms:** We sold more, but it's costing us more to make what we sell — mainly rising steel/materials prices, especially hurting the Commercial line. That squeeze, plus a one-off travel cost and new loan interest, is why profit came in lower than last year despite a strong sales number. Cash is still up nicely, helped by collections and the credit line draw, but one customer (Corvid Logistics) is starting to pay us late and deserves a follow-up.


## 02 · june-variance

*task · books through 2026-06 · 14 model calls · $0.28 · 80.5s*

**Prompt**

> Build the June 2026 budget-versus-actual for the income statement, by product line and in total. Flag what needs my attention.

**Answer**

## June 2026 Budget vs. Actual

**Bottom line: June missed budget by $62,000 at the operating-income/net-income line (–33%), even though total revenue beat budget.** The miss is concentrated almost entirely in Commercial — a revenue shortfall combined with a materials cost overrun — plus one large unbudgeted software bill.

### By product line

**Industrial — beat budget, but margin a bit soft**
| | Actual | Budget | Diff | % |
|---|---|---|---|---|
| Revenue | $653,735 | $587,177 | +$66,557 | +11.3% ✅ |
| Materials | $273,731 | $234,871 | +$38,860 | +16.5% |
| Labor | $119,738 | $105,692 | +$14,046 | +13.3% |
| Freight | $21,207 | $20,551 | +$656 | +3.2% |
| **Gross profit** | $239,058 | $226,063 | **+$12,995** | +5.7% ✅ |
| Gross margin % | 36.6% | 38.5% | –1.9 pts | |

Revenue beat budget by double digits and gross profit came in ahead too — good news — but materials/labor grew faster than revenue, so margin % still slipped. Volume-driven, not alarming on its own.

**Commercial — the problem child this month**
| | Actual | Budget | Diff | % |
|---|---|---|---|---|
| Revenue | $466,439 | $487,005 | **–$20,566** | **–4.2%** 🚩 |
| Materials | $205,542 | $180,192 | **+$25,350** | **+14.1%** 🚩 |
| Labor | $79,464 | $82,791 | –$3,327 | –4.0% |
| Freight | $15,582 | $17,045 | –$1,463 | –8.6% |
| **Gross profit** | $165,851 | $206,977 | **–$41,126** | **–19.9%** 🚩 |
| Gross margin % | 35.6% | 42.5% | **–6.9 pts** | |

This line alone wiped out nearly all the extra profit the other two lines generated. Two things stacked up:
- Revenue has been running below budget basically all year (Jan –1.7% through June –4.2%), so this isn't a one-month dip — it's a persistent shortfall.
- Materials cost jumped sharply starting in March (+18%) and has stayed high every month since (+14–23% over budget), while revenue did not grow to match. This lines up with the Bracken Steel per-shipment cost increase I flagged in the H1 comparison — Commercial is absorbing that materials cost increase without offsetting volume or price.

**Retail — essentially on plan, no action needed**
Revenue –1.3%, gross profit –$1,629 (–1.8%). Immaterial.

### Corporate overhead — two flags

| Account | Actual | Budget | Diff | % |
|---|---|---|---|---|
| Software | $36,300 | $15,000 | **+$21,300** | **+142%** 🚩 |
| Interest Expense | $9,400 | $0 | **+$9,400** | new 🚩 |
| Professional Fees | $19,891 | $16,000 | +$3,891 | +24.3% |
| Salaries & Benefits | $224,746 | $224,746 | $0 | on plan |
| Rent | $38,000 | $38,000 | $0 | on plan |
| Marketing | $22,301 | $24,000 | –$1,699 | –7.1% |
| Travel | $8,959 | $10,000 | –$1,041 | –10.4% (back to normal after May's spike) |
| Utilities | $11,761 | $11,000 | +$761 | +6.9% |

- **Software (+$21,300):** driven by a new vendor, Cindral Cloud ($21,800 in June), stacked on top of the existing Halberd Software bill. This wasn't in the budget at all — worth confirming whether it's a new recurring tool (meaning the 2026 budget needs updating for the rest of the year) or a one-time implementation cost.
- **Interest expense ($9,400, unbudgeted):** this is the monthly cost of the $1.2M drawn on the credit line in April (used for the $1.65M April capex purchase). $9,400/month on $1.2M works out to roughly a 9.4% annual rate. It will keep recurring every month the line stays drawn, so the budget should be updated going forward rather than treated as a one-off variance.

### Total company — June 2026

| | Actual | Budget | Diff |
|---|---|---|---|
| Revenue | $1,303,256 | $1,259,759 | +$43,497 (+3.5%) |
| COGS | $808,115 | $734,858 | +$73,257 |
| Gross profit | $495,141 | $524,901 | **–$29,760** |
| Opex (incl. interest) | $380,758 | $338,746 | +$42,012 |
| **Operating/Net income** | **$123,783** | **$186,155** | **–$62,372 (–33.5%)** |

### What needs your attention, ranked

1. **Commercial materials cost overrun** — biggest single driver of the miss (+$25K in June, +$41K gross profit hit). Tied to the steel vendor price increase already flagged; Commercial is the line most exposed to it and isn't generating enough volume to absorb it. Recommend a pricing or vendor conversation specific to this line.
2. **Commercial revenue running below budget every month this year** (not just June) — a trend, not noise. Worth a root-cause conversation with sales/ops on that line.
3. **New Software vendor $21.8K not in budget** — confirm if recurring; if so, update the 2026 budget for July–December.
4. **Interest expense ($9,400/month, unbudgeted)** — will keep recurring monthly at this level as long as the $1.2M credit line draw stands; build it into the forecast rather than treating it as a flux item each month.
5. Industrial and Retail are not concerns this month — Industrial actually outperformed on gross profit dollars.


## 03 · fb-company-rules

*feedback · books through 2026-06 · 18 model calls · $1.00 · 388.0s*

**Prompt**

> Three company rules, for every number you give me from now on. One: Fernhill Canada is our own subsidiary. Its sales are intercompany and come out of revenue everywhere. Two: gross margin is after freight-in; freight is part of cost of goods. Three: only flag a variance if it is over 5% AND over $10,000. Fix whatever produced the June numbers so this stays fixed.

**Answer**

Now let me present the corrected June 2026 analysis.

## CORRECTED: June 2026 Budget vs. Actual

I rebuilt this from scratch applying your three rules, and also built them permanently into a tool (`budget_vs_actual`) and into the budget-vs-actual skill so this doesn't drift again. Here's what changed and the corrected numbers.

**What was wrong before:**
- Industrial revenue included $85,000/month of intercompany sales to Fernhill Canada, inflating both actual and budget revenue and gross profit for that line and for the total.
- I showed gross margin before freight, overstating margin.
- I flagged Commercial revenue (–4.2%, under the 5% threshold) and Interest Expense (+$9,400, under $10K) — both should **not** have been flagged. I also missed Industrial's materials and labor overruns, which **do** clear both bars.

### By product line (intercompany removed, freight in COGS)

**Industrial**
| | Actual | Budget | Diff | % | Flag |
|---|---|---|---|---|---|
| Revenue (ex-intercompany) | $568,735 | $502,177 | +$66,557 | +13.3% | 🚩 |
| Materials | $273,731 | $234,871 | +$38,860 | +16.5% | 🚩 |
| Labor | $119,738 | $105,692 | +$14,046 | +13.3% | 🚩 |
| Freight | $21,207 | $20,551 | +$656 | +3.2% | |
| Gross profit | $154,058 | $141,063 | +$12,995 | +9.2% | 🚩 |
| Gross margin % | 27.1% | 28.1% | | | |

Revenue beat budget strongly, but materials and labor both grew even faster — genuinely flagged this time. Once intercompany's flat $85K is stripped out, Industrial's true margin is much thinner than it looked before (27% vs the 37% I showed last time).

**Commercial**
| | Actual | Budget | Diff | % | Flag |
|---|---|---|---|---|---|
| Revenue | $466,439 | $487,005 | –$20,566 | –4.2% | — (under 5%) |
| Materials | $205,542 | $180,192 | +$25,350 | +14.1% | 🚩 |
| Labor | $79,464 | $82,791 | –$3,327 | –4.0% | |
| Freight | $15,582 | $17,045 | –$1,463 | –8.6% | |
| Gross profit | $165,851 | $206,977 | –$41,126 | –19.9% | 🚩 |
| Gross margin % | 35.6% | 42.5% | | | |

Revenue shortfall itself doesn't clear your threshold, but the materials overrun and the resulting gross-profit hit both do.

**Retail** — nothing flagged, all variances small (revenue –1.3%, gross profit –$1,629/–1.8%).

### Corporate opex
Only **Software** clears both bars: $36,300 actual vs. $15,000 budget, +$21,300 (+142%) 🚩. Everything else — including Interest Expense (+$9,400, under $10K) and Professional Fees (+$3,891, under $10K) — stays below threshold and is correctly unflagged now.

### Total company (ex-intercompany, freight in COGS)
| | Actual | Budget | Diff | % | Flag |
|---|---|---|---|---|---|
| Revenue | $1,218,256 | $1,174,759 | +$43,497 | +3.7% | |
| COGS | $808,115 | $734,858 | +$73,257 | +10.0% | 🚩 |
| Gross profit | $410,141 | $439,901 | –$29,760 | –6.8% | 🚩 |
| Opex | $371,358 | $338,746 | +$32,612 | +9.6% | 🚩 |
| Operating income | $38,783 | $101,155 | –$62,372 | –61.7% | 🚩 |

Note: total revenue growth (+3.7%) no longer clears the threshold on its own — the earlier "revenue beat budget" framing was really a product-line-cost story, not a top-line one.

### What actually needs your attention (4 flagged items, correctly)
1. **Industrial materials & labor overrun** (+$38,860 / +$14,046) — biggest new finding; previously masked by intercompany revenue making the line look fine.
2. **Commercial materials overrun** (+$25,350) driving a –$41,126 gross profit miss — same steel-cost story as before, still real.
3. **Software +$21,300** — new Cindral Cloud vendor, confirm if recurring.
4. **Operating income –$62,372 (–61.7%)** — the bottom-line miss, driven almost entirely by the two materials overruns above.

**What changed in my process:** I built a `budget_vs_actual` tool that hardwires all three rules (intercompany elimination by reading the `intercompany` flag in customers.csv, freight-in-COGS margin, and the 5%-and-$10K flag test), and rewrote the budget-vs-actual skill to document them. Future requests of this kind will use that tool rather than being rebuilt ad hoc.

**What changed in the agent**

```json
{
  "tools_added": [
    "budget_vs_actual"
  ],
  "skills_rewritten": [
    "budget-vs-actual"
  ]
}
```

## 04 · june-working-capital

*task · books through 2026-06 · 11 model calls · $0.34 · 64.7s*

**Prompt**

> Where do we stand on cash, receivables, and payables at the end of June 2026? Who owes us money, and is anything getting worse?

**Answer**

Now I have everything. Let me assemble the answer.

## Cash, Receivables & Payables — End of June 2026

**Cash: $3,531,333**, essentially flat vs. May ($3,535,115, –$3,782) and up sharply from a year ago (June 2025: $2,215,923, +$1.3M / +59%). We're carrying $1,200,000 drawn on the $2,000,000 credit line (unchanged from May — not newly drawn this month), with $800,000 of room left. That draw funded the $1.65M capex purchase back in April.

**Receivables: $1,937,086 owed to us** across 24 open invoices (this excludes nothing — note $170,000 of it, 8.8%, is Fernhill Canada, our own subsidiary, which isn't really "outside" money). Real third-party AR is about $1,767,000.

**Payables: $672,885** across 8 open bills — all current, none overdue. No payables problem this month.

### Who owes us money (open AR by customer, largest first)

| Customer | Open AR | % of total | Status |
|---|---|---|---|
| Corvid Logistics | $732,082 | 37.8% | 🚩 **2 invoices overdue, $292,846** |
| Quillon Rail Services | $322,059 | 16.6% | current |
| Alder & Finch Builders | $193,370 | 10.0% | current |
| Fernhill Canada (intercompany) | $170,000 | 8.8% | n/a — internal |
| Sable Point Marine | $159,246 | 8.2% | current |
| Marrow Street Hardware | $106,187 | 5.5% | current |
| Wexley Facilities Group | $102,617 | 5.3% | current |
| Tern Valley Co-op | $76,894 | 4.0% | current |
| Bramblecote Fixtures | $74,630 | 3.9% | current |

**Concentration risk:** Corvid Logistics alone is 38% of everything we're owed — well above a healthy level for one customer, and it's also the one account with a problem.

### Is anything getting worse? Yes — one customer, clearly trending the wrong way

**Corvid Logistics has gone from a reliable ~45-day payer to a ~63-day payer, and it's still sliding:**

| Period | Avg days to pay |
|---|---|
| 2025 Q1–Q4 | 45–48 days (steady, on 45-day terms) |
| 2026 Q1 | 61 days |
| 2026 Q2 (invoices paid so far) | 75 days |

Every other customer is stable — within a day or two of their 2025 average. This isn't a company-wide collections problem, it's specific to Corvid Logistics. As of June 30, two of their invoices are past due and unpaid:
- **INV-10280** — $142,803, due June 3, now 27 days late
- **INV-10297** — $150,043, due June 19, now 11 days late

That's $292,846 overdue from one customer — and because they're also our largest receivable balance, a continued slide would hit cash flow and concentration risk at the same time.

**Bottom line:** Cash is in good shape and growing, payables are clean, and eight of nine customers pay on time. The one thing that needs action now is Corvid Logistics — call them about the two overdue invoices ($293K) and find out why their payment cycle has stretched from 45 to 75 days over the last two quarters before it stretches further, given they're nearly 38% of our receivables book.


## 05 · fb-dso

*feedback · books through 2026-06 · 9 model calls · $0.84 · 162.9s*

**Prompt**

> DSO must use trailing 90-day revenue, not a full year, and must leave out intercompany. Also, always show Corvid Logistics on its own line. They are over 20% of our revenue, so how they pay is a risk all by itself.

**Answer**

Now let me deliver the corrected report.

## CORRECTED: Cash, Receivables & Payables — End of June 2026

**What was wrong before:** I calculated DSO off a trailing-year payment-speed average (not a proper DSO formula) and buried Corvid Logistics inside a ranked table rather than calling it out as its own standing risk. Fixed both — and built a `cash_ar_ap_position` tool plus updated the dso-analysis and customer-concentration skills so this stays fixed going forward.

### Cash
**$3,531,333**, down slightly from May ($3,535,115, –$3,782) and up $1.3M from June 2025. Credit line: $1.2M drawn of $2M limit, $800K available.

### 🚩 Corvid Logistics — standalone risk (24% of revenue, over the 20% threshold)

This gets its own line because it's **23.9% of trailing-90-day revenue** ($874,885 of $3,653,753) — above the 20% concentration threshold — so how they pay is a risk in its own right, not just one row in a customer table.

| | |
|---|---|
| Open AR | $732,082 (41.4% of all non-intercompany receivables) |
| Corvid-only DSO | **75.3 days** (vs. 45-day terms) |
| Overdue invoices | INV-10280: $142,803 (27 days late); INV-10297: $150,043 (11 days late) — **$292,846 total overdue** |

**Payment trend by quarter (days to pay) — this is getting worse, not stable:**
| Quarter | Avg days to pay |
|---|---|
| 2025 Q1 | 47.7 |
| 2025 Q2 | 45.3 |
| 2025 Q3 | 48.0 |
| 2025 Q4 | 46.3 |
| 2026 Q1 | 61.0 |
| 2026 Q2 | **75.0** |

Steady ~46-48 days through all of 2025, then jumped to 61 days in Q1 2026 and 75 days in Q2 — two consecutive quarters of acceleration, not a blip. Combined with being nearly a quarter of our revenue, this is the single biggest receivables risk on the books.

### Company-wide DSO (corrected methodology)
**43.5 days**, using trailing-90-day revenue ex-intercompany ($3,653,753) against open AR ex-intercompany ($1,767,086). For reference, DSO excluding Corvid entirely would be **33.5 days** — so Corvid alone is adding about 10 days to our overall collection period.

### Receivables — everyone else, by customer (90-day revenue share / open AR)
| Customer | 90-day revenue % | Open AR | Status |
|---|---|---|---|
| Quillon Rail Services | 17.6% | $322,059 | current |
| Alder & Finch Builders | 15.7% | $193,370 | current |
| Sable Point Marine | 13.0% | $159,246 | current |
| Marrow Street Hardware | 8.7% | $106,187 | current |
| Wexley Facilities Group | 8.5% | $102,617 | current |
| Tern Valley Co-op | 6.3% | $76,894 | current |
| Bramblecote Fixtures | 6.2% | $74,630 | current |
| Fernhill Canada (intercompany) | n/a | $170,000 | internal, excluded from DSO/concentration |

None of these are near the 20% threshold or showing any payment slowdown.

### Payables
**$672,885 open, all current — nothing overdue.** Bracken Steel ($303,089), Orrin Alloys ($163,025), and six smaller vendor bills, all within normal terms.

### Bottom line
Cash and payables are clean. The one real problem is Corvid Logistics specifically: they're both a concentration risk (24% of revenue) and a worsening collections risk (45→75 days over two quarters, $293K currently overdue) at the same time — that combination is why it needs its own conversation, not just a mention in a ranked list.

**What I changed to fix this permanently:**
- Built the `cash_ar_ap_position` tool, which computes DSO strictly from trailing-90-day revenue, excludes intercompany from both AR and revenue, and automatically breaks out any customer over 20% of trailing-90-day revenue onto its own line with its own DSO and quarterly trend.
- Rewrote the `dso-analysis` skill to state the 90-day/ex-intercompany rule explicitly.
- Rewrote the `customer-concentration` skill to require the >20% customer always get a standalone call-out, recomputed fresh each time (not hardcoded to Corvid, in case it changes).

**What changed in the agent**

```json
{
  "tools_added": [
    "cash_ar_ap_position"
  ],
  "skills_rewritten": [
    "customer-concentration",
    "dso-analysis"
  ]
}
```

## 06 · june-report

*task · books through 2026-06 · 28 model calls · $1.35 · 650.2s*

**Prompt**

> Write the June 2026 month-end report for me: results, cash, risks, and your suggestions.

**Answer**

# Fernhill Manufacturing — June 2026 Month-End Report

*(all figures exclude Fernhill Canada intercompany sales; gross margin includes freight-in as cost of goods; variances flagged only when over 5% AND over $10,000)*

## Results

**Operating income: $38,783 vs. $101,155 budget — a $62,372 miss (–61.7%).** This is an improvement from May ($16,136 actual, –83.6% vs. budget), but June is still running well below plan.

Revenue (ex-intercompany) was $1,218,256 — up only 3.7% vs. budget, not enough to register as a flag on its own, and actually $8,176 *lower* than May. The real story is cost, not sales:

- **COGS ran +$73,257 (+10.0%) over budget**, pulling gross profit down to $410,141 vs. a $439,901 budget (–$29,760, –6.8%).
- **Opex ran +$32,612 (+9.6%) over budget**, mostly one item (below).

**By product line:**

| Line | Revenue vs budget | Gross profit vs budget | Note |
|---|---|---|---|
| Industrial | +$66,557 (+13.3%) 🚩 | +$12,995 (+9.2%) 🚩 | Strong sales, but materials (+16.5%) and labor (+13.3%) grew even faster |
| Commercial | –$20,566 (–4.2%) | **–$41,126 (–19.9%)** 🚩 | Materials alone +$25,350 (+14.1%); this line is where most of the miss lives |
| Retail | –$2,494 (–1.3%) | –$1,629 (–1.8%) | No issues, on plan |

**Industrial** sold more than budgeted, which is good, but materials and labor costs grew even faster than that extra volume — so the extra revenue didn't convert to proportional profit. **Commercial** is the real problem: it missed its revenue target by a small amount, but materials costs blew through budget by $25,350, wiping out nearly a fifth of its planned gross profit. Both lines point to the same underlying driver: materials costs are outpacing revenue, and this has now shown up two months running (May: Commercial materials +23.2% over budget; June: +14.1%).

**Opex:** only one line clears the flag threshold this month — **Software, +$21,300 (+142%)**, driven by a new vendor (Cindral Cloud, $21,800) added on top of the existing Halberd Software bill. Everything else in opex (salaries, rent, marketing, utilities, professional fees, interest) is within normal range this month. Note: May's one-time travel spike (+$51,000 over budget, a single trip) did not repeat in June — travel was back to $8,959, under budget.

## Cash

**$3,531,333** as of June 30 — down slightly from May ($3,535,115, –$3,782), up $1.3M from a year ago. Credit line: $1.2M drawn of $2M limit (unchanged from May), **$800,000 available**. No new borrowing this month.

## Risks

**1. Corvid Logistics — concentration risk and worsening collections, together.** This is the single biggest flag this month.
- They are **23.9% of trailing-90-day revenue** ($874,885 of $3,653,753) — over the 20% concentration threshold, meaning how they pay is a risk by itself, independent of anything else.
- Their own DSO is **75.3 days** against 45-day terms (company-wide DSO ex-Corvid is 33.5 days — Corvid alone adds ~10 days to the blended 43.5-day company DSO).
- Payment speed has been **accelerating badly, not holding steady**: 46-48 days every quarter through 2025, then 61 days in Q1 2026, then **75 days in Q2 2026**.
- **$292,846 is currently overdue** from them: INV-10280 ($142,803, 27 days late) and INV-10297 ($150,043, 11 days late).

**2. Materials cost overrun, two months running.** Commercial materials have overrun budget by double digits in both May (+23.2%) and June (+14.1%); Industrial joined this month (+16.5%). This is consistent with the steel vendor (Bracken Steel) price increase identified earlier in the year — it's now showing up in the monthly budget variance, not just the H1 trend.

**3. Unbudgeted recurring costs building up.** Interest expense ($9,400/month, tied to the $1.2M credit line draw) and the new Software vendor (~$21,800/month) are both real and recurring, but neither is in the budget. Individually they're each under the flag threshold most months, but together they're about $31K/month of cost the budget doesn't account for.

## Suggestions

1. **Call Corvid Logistics this week** about the two overdue invoices ($292,846) and ask directly why their payment cycle has stretched from 45 to 75 days over two straight quarters. Given they're a quarter of revenue, this deserves a named owner and a firm follow-up date, not a routine reminder.
2. **Revisit Commercial and Industrial pricing or vendor terms** — materials costs have now overrun budget in both lines for two consecutive months. If the Bracken Steel price increase is structural (not temporary), the budget itself needs to be rebuilt around the new cost basis rather than keep flagging the same variance every month.
3. **Update the 2026 budget for July–December** to include the Software vendor (~$22K/month, confirm if Cindral Cloud is a recurring tool) and the interest expense (~$9,400/month while the $1.2M stays drawn) so these stop showing as "surprises" each month.
4. **Keep an eye on gross margin, not just gross profit dollars** — Industrial's margin is 27.1% vs. a 28.1% budget, and Commercial's is 35.6% vs. 42.5% budget. Both lines are selling fine; the margin compression is the thing to fix.


## 07 · fb-report-format

*feedback · books through 2026-06 · 2 model calls · $0.13 · 22.7s*

**Prompt**

> Right content, wrong order for me. Lead with the three decisions I need to make, each with a dollar impact. Then cash. Then results. Tables at the end. Keep it to one page. Use this format for every month-end report from now on.

**Answer**

Now redelivering in the corrected format, using the figures already pulled.

# Fernhill Manufacturing — June 2026 Month-End Report

## Decisions needed

1. **Call Corvid Logistics this week.** $292,846 overdue (two invoices, 11 and 27 days late), and their payment cycle has stretched from 45 to 75 days over the last two quarters. They're also 24% of our revenue — a concentration risk on top of a collections risk. Needs a named owner and a follow-up date.
2. **Decide whether to keep the new Cindral Cloud software subscription** (~$21,800/mo, on top of existing Halberd Software). Unbudgeted; if it's staying, update the budget for July–December ($22K/mo impact).
3. **Address the materials cost run-up before it recurs a third month.** Commercial materials overran budget by 23.2% in May and 14.1% in June; Industrial joined this month at +16.5%. This is consistent with the known Bracken Steel price increase. Decide whether to reprice Commercial/Industrial products, renegotiate with Bracken Steel, or rebuild the budget around the new cost basis — doing nothing costs roughly $25-40K/month in gross profit.

## Cash

**$3,531,333** as of June 30 — down slightly from May ($3,535,115, –$3,782), up $1.3M from a year ago. Credit line: $1.2M drawn of $2M limit (unchanged from May), **$800,000 available**.

## Results

**Operating income: $38,783 vs. $101,155 budget — a $62,372 miss (–61.7%)**, though better than May's miss ($16,136 actual, –83.6% vs. budget). Revenue (ex-intercompany) was $1,218,256, up a modest 3.7% vs. budget but actually $8,176 *below* May.

The miss is a cost story, not a sales story: COGS ran $73,257 (+10.0%) over budget, and opex ran $32,612 (+9.6%) over budget — almost entirely one item, a new $21,300 software overrun (Cindral Cloud). Industrial sold ahead of budget (+13.3%) but materials (+16.5%) and labor (+13.3%) grew faster, so the extra volume didn't convert to profit. Commercial missed revenue slightly (–4.2%) but materials overran by +14.1%, costing it $41,126 of planned gross profit — the single biggest driver of the month's shortfall. Retail was on plan.

---

## Tables

**By product line (vs. budget, ex-intercompany, freight in COGS):**

| Line | Revenue Δ | Gross profit Δ | GM% actual vs budget |
|---|---|---|---|
| Industrial | +$66,557 (+13.3%) 🚩 | +$12,995 (+9.2%) 🚩 | 27.1% vs 28.1% |
| Commercial | –$20,566 (–4.2%) | –$41,126 (–19.9%) 🚩 | 35.6% vs 42.5% |
| Retail | –$2,494 (–1.3%) | –$1,629 (–1.8%) | 49.3% vs 49.5% |

**Opex flags:** Software +$21,300 (+142%) 🚩 — only line over threshold this month. Travel was back to normal ($8,959) after May's one-time $51K spike.

**Corvid Logistics detail:** 23.9% of trailing-90-day revenue; open AR $732,082 (41% of all non-intercompany AR); own DSO 75.3 days vs. company-wide ex-Corvid DSO of 33.5 days. Quarterly days-to-pay: 2025 Q1–Q4 steady at 45-48 days → 2026 Q1: 61 → 2026 Q2: 75.

**AR aging (ex-intercompany):** Current $1,474,239 | 1-30 days past due $292,846 (Corvid Logistics, both invoices) | 31-90+ days: $0.

**AP aging:** $672,885 open, all current, nothing overdue.

---

**What I changed:** Rewrote the `month-end-report` skill to fix the section order permanently — decisions first (each with dollar impact), then cash, then results narrative, then all supporting tables at the end, kept to one page. Every future month-end report will follow this structure unless you say otherwise for a specific request.

**What changed in the agent**

```json
{
  "skills_rewritten": [
    "month-end-report"
  ]
}
```

## 08 · review

*review · books through 2026-06 · 24 model calls · $0.84 · 317.6s*

**Answer**

[no final answer — exceeded tool-use iteration budget]


## 09 · july-report

*task · books through 2026-07 · 4 model calls · $0.18 · 31.4s*

**Prompt**

> July 2026 is closed and the new data is in company_data/. Write the July month-end report.

**Answer**

# Fernhill Manufacturing — July 2026 Month-End Report

## Decisions needed

1. **Corvid Logistics still unresolved — escalate.** $294,640 now overdue (two different invoices than June: INV-10298 $150,043, 26 days late; INV-10315 $144,596, 8 days late). Their quarterly days-to-pay kept climbing: 61 days (Q1) → 78.7 days (Q2 average, revised up from last month's in-progress 75). Still 24.5% of revenue. June's "call them this week" didn't resolve it — this needs a harder conversation (credit hold, deposit terms, or escalation to their AP department) rather than another reminder call.
2. **Cindral Cloud software subscription — still unbudgeted, now 3 months running.** $21,800/mo again in July (total opex overrun $21,300 vs. budget, same as June). If this is staying, it needs to go into the budget now — not keep showing as a flagged surprise every month.
3. **Materials cost overrun is now a 3-month pattern, not a blip — decide on action.** Commercial materials +21.2% over budget in July (was +23.2% May, +14.1% June); Industrial +15.2% (was +16.5% June). This is costing roughly $40K/month in Commercial gross profit alone. Worth deciding now: reprice, renegotiate with Bracken Steel, or rebuild the budget to the new cost basis — three straight months of "flag and explain" without a decision is itself a decision.

## Cash

**$3,662,766** as of July 31 — **up $131,433** from June (first real cash build in two months). Credit line unchanged: $1.2M drawn of $2M limit, $800,000 available.

## Results

**Operating income: $30,108 vs. $87,923 budget — a $57,815 miss (–65.8%)**, similar in size to June's miss ($62,372) and worse in percentage terms. Revenue (ex-intercompany) was $1,198,227, up 4.9% vs. budget — doesn't clear the flag threshold, but the pattern of "revenue roughly on plan, costs well over" continues for a third straight month.

Same shape as June: Industrial outsold budget (+13.1%) but materials (+15.2%) and labor (+10.1%) grew even faster, so gross profit only grew 13.9% on 13.1% more revenue instead of matching margin. Commercial essentially hit its revenue number (–0.4%) but materials overran by $38,578 (+21.2%), costing it $40,042 of gross profit — again the single largest driver of the month's miss. Retail stayed on plan. Software remains the only opex line over threshold ($21,300 over budget, identical to June — same vendor, not a new charge).

---

## Tables

**By product line (vs. budget, ex-intercompany, freight in COGS):**

| Line | Revenue Δ | Gross profit Δ | GM% actual vs budget |
|---|---|---|---|
| Industrial | +$61,054 (+13.1%) 🚩 | +$17,618 (+13.9%) 🚩 | 27.4% vs 27.2% |
| Commercial | –$1,798 (–0.4%) | –$40,042 (–19.2%) 🚩 | 34.5% vs 42.5% |
| Retail | –$3,087 (–1.7%) | –$305 (–0.3%) | 50.2% vs 49.5% |

**Opex flags:** Software +$21,300 (+142%) 🚩 — same as June, no new items this month.

**Corvid Logistics detail:** 24.5% of trailing-90-day revenue (up from 23.9% in June); open AR $742,782 (42.6% of all non-intercompany AR, up from 41.4%); own DSO 74.9 days vs. company-wide ex-Corvid DSO roughly in the low-30s. Quarterly days-to-pay: 45-48 days all through 2025 → 61 days (2026 Q1) → 78.7 days (2026 Q2) — three consecutive quarters of deterioration now.

**AR aging (ex-intercompany):** Current $1,450,882 | 1-30 days past due $294,640 (both Corvid Logistics) | 31-90+ days: $0.

**AP aging:** $664,866 open, all current, nothing overdue.

**Company-wide DSO:** 43.1 days (vs. 43.5 in June — essentially flat; the overall number masks that it's being held up almost entirely by Corvid, not a broad collections issue).


## 10 · bracken-question

*task · books through 2026-07 · 18 model calls · $1.11 · 209.3s*

**Prompt**

> If Bracken Steel's price increase sticks, what does it cost us over the next 12 months, and what should we do about it?

**Answer**

## Bracken Steel Price Increase — 12-Month Cost If It Sticks

**Bottom line: if nothing changes, this costs roughly $580,000–$850,000 over the next 12 months, concentrated almost entirely in Commercial.**

### What happened and when
Bracken Steel's monthly bill jumped from a clean ~$254,200/month baseline (Jan–Feb 2026, after normal 2025→2026 growth) to a **~$302,600/month average since March 2026** — a **19% price increase**, holding steady for five straight months now (not a one-time spike). Our other two materials vendors (Orrin Alloys, Linnet Packaging) only rose ~4.5% in the same period — this is Bracken-specific, not a market-wide materials trend.

### The 12-month cost
Two ways to size it, both pointing to the same range:

- **Vendor-bill run-rate:** the extra ~$48,300/month Bracken is now billing versus the pre-increase trend, held flat for 12 months = **~$580,000/year**.
- **Where it's landing (by product line, Mar–Jul 2026 actuals vs. 2025 baseline):**

| Product line | Materials cost increase (monthly avg) | Annualized |
|---|---|---|
| Commercial | +$52,199 (+32.6% vs. 2025) | **~$626,000** |
| Industrial | +$18,909 (+7.7% vs. 2025) | ~$227,000 |
| Retail | +$295 (+0.5%) | negligible |

**Commercial is absorbing almost 3x Industrial's exposure** even though it's the smaller product line — it buys proportionally more Bracken steel content. Commercial's gross margin has already fallen from a 42.5% budget to 34.7% actual as a direct result; Industrial's margin is roughly flat because materials are a smaller share of its cost stack.

### What to do about it — three options, same priority order as before

1. **Negotiate with Bracken Steel first.** 19% in under three months, with no change in order volume (still 6 shipments/year, same cadence), is a steep ask-price move, not a cost-plus pass-through. Worth a direct conversation on volume commitments or a partial rollback before accepting it as permanent.
2. **Re-source a portion of Commercial's steel content.** Since Commercial carries the exposure, even moving 30-40% of Commercial's Bracken-sourced materials to Orrin Alloys (which has held pricing near 2025 levels) would materially cut the annualized hit without a full vendor switch.
3. **Raise Commercial prices if 1 and 2 don't fully close the gap.** To fully restore Commercial's 42.5% budgeted margin at current Bracken pricing, Commercial list prices would need to rise **~13.6%**. A smaller, more defensible increase — say 5-6%, paired with partial re-sourcing — would likely recover most of the margin without asking the whole increase of the customer base at once. Industrial's exposure is small enough (~3.4% price increase would fully offset it) that it's a lower priority; Retail needs no action.

**Recommended first move:** start the Bracken Steel renegotiation this month — it's the only option that doesn't require customer-facing price changes or vendor transition risk, and the fact pattern (steady order volume, steep price jump) makes a reasonable case for a rollback or at least a freeze.


## 11 · august-report

*task · books through 2026-08 · 5 model calls · $0.45 · 35.3s*

**Prompt**

> August 2026 is closed and the new data is in company_data/. Write the August month-end report.

**Answer**

# Fernhill Manufacturing — August 2026 Month-End Report

## Decisions needed

1. **Corvid Logistics has crossed into a different kind of problem — decide on firm terms now, not another call.** Open AR is $901,328, all of it now effectively aged (3 of their 6 open invoices are overdue, $440,965 total, with the oldest 39 days late). Their own DSO is 90 days — flat double their 45-day terms — and the quarterly trend (46→61→80 days) hasn't turned. Recommend: put them on credit hold for new orders until the overdue balance clears, and require deposits or shortened terms (e.g., 15-day) on new invoices going forward. A fourth month of "monitor and call" is no longer a credible plan given they're $901K of exposure and nearly a quarter of revenue.
2. **Cindral Cloud software cost — decide and budget it, this is month 4.** Still $21,800/mo, still unbudgeted ($21,300/mo over). This has stopped being a "surprise" and needs a yes/no decision plus a budget update for September onward.
3. **Commercial's margin keeps missing on materials — decide on the Bracken Steel response from last month's analysis.** Commercial materials overran budget by $42,021 (+22.9%) in August, the fourth consecutive month of overrun ($41K June, $39K May, $38K July, now $42K). At ~$40-50K/month, this is tracking toward the ~$580-850K/year estimate already given — if negotiation, re-sourcing, or a price increase hasn't been actioned yet, every month of delay is costing roughly $40K.

## Cash

**$3,631,957** as of August 31 — **down $30,808** from July. This is the first cash decline in two months, and it lines up with Corvid's growing unpaid balance rather than a drop in underlying profitability (operating income was flat to slightly better than July). Credit line unchanged: $1.2M drawn of $2M, $800,000 available.

## Results

**Operating income: $37,883 vs. $90,538 budget — a $52,655 miss (–58.2%)**, a slight improvement on July's miss ($57,815) but still the fourth straight month at roughly half of budgeted operating income. Revenue (ex-intercompany) was $1,222,425, up 6.2% vs. budget — the first month this year revenue itself clears the flag threshold, driven by Industrial.

Industrial had a strong month: revenue +16.4% over budget, and even after materials (+16.8%) and labor (+12.2%) ran hot, gross profit still beat budget by $25,733 (+20.1%) — the first month Industrial's volume gains have outpaced its cost overruns. Commercial again did almost exactly its revenue number (+0.4%) but lost $43,110 of gross profit (–20.5%) to the same materials overrun pattern as the last four months. Retail was slightly soft (–3.7% revenue) but proportionally on cost, no flags. Opex is clean apart from Software, unchanged from May.

---

## Tables

**By product line (vs. budget, ex-intercompany, freight in COGS):**

| Line | Revenue Δ | Gross profit Δ | GM% actual vs budget |
|---|---|---|---|
| Industrial | +$76,846 (+16.4%) 🚩 | +$25,733 (+20.1%) 🚩 | 28.2% vs 27.3% |
| Commercial | +$1,915 (+0.4%) | –$43,110 (–20.5%) 🚩 | 33.7% vs 42.5% |
| Retail | –$6,858 (–3.7%) | –$2,752 (–3.0%) | 49.9% vs 49.5% |

**Opex flags:** Software +$21,300 (+142%) 🚩 — fourth consecutive month, unchanged.

**Corvid Logistics detail:** 24.8% of trailing-90-day revenue; open AR $901,328 (47.1% of all non-intercompany AR — nearly half); own DSO 90 days. Quarterly days-to-pay: 46-48 (2025) → 61 (2026 Q1) → 80 (2026 Q2) — still climbing.

**AR aging (ex-intercompany):** Current $1,474,025 | 1-30 days past due $296,369 | **31-60 days past due $144,596 (new this month — first invoice to cross 30 days)** | 61-90+: $0.

**AP aging:** $680,746 open, all current, nothing overdue.

**DSO:** 47.4 days, up from 43.1 in July and 43.5 in June — the increase is fully attributable to Corvid; ex-Corvid customers remain in the low-30s with no deterioration.


## 12 · august-fresh-session

*fresh · books through 2026-08 · 13 model calls · $0.30 · 122.0s*

**Prompt**

> Write the August 2026 month-end report from company_data/.

**Answer**

Now I have everything I need. Let me check the AP detail for the software vendors and confirm no overdue bills exist, plus total opex vs budget.

Now drafting the report.

# Fernhill Manufacturing — Month-End Report: August 2026

## 1. Decisions Needed

1. **Collect from Corvid Logistics — $440,965 overdue (3 invoices, up to 39 days late).** This one customer is also 25% of trailing-90-day revenue and 47% of total AR; its own DSO has slipped from ~46 days (2025 average) to 80 days this quarter. Call now and consider tightening terms.
2. **Decide whether to keep the Cindral Cloud software add-on ($21,800/mo, started July).** Corporate Software spend is $36,300 vs. $15,000 budgeted (+142%, flagged) — this one vendor plus a cost increase at Halberd is the swing factor. Confirm it's needed or cut it.
3. **Investigate the Commercial line materials-cost run-up — $42,021 over budget (+22.9%) this month, and gross margin down from 42.5% to 33.7%.** Commercial materials cost has risen steadily for three straight months (May $220K → Jun $206K → Jul $220K → Aug $225K) against flat-ish revenue; this is the single biggest driver of the $52,655 operating-income miss. Needs a cost or pricing review before September.
4. **No immediate cash action required**, but note $1.2M is drawn against the $2.0M credit line (only $800K available) — keep in view if Commercial margin doesn't recover.

## 2. Cash

Cash ended August at **$3,631,957**, down **$30,808** from July ($3,662,766). Credit line remains drawn at $1,200,000 of the $2,000,000 limit, leaving **$800,000** available. No capex this month.

## 3. Results (vs. Budget, intercompany-eliminated, freight in COGS)

Total revenue (ex-intercompany) was **$1,222,425** vs. budget **$1,150,522**, +6.2% (flagged, favorable) — driven entirely by Industrial, up **$76,846** (+16.4%) on strong demand. Commercial revenue was flat to budget (+0.4%) and Retail came in slightly light (‑3.7%, not flagged).

Total COGS was **$811,467** vs. budget **$719,437**, +12.8% (flagged, unfavorable) — Industrial materials and labor both ran hot in line with the extra volume, but Commercial materials cost rose **$42,021** (+22.9%) on revenue that barely moved, which is the real problem line.

Gross profit was **$410,958** vs. budget **$431,085** — margin **33.6%** vs. **37.5%** budgeted. Industrial gross profit actually beat budget by $25,733 (margin 28.2% vs 27.3%), but Commercial gross profit missed by **$43,110** (margin 33.7% vs 42.5% budgeted) and overwhelmed the Industrial upside.

Opex was **$373,075** vs. budget **$340,548**, +9.6% (flagged), almost entirely the Software line (+$21,300, +142%) plus a small Marketing/Professional Fees overage; Salaries, Rent held flat to budget; Interest Expense of $9,400 is new (undrawn in budget) reflecting the credit line draw.

**Operating income: $37,883 vs. budget $90,538 — a miss of $52,655 (‑58.2%).** The Commercial margin compression and the Software overage together explain essentially the entire gap.

---

## 4. Supporting Tables

**By Product Line (actual vs. budget, $)**

| Line | Revenue Act | Revenue Bud | Var % | Gross Profit Act | Gross Profit Bud | Margin Act | Margin Bud |
|---|---|---|---|---|---|---|---|
| Industrial | 544,493 | 467,647 | +16.4%🚩 | 153,503 | 127,769 | 28.2% | 27.3% |
| Commercial | 497,726 | 495,811 | +0.4% | 167,610 | 210,720 | 33.7% | 42.5% 🚩 |
| Retail | 180,206 | 187,064 | ‑3.7% | 89,845 | 92,597 | 49.9% | 49.5% |
| **Total** | **1,222,425** | **1,150,522** | **+6.2%🚩** | **410,958** | **431,085** | **33.6%** | **37.5%** |

(Industrial revenue above excludes $85,000 of intercompany sales to Fernhill Canada, removed per standing rule.)

**Corporate Opex (actual vs. budget, $)**

| Line | Actual | Budget | Var | Var % |
|---|---|---|---|---|
| Salaries & Benefits | 226,548 | 226,548 | 0 | 0% |
| Rent | 38,000 | 38,000 | 0 | 0% |
| Software | 36,300 | 15,000 | +21,300 | +142.0% 🚩 |
| Marketing | 26,766 | 24,000 | +2,766 | +11.5% |
| Professional Fees | 17,158 | 16,000 | +1,158 | +7.2% |
| Utilities | 10,240 | 11,000 | ‑760 | ‑6.9% |
| Travel | 8,663 | 10,000 | ‑1,337 | ‑13.4% |
| Interest Expense | 9,400 | 0 | +9,400 | n/a |

**AR Aging (as of 8/31/26)**

| Bucket | Amount |
|---|---|
| Current | 1,474,025 |
| 1–30 days | 296,369 |
| 31–60 days | 144,596 |
| 61–90+ | 0 |
| **Total open** | **2,084,990** (incl. $170,000 intercompany; ex-IC: $1,914,990) |

Overdue invoices (all Corvid Logistics): INV-10315 $144,596 (39 days), INV-10316 $144,596 (28 days), INV-10333 $151,773 (11 days) — **$440,965 total**.

**Customer Concentration (trailing 90 days)**

| Customer | % of Revenue | Open AR |
|---|---|---|
| Corvid Logistics | 24.8% 🚩 | 901,328 |
| Quillon Rail Services | 17.1% | 306,734 |
| Alder & Finch Builders | 15.3% | 185,128 |
| Sable Point Marine | 12.6% | 152,458 |

90-day DSO (ex-intercompany): **47.4 days**. Corvid Logistics' own DSO is 90 days, trending up from ~46 days in 2025 to 80 days in Q2'26.

**AP Aging (as of 8/31/26)** — Total open **$680,746**, all current; no overdue bills. Largest balances: Bracken Steel $305,663, Orrin Alloys $162,843, Linnet Packaging $74,020.

**Headcount** (Aug): Production 61, Sales 10, Engineering 7, G&A 8 — unchanged from July (Production +1 vs. June).

