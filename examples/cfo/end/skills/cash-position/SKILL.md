---
name: cash-position
description: "Use when reporting how much cash there is and how it moved in a month or quarter."
---

# Cash position

Start with opening cash and end with closing cash. Show operations, capital spending and debt apart. Leave undrawn credit out of cash and list it separately.

For Fernhill Manufacturing, use the `fernhill_cash_ar_ap_position` tool for cash balance, credit line drawn/available, and AR/AP aging as of a date — it already applies the trailing-90-day ex-intercompany DSO rule and the mandatory Corvid Logistics concentration callout. Don't recompute these by hand from cash_and_debt.csv/invoices.csv/bills.csv.
