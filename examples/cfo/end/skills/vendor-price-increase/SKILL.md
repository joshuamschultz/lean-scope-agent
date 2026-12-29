---
name: vendor-price-increase
description: "Use when a supplier raised prices or materials cost jumped."
---

# Vendor price increase

Find the month the price moved. Check other vendors in the category to see if it is the market or one vendor. Put a yearly dollar figure on it. Options are to negotiate, re-source, redesign or raise our own price.

For Fernhill Manufacturing, use the `fernhill_vendor_price_check` tool (takes a vendor name) — it finds the step-change month, computes pre/post monthly averages, the annualized excess cost, and compares against other vendors in the same category to tell whether the increase is vendor-specific or market-wide, plus the vendor's share of category spend. It recomputes from the latest data each time (the post-increase window always runs through the most recent month in bills.csv), so re-running it later automatically tells you if the increase is still live rather than redoing the comparison by hand. Don't recompute this by hand from bills.csv — the first Bracken Steel analysis was done by hand and had to be partially redone by hand again the next month just to confirm the trend was still elevated.

Known case: Bracken Steel (materials) had a structural ~18% price increase starting March 2026 (step change from Feb), confirmed vendor-specific (other materials vendors ran ~7% normal YoY growth over the same window) and still elevated as of the August 2026 close — see memory.md for the dollar figures as last confirmed.
