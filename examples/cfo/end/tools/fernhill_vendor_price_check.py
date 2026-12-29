"""Analyzes a vendor's billing history in bills.csv to detect a structural price increase, quantify pre/post averages and excess cost, and compare against category peers' YoY growth."""

def fernhill_vendor_price_check(self, vendor: str, company_data_dir: str = "company_data", verbose: bool = True) -> dict:
    import csv, os
    from collections import defaultdict

    path = os.path.join(company_data_dir, "bills.csv")
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
    except FileNotFoundError:
        return f"FAILED: bills.csv not found in {company_data_dir}"

    vendor_monthly = defaultdict(float)
    category = None
    all_vendor_monthly = defaultdict(lambda: defaultdict(float))
    vendor_category_map = {}

    for row in rows:
        v = (row.get("vendor") or "").strip()
        if not v:
            continue
        bill_date = row.get("bill_date") or ""
        month = bill_date[:7]
        if not month:
            continue
        try:
            amt = float(row.get("amount") or 0)
        except ValueError:
            amt = 0.0
        all_vendor_monthly[v][month] += amt
        cat = (row.get("category") or "").strip()
        if cat:
            vendor_category_map[v] = cat
        if v == vendor:
            vendor_monthly[month] += amt
            if category is None and cat:
                category = cat

    if not vendor_monthly:
        return f"FAILED: vendor '{vendor}' not found in bills.csv"

    months_sorted = sorted(vendor_monthly.keys())
    monthly_series = {m: vendor_monthly[m] for m in months_sorted}
    latest_month = months_sorted[-1]

    increase_month = None
    increase_pct = None
    if len(months_sorted) >= 2:
        best_jump = None
        for i in range(1, len(months_sorted)):
            prev_m = months_sorted[i - 1]
            cur_m = months_sorted[i]
            prev_amt = vendor_monthly[prev_m]
            cur_amt = vendor_monthly[cur_m]
            if prev_amt == 0:
                continue
            pct = (cur_amt - prev_amt) / prev_amt * 100
            if pct > 0 and (best_jump is None or pct > best_jump[0]):
                best_jump = (pct, cur_m)
        if best_jump:
            increase_pct, increase_month = best_jump

    pre_months_used = []
    pre_avg = 0.0
    post_months_used = []
    post_avg = 0.0
    monthly_excess = 0.0
    pct_increase = 0.0
    annualized_excess = 0.0
    baseline_note = ""

    if increase_month:
        idx = months_sorted.index(increase_month)
        pre_candidates = months_sorted[max(0, idx - 3):idx]
        pre_months_used = pre_candidates
        if pre_candidates:
            pre_avg = sum(vendor_monthly[m] for m in pre_candidates) / len(pre_candidates)
            if len(pre_candidates) < 3:
                baseline_note = f"Only {len(pre_candidates)} pre-increase month(s) available (fewer than the ideal 3)."
        else:
            pre_avg = 0.0
            baseline_note = "No pre-increase months available; baseline is 0."
        post_candidates = months_sorted[idx:]
        post_months_used = post_candidates
        post_avg = sum(vendor_monthly[m] for m in post_candidates) / len(post_candidates)
        monthly_excess = post_avg - pre_avg
        pct_increase = (monthly_excess / pre_avg * 100) if pre_avg else 0.0
        annualized_excess = monthly_excess * 12

    other_vendors = sorted([v for v, c in vendor_category_map.items() if c == category and v != vendor])

    other_yoy_values = []
    yoy_note = ""
    if increase_month:
        post_2026_months = [m for m in post_months_used if m.startswith("2026-")]
        if not other_vendors:
            yoy_note = f"No other vendors found in category '{category}' for comparison."
        elif not post_2026_months:
            yoy_note = "No post-increase months fall in 2026, so no YoY comparison could be computed."
        else:
            for v in other_vendors:
                vdata = all_vendor_monthly[v]
                for m in post_2026_months:
                    prior_month = "2025-" + m[5:7]
                    if m in vdata and prior_month in vdata and vdata[prior_month] != 0:
                        pct = (vdata[m] - vdata[prior_month]) / vdata[prior_month] * 100
                        other_yoy_values.append(pct)
            if not other_yoy_values:
                yoy_note = "Other vendors found but no comparable 2025/2026 month pairs available."
            else:
                yoy_note = (f"Averaged YoY % change over {len(post_2026_months)} post-increase month(s) in 2026 "
                            f"vs matching 2025 months, across {len(other_vendors)} other vendor(s) in category '{category}'.")
    else:
        yoy_note = "No increase month detected (insufficient history), so no YoY comparison performed."

    other_avg_yoy = (sum(other_yoy_values) / len(other_yoy_values)) if other_yoy_values else None

    vendor_share = 0.0
    if increase_month and post_months_used:
        vendor_total = sum(vendor_monthly[m] for m in post_months_used)
        category_total = vendor_total
        for v in other_vendors:
            vdata = all_vendor_monthly[v]
            for m in post_months_used:
                category_total += vdata.get(m, 0.0)
        vendor_share = (vendor_total / category_total * 100) if category_total else 0.0

    if other_avg_yoy is None:
        is_vendor_specific = True
    else:
        is_vendor_specific = pct_increase >= 2 * other_avg_yoy

    result = {
        "vendor": vendor,
        "category": category,
        "monthly_series": monthly_series,
        "increase_month": increase_month,
        "increase_month_mom_pct": increase_pct,
        "pre_increase_avg_monthly": pre_avg,
        "pre_increase_months_used": pre_months_used,
        "post_increase_avg_monthly": post_avg,
        "post_increase_months_used": post_months_used,
        "monthly_excess": monthly_excess,
        "pct_increase": pct_increase,
        "annualized_excess": annualized_excess,
        "other_vendors_in_category": other_vendors,
        "other_vendors_avg_yoy_pct": other_avg_yoy,
        "other_vendors_yoy_note": yoy_note,
        "is_vendor_specific": is_vendor_specific,
        "vendor_share_of_category_pct": vendor_share,
        "latest_month_in_data": latest_month,
        "pre_increase_baseline_note": baseline_note,
    }

    if verbose:
        print(f"Vendor Price Check: {vendor}")
        print(f"Category: {category}")
        print("Monthly billing series:")
        for m in months_sorted:
            print(f"  {m}: {round(vendor_monthly[m], 2)}")
        if increase_month:
            print(f"Increase month detected: {increase_month} (MoM jump {round(increase_pct, 1)}%)")
            print(f"Pre-increase avg monthly (months {pre_months_used}): {round(pre_avg, 2)}")
            if baseline_note:
                print(f"  Note: {baseline_note}")
            print(f"Post-increase avg monthly (months {post_months_used}): {round(post_avg, 2)}")
            print(f"Monthly excess: {round(monthly_excess, 2)}  |  Pct increase: {round(pct_increase, 1)}%  |  Annualized excess: {round(annualized_excess, 2)}")
        else:
            print("Increase month: None (insufficient history to detect a jump)")
        print(f"Other vendors in category '{category}': {other_vendors}")
        if other_avg_yoy is not None:
            print(f"Other vendors avg YoY growth: {round(other_avg_yoy, 1)}%")
        else:
            print("Other vendors avg YoY growth: N/A")
        print(f"  Note: {yoy_note}")
        print(f"Vendor share of category spend (post-increase window): {round(vendor_share, 1)}%")
        if is_vendor_specific:
            print("Conclusion: This price increase looks VENDOR-SPECIFIC -- worth negotiating or re-sourcing.")
        else:
            print("Conclusion: This price increase looks MARKET-WIDE -- may be largely unavoidable.")

    return result
