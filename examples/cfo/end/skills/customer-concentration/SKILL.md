---
name: customer-concentration
description: "Use when a few customers make up a large share of revenue or receivables."
---

# Customer concentration

List the top five with their share of revenue and of open invoices. Above 20% is a risk that needs its own plan. Track how each of them pays.

For Fernhill Manufacturing, Corvid Logistics is the standing >20%-of-revenue customer (currently ~22-24% depending on window) and must always get its own dedicated line/section in any AR or revenue report, per owner correction — never folded into a general list or average. The `fernhill_cash_ar_ap_position` tool already does this automatically (and will also flag any other customer that crosses 20% of trailing-90-day revenue). Don't compute concentration by hand.
