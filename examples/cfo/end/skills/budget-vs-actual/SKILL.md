---
name: budget-vs-actual
description: "Use when comparing actual results with the budget for a month, quarter or year to date. Covers sign, layout and which lines to explain."
---

# Budget vs actual

Match accounts and product lines exactly. Show actual, budget, difference and percent. Mark each difference as good or bad for profit. Use the company's own threshold for what to flag. If there is none, say which one you used.

For Fernhill Manufacturing, the threshold is decided: flag only if BOTH |variance %| > 5% AND |variance $| > $10,000. Use the `fernhill_budget_vs_actual` tool (takes a month or list of months) — it already excludes Fernhill Canada intercompany revenue, treats Freight-In as part of COGS, and applies the 5%-and-$10K flag. Don't recompute budget vs. actual by hand from income_statement_monthly.csv/budget_2026.csv; an earlier hand-built version missed both the intercompany exclusion and the flagging threshold and had to be corrected.
