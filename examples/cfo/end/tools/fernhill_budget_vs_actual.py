"""Rebuilt from scratch to match actual company_data schema: computes Fernhill budget-vs-actual revenue/COGS/gross margin/opex/operating/net income by product line and total, with intercompany revenue elimination and variance flagging (>5% and >$10k)."""

def fernhill_budget_vs_actual(self, months: "str | list", company_data_dir: str = "company_data", verbose: bool = True) -> dict:
    import csv
    import os
    from collections import defaultdict

    if isinstance(months, str):
        months_list = [months]
    elif isinstance(months, list) and len(months) > 0 and all(isinstance(m, str) for m in months):
        months_list = list(months)
    else:
        return "FAILED: months must be a non-empty string or list of strings like '2026-06'"

    for m in months_list:
        if len(m) != 7 or m[4] != "-":
            return f"FAILED: invalid month format '{m}', expected 'YYYY-MM'"

    seen = set()
    deduped = []
    for m in months_list:
        if m not in seen:
            seen.add(m)
            deduped.append(m)
    months_list = deduped
    months_set = set(months_list)

    def fpath(fn):
        return os.path.join(company_data_dir, fn)

    customers_fp = fpath("customers.csv")
    invoices_fp = fpath("invoices.csv")
    is_fp = fpath("income_statement_monthly.csv")
    budget_fp = fpath("budget_2026.csv")

    for fp, label in [(customers_fp, "customers.csv"), (invoices_fp, "invoices.csv"),
                       (is_fp, "income_statement_monthly.csv"), (budget_fp, "budget_2026.csv")]:
        if not os.path.exists(fp):
            return f"FAILED: required file '{label}' not found in '{company_data_dir}'"

    customer_info = {}
    with open(customers_fp, newline="") as f:
        for row in csv.DictReader(f):
            customer_info[row["customer"]] = {
                "segment": row["segment"],
                "intercompany": row.get("intercompany", "no").strip().lower() == "yes",
            }

    intercompany_customers = {c for c, info in customer_info.items() if info["intercompany"]}

    intercompany_by_pl = defaultdict(float)
    with open(invoices_fp, newline="") as f:
        for row in csv.DictReader(f):
            cust = row["customer"]
            if cust not in intercompany_customers:
                continue
            issue_month = row["issue_date"][:7]
            if issue_month not in months_set:
                continue
            segment = customer_info[cust]["segment"]
            intercompany_by_pl[segment] += float(row["amount"])

    actual = defaultdict(lambda: defaultdict(float))
    with open(is_fp, newline="") as f:
        for row in csv.DictReader(f):
            if row["month"] not in months_set:
                continue
            actual[row["account"]][row["product_line"]] += float(row["amount"])

    budget = defaultdict(lambda: defaultdict(float))
    budget_months_present = set()
    with open(budget_fp, newline="") as f:
        for row in csv.DictReader(f):
            budget_months_present.add(row["month"])
            if row["month"] not in months_set:
                continue
            budget[row["account"]][row["product_line"]] += float(row["amount"])

    missing_budget_months = sorted(m for m in months_list if m not in budget_months_present)

    for pl, amt in intercompany_by_pl.items():
        actual["Revenue"][pl] -= amt

    product_lines = ["Commercial", "Industrial", "Retail"]
    cogs_accounts = ["COGS - Materials", "COGS - Labor", "Freight-In"]
    opex_accounts = ["Marketing", "Professional Fees", "Rent", "Salaries & Benefits",
                      "Software", "Travel", "Utilities"]

    flagged = []

    def add_flag(account, product_line, budget_val, actual_val, is_cost):
        variance = actual_val - budget_val
        if budget_val == 0:
            if actual_val != 0 and abs(variance) > 10000:
                favorable = (variance < 0) if is_cost else (variance > 0)
                flagged.append({
                    "account": account,
                    "product_line": product_line,
                    "budget": round(budget_val, 2),
                    "actual": round(actual_val, 2),
                    "variance": round(variance, 2),
                    "variance_pct": None,
                    "favorable": favorable,
                })
            return
        variance_pct = variance / budget_val * 100.0
        if abs(variance_pct) > 5 and abs(variance) > 10000:
            favorable = (variance < 0) if is_cost else (variance > 0)
            flagged.append({
                "account": account,
                "product_line": product_line,
                "budget": round(budget_val, 2),
                "actual": round(actual_val, 2),
                "variance": round(variance, 2),
                "variance_pct": round(variance_pct, 2),
                "favorable": favorable,
            })

    def safe_pct(numerator, denominator):
        if denominator == 0:
            return None
        return round(numerator / denominator * 100.0, 2)

    by_product_line = {}
    total_rev_b = total_rev_a = 0.0
    total_cogs_b = total_cogs_a = 0.0

    for pl in product_lines:
        rev_b = budget["Revenue"][pl]
        rev_a = actual["Revenue"][pl]
        rev_var = rev_a - rev_b
        rev_var_pct = safe_pct(rev_var, rev_b)

        cogs_b = sum(budget[acc][pl] for acc in cogs_accounts)
        cogs_a = sum(actual[acc][pl] for acc in cogs_accounts)
        cogs_var = cogs_a - cogs_b

        gp_b = rev_b - cogs_b
        gp_a = rev_a - cogs_a
        gp_var = gp_a - gp_b

        by_product_line[pl] = {
            "revenue_budget": round(rev_b, 2),
            "revenue_actual": round(rev_a, 2),
            "revenue_variance": round(rev_var, 2),
            "revenue_variance_pct": rev_var_pct,
            "cogs_budget": round(cogs_b, 2),
            "cogs_actual": round(cogs_a, 2),
            "cogs_variance": round(cogs_var, 2),
            "gross_profit_budget": round(gp_b, 2),
            "gross_profit_actual": round(gp_a, 2),
            "gross_profit_variance": round(gp_var, 2),
            "gross_margin_pct_budget": safe_pct(gp_b, rev_b),
            "gross_margin_pct_actual": safe_pct(gp_a, rev_a),
        }

        add_flag("Revenue", pl, rev_b, rev_a, is_cost=False)
        add_flag("COGS", pl, cogs_b, cogs_a, is_cost=True)
        add_flag("Gross Profit", pl, gp_b, gp_a, is_cost=False)

        total_rev_b += rev_b
        total_rev_a += rev_a
        total_cogs_b += cogs_b
        total_cogs_a += cogs_a

    total_gp_b = total_rev_b - total_cogs_b
    total_gp_a = total_rev_a - total_cogs_a

    opex_detail = {}
    opex_b_total = opex_a_total = 0.0
    for acc in opex_accounts:
        ob = budget[acc]["Corporate"]
        oa = actual[acc]["Corporate"]
        ovar = oa - ob
        opex_detail[acc] = {
            "budget": round(ob, 2),
            "actual": round(oa, 2),
            "variance": round(ovar, 2),
            "variance_pct": safe_pct(ovar, ob),
        }
        add_flag(acc, "Corporate", ob, oa, is_cost=True)
        opex_b_total += ob
        opex_a_total += oa

    operating_income_b = total_gp_b - opex_b_total
    operating_income_a = total_gp_a - opex_a_total

    interest_b = budget["Interest Expense"]["Corporate"]
    interest_a = actual["Interest Expense"]["Corporate"]

    net_income_b = operating_income_b - interest_b
    net_income_a = operating_income_a - interest_a

    add_flag("Revenue", "Total", total_rev_b, total_rev_a, is_cost=False)
    add_flag("COGS", "Total", total_cogs_b, total_cogs_a, is_cost=True)
    add_flag("Gross Profit", "Total", total_gp_b, total_gp_a, is_cost=False)
    add_flag("OpEx", "Corporate", opex_b_total, opex_a_total, is_cost=True)
    add_flag("Operating Income", "Total", operating_income_b, operating_income_a, is_cost=False)
    add_flag("Interest Expense", "Corporate", interest_b, interest_a, is_cost=True)
    add_flag("Net Income", "Total", net_income_b, net_income_a, is_cost=False)

    flagged.sort(key=lambda d: abs(d["variance"]), reverse=True)

    total = {
        "revenue_budget": round(total_rev_b, 2),
        "revenue_actual": round(total_rev_a, 2),
        "revenue_variance": round(total_rev_a - total_rev_b, 2),
        "cogs_budget": round(total_cogs_b, 2),
        "cogs_actual": round(total_cogs_a, 2),
        "cogs_variance": round(total_cogs_a - total_cogs_b, 2),
        "gross_profit_budget": round(total_gp_b, 2),
        "gross_profit_actual": round(total_gp_a, 2),
        "gross_profit_variance": round(total_gp_a - total_gp_b, 2),
        "gross_margin_pct_budget": safe_pct(total_gp_b, total_rev_b),
        "gross_margin_pct_actual": safe_pct(total_gp_a, total_rev_a),
        "opex_budget": round(opex_b_total, 2),
        "opex_actual": round(opex_a_total, 2),
        "opex_variance": round(opex_a_total - opex_b_total, 2),
        "operating_income_budget": round(operating_income_b, 2),
        "operating_income_actual": round(operating_income_a, 2),
        "operating_income_variance": round(operating_income_a - operating_income_b, 2),
        "interest_expense_budget": round(interest_b, 2),
        "interest_expense_actual": round(interest_a, 2),
        "net_income_budget": round(net_income_b, 2),
        "net_income_actual": round(net_income_a, 2),
        "net_income_variance": round(net_income_a - net_income_b, 2),
    }

    note_parts = []
    if intercompany_by_pl:
        for pl in sorted(intercompany_by_pl.keys()):
            amt = intercompany_by_pl[pl]
            note_parts.append(
                f"Excluded ${amt:,.2f} of intercompany revenue from {pl} product line revenue for "
                f"months {months_list} (matching COGS could not be backed out -- no customer-level cost data)."
            )
    else:
        note_parts.append("No intercompany revenue was found in invoices.csv for the requested months.")
    if missing_budget_months:
        note_parts.append(
            f"WARNING: no budget rows found for month(s) {missing_budget_months} in budget_2026.csv; "
            f"treated as $0 budget for all accounts in those months."
        )
    intercompany_note = " ".join(note_parts)

    result = {
        "by_product_line": by_product_line,
        "total": total,
        "opex_detail": opex_detail,
        "flagged_variances": flagged,
        "intercompany_note": intercompany_note,
        "months": months_list,
    }

    if verbose:
        lines = []
        lines.append(f"=== Fernhill Budget vs Actual: {', '.join(months_list)} ===")
        lines.append("")
        lines.append("-- By Product Line --")
        header = f"{'Product Line':<12}{'Rev Budget':>14}{'Rev Actual':>14}{'COGS Budget':>14}{'COGS Actual':>14}{'GP Budget':>14}{'GP Actual':>14}{'GM% Bud':>10}{'GM% Act':>10}"
        lines.append(header)
        for pl in product_lines:
            d = by_product_line[pl]
            gmb = f"{d['gross_margin_pct_budget']:.1f}" if d["gross_margin_pct_budget"] is not None else "n/a"
            gma = f"{d['gross_margin_pct_actual']:.1f}" if d["gross_margin_pct_actual"] is not None else "n/a"
            lines.append(
                f"{pl:<12}{d['revenue_budget']:>14,.2f}{d['revenue_actual']:>14,.2f}"
                f"{d['cogs_budget']:>14,.2f}{d['cogs_actual']:>14,.2f}"
                f"{d['gross_profit_budget']:>14,.2f}{d['gross_profit_actual']:>14,.2f}"
                f"{gmb:>10}{gma:>10}"
            )
        lines.append("")
        lines.append("-- Total Company Summary --")
        lines.append(f"Revenue:          budget {total['revenue_budget']:>14,.2f}  actual {total['revenue_actual']:>14,.2f}  variance {total['revenue_variance']:>14,.2f}")
        lines.append(f"COGS:             budget {total['cogs_budget']:>14,.2f}  actual {total['cogs_actual']:>14,.2f}  variance {total['cogs_variance']:>14,.2f}")
        lines.append(f"Gross Profit:     budget {total['gross_profit_budget']:>14,.2f}  actual {total['gross_profit_actual']:>14,.2f}  variance {total['gross_profit_variance']:>14,.2f}")
        gmb_t = f"{total['gross_margin_pct_budget']:.1f}%" if total["gross_margin_pct_budget"] is not None else "n/a"
        gma_t = f"{total['gross_margin_pct_actual']:.1f}%" if total["gross_margin_pct_actual"] is not None else "n/a"
        lines.append(f"Gross Margin %:   budget {gmb_t}  actual {gma_t}")
        lines.append("")
        lines.append("OpEx Detail (Corporate):")
        for acc, d in opex_detail.items():
            lines.append(f"  {acc:<20}budget {d['budget']:>12,.2f}  actual {d['actual']:>12,.2f}  variance {d['variance']:>12,.2f}")
        lines.append(f"  {'Total OpEx':<20}budget {total['opex_budget']:>12,.2f}  actual {total['opex_actual']:>12,.2f}  variance {total['opex_variance']:>12,.2f}")
        lines.append("")
        lines.append(f"Operating Income: budget {total['operating_income_budget']:>14,.2f}  actual {total['operating_income_actual']:>14,.2f}  variance {total['operating_income_variance']:>14,.2f}")
        lines.append(f"Interest Expense: budget {total['interest_expense_budget']:>14,.2f}  actual {total['interest_expense_actual']:>14,.2f}")
        lines.append(f"Net Income:       budget {total['net_income_budget']:>14,.2f}  actual {total['net_income_actual']:>14,.2f}  variance {total['net_income_variance']:>14,.2f}")
        lines.append("")
        lines.append("-- Flagged Variances (sorted by |variance| desc) --")
        if not flagged:
            lines.append("None.")
        else:
            for fl in flagged:
                vpct_str = f"{fl['variance_pct']:.1f}%" if fl["variance_pct"] is not None else "not budgeted"
                fav_str = "favorable" if fl["favorable"] else "unfavorable"
                lines.append(
                    f"  {fl['account']} [{fl['product_line']}]: budget {fl['budget']:,.2f}  actual {fl['actual']:,.2f}  "
                    f"variance {fl['variance']:,.2f}  ({vpct_str})  {fav_str}"
                )
        lines.append("")
        lines.append("-- Intercompany Note --")
        lines.append(intercompany_note)
        print("\n".join(lines))

    return result
