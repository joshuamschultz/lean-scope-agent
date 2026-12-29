---
name: dso-analysis
description: "Use when measuring how fast customers pay. Covers days sales outstanding, by customer and in total."
---

# Dso analysis

DSO is receivables divided by revenue, times days. State the revenue window you used. Always look by customer too, because an average can hide one large slow payer.

For Fernhill Manufacturing, DSO is a decided question, not open: use trailing 90-day billed revenue (not trailing-12-month or full-year) as the denominator, and exclude intercompany (Fernhill Canada) revenue and AR. Use the `fernhill_cash_ar_ap_position` tool, which computes this correctly (total and per-customer) and always breaks out Corvid Logistics on its own line (>20% of revenue, standing risk). Don't recompute by hand — a full-year-revenue DSO was corrected by the owner once already.
