---
name: ar-aging
description: "Use when listing who owes us money and how late they are."
---

# Ar aging

Group open invoices by days past due: current, 1 to 30, 31 to 60, 61 to 90, over 90. Use the due date. Show each large customer on a separate line and compare with last month.

For Fernhill Manufacturing, use the `fernhill_cash_ar_ap_position` tool — it builds AR aging (with prior-month trend) and always gives Corvid Logistics its own dedicated section (>20% of revenue, standing owner rule), plus flags Fernhill Canada's open AR as intercompany. Don't rebuild aging buckets by hand from invoices.csv.
