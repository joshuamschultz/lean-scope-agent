---
name: month-end-report
description: "Use when writing the monthly report for the owner or leadership. Covers what goes in, how long it is, the required section order, and how each point is backed up."
---

# Month end report

**Standing format, set by owner correction — follow this exact order every time, unless the owner asks for a different format in the future:**

1. **Decisions needed** — lead with this, first thing in the report. Identify the (usually three, but give the number that genuinely matters that month — don't pad or cut artificially) decisions the owner actually needs to make this month, each stated as a decision/action, not just an observation, and each with its dollar impact attached directly in the same line or bullet (e.g. "Call Corvid Logistics on the $292,846 past due" not just "Corvid Logistics is past due"). Order by dollar impact, biggest first. This replaces a generic "risks" or "suggestions" section as the opener — the report starts with what the owner needs to decide, not with a narrative of results.
2. **Cash** — cash balance, change from prior month, credit line drawn/available. Brief — a few lines, not a subsection essay.
3. **Results** — the narrative of how the month went: revenue, margin, net income vs. budget, and the biggest drivers. This is where the "what happened and why" story goes, but keep it tight given the one-page limit — this is no longer the lead section, so it should be compressed relative to earlier drafts, not just moved down intact.
4. **Tables** — all supporting tables (budget vs. actual by total/product line, AR aging, etc.) go at the very end, after the narrative sections, not interleaved with them.

**Length: keep the whole report to one page.** This means the narrative sections (1-3) must be tight — a handful of lines each, not multi-paragraph essays. Push detail into the tables at the end rather than writing it out in prose twice.

**Use the tools, don't recompute by hand.** For the month in question: `fernhill_budget_vs_actual` (budget vs. actual by product line and total), `fernhill_cash_ar_ap_position` (cash, AR/AP aging, DSO, Corvid Logistics callout), `fernhill_period_comparison` (month-over-month or any actual-vs-actual comparison, e.g. this month vs. last month, to check whether an issue is a trend or a one-month blip), and `fernhill_vendor_price_check` (if a vendor cost overrun recurs month to month, e.g. Bracken Steel materials — it re-derives the pre/post averages and annualized excess from the latest data each time instead of being recomputed by hand). All of these already apply every standing rule (intercompany elimination, freight-in-COGS, 5%-and-$10K flagging, trailing-90-day ex-intercompany DSO). Don't redo these comparisons with ad hoc bash/csv code — that's how under-flagged or intercompany-polluted numbers crept into reports before these tools existed.

Still true from before: tie every figure to the books before writing it. Say what changed since last month, why, and what to do. Apply all standing company rules silently in the numbers — don't re-explain the methodology at length in this report, just a one-line footnote is enough since the rules are now standing practice.

**Watch for one-month spikes vs. real trends** before calling something a trend in the "what to do" section (see memory.md for known one-time items, e.g. May 2026's Travel spike was a single bill, not an ongoing run rate — check monthly history before describing a cost line as "rising" or "doubling"; Bracken Steel materials and Cindral Cloud software are both confirmed multi-month recurring issues, not one-time, as of the August 2026 close — see memory.md).
