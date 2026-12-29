# Fernhill Manufacturing — Finance Assistant Memory

## Company data layout (company_data/)
- income_statement_monthly.csv: month, account, product_line, amount. Accounts: Revenue, COGS - Materials, COGS - Labor, Freight-In (all by product line Commercial/Industrial/Retail), plus Corporate overhead accounts (Salaries & Benefits, Rent, Software, Marketing, Travel, Professional Fees, Utilities, Interest Expense) tagged product_line=Corporate.
- budget_2026.csv: same shape as income statement, budget only for 2026.
- cash_and_debt.csv: month, cash_balance, capex, credit_line_drawn, credit_line_limit.
- invoices.csv: AR detail - invoice_id, customer, issue_date, due_date, amount, paid_date (blank = unpaid).
- bills.csv: AP detail - bill_id, vendor, category, bill_date, due_date, amount, paid_date.
- customers.csv: customer, segment, payment_terms_days, intercompany (Fernhill Canada is the only intercompany/related-party customer).
- headcount.csv: month, department, fte.
- Data closed through June 2026 as of this writing.

## Key findings as of H1 2026 review — CORRECTED 2026-06 (ex-intercompany, per rules 1-3 below; original first-session numbers were overstated and are superseded by this section)
- Revenue (ex-Fernhill Canada intercompany) H1'26 $7.23M vs H1'25 $6.74M, +7.3%. Growth driven by price increases (~5-10% per customer), unit volumes flat (same invoice counts per customer both years). Fernhill Canada flat at $510K/half both years, excluded from these figures.
- Gross margin (ex-intercompany revenue, COGS not separable by customer so not adjusted — true margin is somewhat worse than shown): 37.1% (H1'25) -> 34.5% (H1'26), driven by COGS-Materials rising faster than revenue. By line: Commercial 42.3%->37.2%, Industrial 28.8%->27.4% (Industrial revenue growth ex-intercompany +5.3%, not the +4.6% first reported, which had included flat intercompany revenue), Retail 50.1%->49.3%.
- Operating income (ex-intercompany revenue) down 27.6% ($557K -> $404K); net income down 32.6% ($557K -> $375K) — both materially worse than the first (uncorrected) session's reported -14.4%/-17.0%, due to intercompany revenue exclusion. Drivers: margin compression, new Interest Expense ($28.2K, first appeared 2026, tied to $1.2M credit line draw from April 2026 for a $1.65M capex purchase), Travel nearly doubling (+98.7%, ~$52K), Software +25%.
- Cash grew in H1'26 (+$276K) but far less than H1'25 (+$879K), because of the April 2026 capex purchase ($1.65M) funded partly by drawing the credit line ($1.2M, still outstanding at 6/30/26, limit $2M).
- AR: $1.94M open as of 6/30/26; only 2 invoices actually overdue, both Corvid Logistics, totaling ~$292.8K (invoices INV-10280, INV-10297).
- Headcount grew only slightly (82 -> 85 FTE), so labor cost growth was mostly wage related, not headcount-driven.

## CORRECTED COMPANY RULES (owner correction, overrides anything above that conflicts)
1. **Fernhill Canada is our own subsidiary (intercompany).** Its sales must be EXCLUDED from revenue in every report, at every level (total company AND product line). Fernhill Canada is coded segment=Industrial in customers.csv, so its $85,000/month (two $42,500 invoices) is embedded in the Industrial product_line revenue in income_statement_monthly.csv and must be backed out before using Industrial revenue anywhere. This has been true in every month of 2025 and 2026 (verified by reconciling invoices.csv to income_statement_monthly.csv — exact match every month). NOTE: COGS/materials/labor/freight in income_statement_monthly.csv cannot be split by customer (no customer-level cost data exists), so the matching intercompany COGS cannot be backed out with current data — flag this limitation whenever reporting Industrial margins.
2. **Gross margin = Revenue - COGS, and COGS includes Freight-In.** Do NOT treat freight as a separate opex-like bucket outside COGS. cogs_accts for margin purposes = ['COGS - Materials','COGS - Labor','Freight-In'].
3. **Flag a variance only if BOTH |variance %| > 5% AND |variance $| > $10,000.** Do not flag on dollars alone or percent alone. State this threshold explicitly in reports.

The first conversation's H1 2026 summary and the first June 2026 budget-vs-actual were both overstated (did not exclude Fernhill Canada intercompany revenue, and June one also under-flagged thresholds) — the H1 2026 section above has been corrected and replaces the original. For June 2026 budget-vs-actual, use the fernhill_budget_vs_actual tool (handles intercompany exclusion and 5%-and-$10K flagging automatically) rather than the uncorrected numbers from the second conversation.

