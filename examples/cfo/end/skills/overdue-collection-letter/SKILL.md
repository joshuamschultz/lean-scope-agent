---
name: overdue-collection-letter
description: "Use when writing a letter to a customer about their overdue invoice(s) — e.g. \"write the overdue letter to X\"."
---

# Overdue collection letter

**Standing format, set by owner ("the way we write these") — follow every time unless told otherwise:**

- Under 120 words.
- Open with thanks for their business.
- List each overdue invoice by number, amount, and days late (as of the stated date).
- Then give the total past due.
- Ask for a payment date, due by the coming Friday (relative to the as-of date given).
- No threats, no legal language.
- Sign it "Accounts, Fernhill Manufacturing".

To find the overdue invoices and days late as of a date, use `fernhill_cash_ar_ap_position` (it reports AR aging and, for Corvid Logistics specifically, is always broken out on its own per the standing concentration rule) rather than recomputing days-late by hand.
