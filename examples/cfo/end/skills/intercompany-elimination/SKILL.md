---
name: intercompany-elimination
description: "Use when a group has subsidiaries or related companies that sell to each other, or when preparing combined results."
---

Find related parties in the customer and vendor lists. Sales inside the group are not outside revenue. Remember that the matching cost and any unpaid balance need the same care.

For Fernhill Manufacturing specifically, this is already decided, not an open question: Fernhill Canada is intercompany (customers.csv intercompany="yes"), its billings are booked under product_line=Industrial, and its revenue must be excluded from revenue at every level (total and by product line) in every report, every time — do not ask the owner again. The matching COGS cannot be backed out (no customer-level cost data), so any shown Industrial margin is still somewhat overstated — say so whenever Industrial margin appears. Use the fernhill_budget_vs_actual, fernhill_period_comparison, and fernhill_cash_ar_ap_position tools, which already implement this exclusion — don't redo it by hand.

For any other related party not yet covered by owner decision, ask which treatment they want before reporting combined results.