## Cash/AR/AP position as of June 30, 2026 (reviewed this session)
- Cash balance: $3,531,333 (down slightly, -$3,782, from May). Credit line: $1.2M drawn of $2M limit ($800K available). No change in draw since April.
- Open AR: $1,937,086 (24 invoices) vs $1,789,589 in May -- up $147K.
- AR aging as of 6/30/26: Current $1,644,239; 1-30 days past due $292,846; nothing in 31-60/61-90/90+ buckets.
- ALL past-due AR is Corvid Logistics (our largest customer, 22.3% of H1 2026 billings, real external/non-intercompany revenue). Two unpaid overdue invoices: INV-10280 ($142,803, due 6/3/26) and INV-10297 ($150,043, due 6/19/26) = $292,846 total past due.
- Corvid Logistics payment behavior has been STEADILY WORSENING through 2026: paid within ~0-8 days late through Jan 2026, then 16-17 days late (Feb invoices), 23-25 days late (Mar invoices), 30 days late (Apr 8 invoice, paid 6/22/26), and now 2 invoices unpaid entirely past due as of period close. This is a clear deteriorating trend worth flagging/collecting on, not a one-off.
- Open AP: $672,885 (8 bills), all in the Current bucket -- nothing overdue to any vendor. No duplicate bills found.
- Fernhill Canada (intercompany) has $170,000 open/unpaid in AR as of 6/30/26 (2 invoices, both current, not past due) -- remember to flag as intercompany when discussing AR totals, per the owner's standing rule.

## CORRECTED RULES — DSO and customer reporting (owner correction)
4. **DSO calculation: use trailing 90-day revenue as the denominator, not trailing-12-month/full-year revenue, and EXCLUDE intercompany revenue (Fernhill Canada).** Formula: DSO = (open AR, ex-intercompany) / (revenue billed in the trailing 90 days, ex-intercompany) * 90. Compute both in total and per customer (an average can hide one large slow payer).
5. **Corvid Logistics must always be shown on its own line in any AR/cash/receivables report**, not folded into a customer list or a total. They are >20% of revenue (our largest customer, ~22.3% of H1 2026 billings) and customer-concentration risk rules say any customer over 20% of revenue needs its own dedicated callout — so their DSO, aging, and payment trend get a standing dedicated section, every time, regardless of what else is reported.

As of 6/30/26 under the corrected DSO formula: trailing-90-day revenue ex-intercompany = $3,653,753 (Apr 1 - Jun 30 2026), open AR ex-intercompany = $1,767,086, total company DSO = 43.5 days. Corvid Logistics individually: trailing-90-day revenue $874,885, open AR $732,082, DSO = 75.3 days -- more than 30 days worse than the company average, and the worst of any customer. Compare this to standard terms: most customers run ~30 days DSO (matching 30-day terms), Corvid's contractual terms are 45 days (per customers.csv) but they're running at 75 days, i.e. 30 days beyond their own terms.

## Finding confirmed 2026-06 review: Travel expense is a one-time May 2026 spike, not a trend
Travel by month in 2026: Jan $7,969, Feb $9,285, Mar $8,086, Apr $8,850, May $61,000, Jun $8,959. The H1'26 "Travel nearly doubling" figure (+98.7% vs H1'25) is driven entirely by the single May bill — every other 2026 month is in the normal ~$8-9K range. Do not extrapolate May's spike as an ongoing run rate.

## Finding confirmed 2026-08 review: Bracken Steel materials price increase is structural, not transitory
Bracken Steel's monthly bill stepped up ~17% between Feb 2026 ($255,549) and Mar 2026 ($299,278) and has stayed elevated every month since (through Aug 2026, the latest close: $305,663). Pre-increase avg (Dec'25-Feb'26) $256,002/mo vs post-increase avg (Mar-Aug'26, 6 months) $303,084/mo = +$47,082/mo (+18.4%), annualized ~$565,000/yr excess vs pre-increase run rate. Other materials vendors (Orrin Alloys, Linnet Packaging) show normal ~7-8% YoY growth over the same window, so this is vendor-specific, not a market-wide trend. Bracken Steel is ~56% of total materials spend (Mar-Aug'26), so this one vendor is a material swing factor in company margin. As of 2026-07-31 this had been flagged as a pending decision in two straight month-end reports (July, Aug) without owner action yet.

## Finding confirmed 2026-08 review: Cindral Cloud software vendor is recurring, not one-time
Cindral Cloud billed $21,800 in Jun 2026 (BILL-50126), Jul 2026 (BILL-50134), and Aug 2026 (BILL-50142) — three consecutive months, confirming it is a recurring vendor charge, not the one-time new-vendor bill first assumed in the June report. The 2026 budget (budget_2026.csv) has not been updated to include it, so Software will keep flagging as a variance every month until the budget baseline is corrected.
