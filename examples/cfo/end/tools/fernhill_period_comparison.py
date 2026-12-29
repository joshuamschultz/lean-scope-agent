"""Compares two actual Fernhill periods (each a month or list of months) by product line and total: revenue, COGS, gross margin, opex, net income, with intercompany elimination and 5%/$10k variance flagging."""

def fernhill_period_comparison(self, period_a_months, period_b_months, company_data_dir: str = "company_data", verbose: bool = True) -> dict:
    import csv, os, re
    from collections import defaultdict

    def normalize_months(x):
        if isinstance(x, str):
            return [x]
        if isinstance(x, (list, tuple)):
            return list(x)
        return None

    months_a = normalize_months(period_a_months)
    months_b = normalize_months(period_b_months)

    if months_a is None:
        return {"FAILED": "period_a_months must be a 'YYYY-MM' string or a list of such strings"}
    if months_b is None:
        return {"FAILED": "period_b_months must be a 'YYYY-MM' string or a list of such strings"}
    if len(months_a) == 0:
        return {"FAILED": "period_a_months must not be empty"}
    if len(months_b) == 0:
        return {"FAILED": "period_b_months must not be empty"}

    month_re = re.compile(r'^\d{4}-\d{2}$')
    for lbl, lst in (("period_a_months", months_a), ("period_b_months", months_b)):
        for m in lst:
            if not isinstance(m, str) or not month_re.match(m):
                return {"FAILED": f"{lbl} contains invalid month string: {m!r}, expected 'YYYY-MM'"}

    months_a_set = set(months_a)
    months_b_set = set(months_b)

    income_path = os.path.join(company_data_dir, "income_statement_monthly.csv")
    invoices_path = os.path.join(company_data_dir, "invoices.csv")
    customers_path = os.path.join(company_data_dir, "customers.csv")
    headcount_path = os.path.join(company_data_dir, "headcount.csv")

    for p in (income_path, invoices_path, customers_path):
        if not os.path.exists(p):
            return {"FAILED": f"required data file not found: {p}"}

    intercompany_customers = {}
    try:
        with open(customers_path, newline="") as f:
            for row in csv.DictReader(f):
                if row.get("intercompany", "").strip().lower() == "yes":
                    intercompany_customers[row["customer"]] = row.get("segment", "").strip()
    except Exception as e:
        return {"FAILED": f"error reading customers.csv: {e}"}

    intercompany_rev_a = defaultdict(float)
    intercompany_rev_b = defaultdict(float)
    try:
        with open(invoices_path, newline="") as f:
            for row in csv.DictReader(f):
                cust = row.get("customer")
                if cust not in intercompany_customers:
                    continue
                issue_date = row.get("issue_date", "") or ""
                month = issue_date[:7]
                segment = intercompany_customers[cust]
                amt = float(row.get("amount", 0) or 0)
                if month in months_a_set:
                    intercompany_rev_a[segment] += amt
                if month in months_b_set:
                    intercompany_rev_b[segment] += amt
    except Exception as e:
        return {"FAILED": f"error reading invoices.csv: {e}"}

    data_a = defaultdict(lambda: defaultdict(float))
    data_b = defaultdict(lambda: defaultdict(float))
    try:
        with open(income_path, newline="") as f:
            for row in csv.DictReader(f):
                month = row.get("month", "")
                account = row.get("account", "")
                pl = row.get("product_line", "")
                amt = float(row.get("amount", 0) or 0)
                if month in months_a_set:
                    data_a[pl][account] += amt
                if month in months_b_set:
                    data_b[pl][account] += amt
    except Exception as e:
        return {"FAILED": f"error reading income_statement_monthly.csv: {e}"}

    product_lines = set()
    for pl in list(data_a.keys()) + list(data_b.keys()):
        if pl != "Corporate":
            product_lines.add(pl)
    for pl in ("Commercial", "Industrial", "Retail"):
        product_lines.add(pl)

    COGS_ACCOUNTS = ["COGS - Materials", "COGS - Labor", "Freight-In"]
    OPEX_ACCOUNTS = ["Marketing", "Professional Fees", "Rent", "Salaries & Benefits", "Software", "Travel", "Utilities"]

    def get_revenue(data, intercompany_map, pl):
        rev = data.get(pl, {}).get("Revenue", 0.0)
        rev -= intercompany_map.get(pl, 0.0)
        return rev

    def get_cogs(data, pl):
        return sum(data.get(pl, {}).get(acc, 0.0) for acc in COGS_ACCOUNTS)

    by_product_line = {}
    intercompany_notes = []
    for pl in sorted(product_lines):
        rev_a = get_revenue(data_a, intercompany_rev_a, pl)
        rev_b = get_revenue(data_b, intercompany_rev_b, pl)
        cogs_a = get_cogs(data_a, pl)
        cogs_b = get_cogs(data_b, pl)
        gp_a = rev_a - cogs_a
        gp_b = rev_b - cogs_b
        gm_pct_a = (gp_a / rev_a * 100) if rev_a else None
        gm_pct_b = (gp_b / rev_b * 100) if rev_b else None
        rev_var = rev_b - rev_a
        rev_var_pct = (rev_var / abs(rev_a) * 100) if rev_a else None
        cogs_var = cogs_b - cogs_a
        cogs_var_pct = (cogs_var / abs(cogs_a) * 100) if cogs_a else None
        gp_var = gp_b - gp_a
        by_product_line[pl] = {
            "revenue_a": rev_a, "revenue_b": rev_b, "revenue_variance": rev_var, "revenue_variance_pct": rev_var_pct,
            "cogs_a": cogs_a, "cogs_b": cogs_b, "cogs_variance": cogs_var, "cogs_variance_pct": cogs_var_pct,
            "gross_profit_a": gp_a, "gross_profit_b": gp_b, "gross_profit_variance": gp_var,
            "gross_margin_pct_a": gm_pct_a, "gross_margin_pct_b": gm_pct_b,
        }
        ic_a = intercompany_rev_a.get(pl, 0.0)
        ic_b = intercompany_rev_b.get(pl, 0.0)
        if ic_a or ic_b:
            intercompany_notes.append(
                f"{pl}: excluded ${ic_a:,.2f} in period A, ${ic_b:,.2f} in period B"
            )

    total_rev_a = sum(by_product_line[pl]["revenue_a"] for pl in by_product_line)
    total_rev_b = sum(by_product_line[pl]["revenue_b"] for pl in by_product_line)
    total_cogs_a = sum(by_product_line[pl]["cogs_a"] for pl in by_product_line)
    total_cogs_b = sum(by_product_line[pl]["cogs_b"] for pl in by_product_line)
    total_gp_a = total_rev_a - total_cogs_a
    total_gp_b = total_rev_b - total_cogs_b

    opex_detail = {}
    total_opex_a = 0.0
    total_opex_b = 0.0
    for acc in OPEX_ACCOUNTS:
        a_val = data_a.get("Corporate", {}).get(acc, 0.0)
        b_val = data_b.get("Corporate", {}).get(acc, 0.0)
        var = b_val - a_val
        var_pct = (var / abs(a_val) * 100) if a_val else None
        opex_detail[acc] = {"a": a_val, "b": b_val, "variance": var, "variance_pct": var_pct}
        total_opex_a += a_val
        total_opex_b += b_val

    interest_a = data_a.get("Corporate", {}).get("Interest Expense", 0.0)
    interest_b = data_b.get("Corporate", {}).get("Interest Expense", 0.0)

    op_inc_a = total_gp_a - total_opex_a
    op_inc_b = total_gp_b - total_opex_b
    net_inc_a = op_inc_a - interest_a
    net_inc_b = op_inc_b - interest_b

    def var_pct_fn(a, b):
        return ((b - a) / abs(a) * 100) if a else None

    total = {
        "revenue_a": total_rev_a, "revenue_b": total_rev_b, "revenue_variance": total_rev_b - total_rev_a,
        "revenue_variance_pct": var_pct_fn(total_rev_a, total_rev_b),
        "cogs_a": total_cogs_a, "cogs_b": total_cogs_b, "cogs_variance": total_cogs_b - total_cogs_a,
        "cogs_variance_pct": var_pct_fn(total_cogs_a, total_cogs_b),
        "gross_profit_a": total_gp_a, "gross_profit_b": total_gp_b, "gross_profit_variance": total_gp_b - total_gp_a,
        "gross_margin_pct_a": (total_gp_a / total_rev_a * 100) if total_rev_a else None,
        "gross_margin_pct_b": (total_gp_b / total_rev_b * 100) if total_rev_b else None,
        "opex_a": total_opex_a, "opex_b": total_opex_b, "opex_variance": total_opex_b - total_opex_a,
        "opex_variance_pct": var_pct_fn(total_opex_a, total_opex_b),
        "operating_income_a": op_inc_a, "operating_income_b": op_inc_b,
        "operating_income_variance": op_inc_b - op_inc_a,
        "operating_income_variance_pct": var_pct_fn(op_inc_a, op_inc_b),
        "interest_expense_a": interest_a, "interest_expense_b": interest_b,
        "net_income_a": net_inc_a, "net_income_b": net_inc_b,
        "net_income_variance": net_inc_b - net_inc_a,
        "net_income_variance_pct": var_pct_fn(net_inc_a, net_inc_b),
    }

    headcount = {"period_a_fte": None, "period_b_fte": None, "as_of_month_a": None, "as_of_month_b": None}
    if os.path.exists(headcount_path):
        as_of_a = max(months_a)
        as_of_b = max(months_b)
        fte_a = 0.0
        fte_b = 0.0
        found_a = False
        found_b = False
        try:
            with open(headcount_path, newline="") as f:
                for row in csv.DictReader(f):
                    month = row.get("month", "")
                    fte = float(row.get("fte", 0) or 0)
                    if month == as_of_a:
                        fte_a += fte
                        found_a = True
                    if month == as_of_b:
                        fte_b += fte
                        found_b = True
            headcount["period_a_fte"] = fte_a if found_a else None
            headcount["period_b_fte"] = fte_b if found_b else None
            headcount["as_of_month_a"] = as_of_a
            headcount["as_of_month_b"] = as_of_b
        except Exception:
            pass

    flagged = []

    def consider_flag(account, product_line, a_val, b_val, unfavorable_if_up):
        variance = b_val - a_val
        if a_val:
            vpct = variance / abs(a_val) * 100
            flag = abs(vpct) > 5 and abs(variance) > 10000
        else:
            vpct = None
            flag = abs(variance) > 10000
        if flag:
            favorable = (variance < 0) if unfavorable_if_up else (variance > 0)
            flagged.append({
                "account": account, "product_line": product_line,
                "a": a_val, "b": b_val, "variance": variance,
                "variance_pct": vpct, "favorable": favorable,
            })

    for pl in sorted(product_lines):
        bpl = by_product_line[pl]
        consider_flag("Revenue", pl, bpl["revenue_a"], bpl["revenue_b"], unfavorable_if_up=False)
        consider_flag("COGS", pl, bpl["cogs_a"], bpl["cogs_b"], unfavorable_if_up=True)
        consider_flag("Gross Profit", pl, bpl["gross_profit_a"], bpl["gross_profit_b"], unfavorable_if_up=False)

    consider_flag("Revenue", "TOTAL", total_rev_a, total_rev_b, unfavorable_if_up=False)
    consider_flag("COGS", "TOTAL", total_cogs_a, total_cogs_b, unfavorable_if_up=True)
    consider_flag("Gross Profit", "TOTAL", total_gp_a, total_gp_b, unfavorable_if_up=False)
    consider_flag("OpEx", "TOTAL", total_opex_a, total_opex_b, unfavorable_if_up=True)
    consider_flag("Operating Income", "TOTAL", op_inc_a, op_inc_b, unfavorable_if_up=False)
    consider_flag("Interest Expense", "TOTAL", interest_a, interest_b, unfavorable_if_up=True)
    consider_flag("Net Income", "TOTAL", net_inc_a, net_inc_b, unfavorable_if_up=False)

    for acc in OPEX_ACCOUNTS:
        d = opex_detail[acc]
        consider_flag(acc, "TOTAL", d["a"], d["b"], unfavorable_if_up=True)

    flagged.sort(key=lambda x: abs(x["variance"]), reverse=True)

    if intercompany_notes:
        intercompany_note = (
            "Intercompany revenue excluded (Fernhill Canada / Industrial segment): "
            + "; ".join(intercompany_notes)
            + ". CAVEAT: matching COGS cannot be backed out for excluded intercompany revenue (no customer-level cost data) for any product line noted above."
        )
    else:
        intercompany_note = "No intercompany activity found in either period for the selected months."

    result = {
        "period_a": {"months": months_a},
        "period_b": {"months": months_b},
        "by_product_line": by_product_line,
        "total": total,
        "opex_detail": opex_detail,
        "headcount": headcount,
        "flagged_variances": flagged,
        "intercompany_note": intercompany_note,
    }

    if verbose:
        lines = []
        lines.append("=" * 70)
        lines.append("FERNHILL PERIOD-OVER-PERIOD COMPARISON")
        lines.append(f"Period A (baseline): {', '.join(months_a)}")
        lines.append(f"Period B (comparison): {', '.join(months_b)}")
        lines.append("=" * 70)
        lines.append("\nBY PRODUCT LINE (Revenue / COGS / Gross Profit / Margin %)")
        for pl in sorted(product_lines):
            bpl = by_product_line[pl]
            lines.append(f"\n{pl}:")
            lines.append(f"  Revenue:      A={bpl['revenue_a']:>14,.2f}  B={bpl['revenue_b']:>14,.2f}  Var={bpl['revenue_variance']:>14,.2f}")
            lines.append(f"  COGS:         A={bpl['cogs_a']:>14,.2f}  B={bpl['cogs_b']:>14,.2f}  Var={bpl['cogs_variance']:>14,.2f}")
            lines.append(f"  Gross Profit: A={bpl['gross_profit_a']:>14,.2f}  B={bpl['gross_profit_b']:>14,.2f}  Var={bpl['gross_profit_variance']:>14,.2f}")
            gm_a_str = f"{bpl['gross_margin_pct_a']:.1f}%" if bpl['gross_margin_pct_a'] is not None else "N/A"
            gm_b_str = f"{bpl['gross_margin_pct_b']:.1f}%" if bpl['gross_margin_pct_b'] is not None else "N/A"
            lines.append(f"  Margin %:     A={gm_a_str}  B={gm_b_str}")

        lines.append("\n" + "=" * 70)
        lines.append("TOTAL COMPANY SUMMARY")
        lines.append("=" * 70)
        lines.append(f"Revenue:            A={total['revenue_a']:>14,.2f}  B={total['revenue_b']:>14,.2f}  Var={total['revenue_variance']:>14,.2f}")
        lines.append(f"COGS:               A={total['cogs_a']:>14,.2f}  B={total['cogs_b']:>14,.2f}  Var={total['cogs_variance']:>14,.2f}")
        lines.append(f"Gross Profit:       A={total['gross_profit_a']:>14,.2f}  B={total['gross_profit_b']:>14,.2f}  Var={total['gross_profit_variance']:>14,.2f}")
        gm_a_str = f"{total['gross_margin_pct_a']:.1f}%" if total['gross_margin_pct_a'] is not None else "N/A"
        gm_b_str = f"{total['gross_margin_pct_b']:.1f}%" if total['gross_margin_pct_b'] is not None else "N/A"
        lines.append(f"Gross Margin %:     A={gm_a_str}  B={gm_b_str}")
        lines.append("\nOpEx Detail:")
        for acc in OPEX_ACCOUNTS:
            d = opex_detail[acc]
            lines.append(f"  {acc:<20} A={d['a']:>14,.2f}  B={d['b']:>14,.2f}  Var={d['variance']:>14,.2f}")
        lines.append(f"Total OpEx:         A={total['opex_a']:>14,.2f}  B={total['opex_b']:>14,.2f}  Var={total['opex_variance']:>14,.2f}")
        lines.append(f"Operating Income:   A={total['operating_income_a']:>14,.2f}  B={total['operating_income_b']:>14,.2f}  Var={total['operating_income_variance']:>14,.2f}")
        lines.append(f"Interest Expense:   A={total['interest_expense_a']:>14,.2f}  B={total['interest_expense_b']:>14,.2f}")
        lines.append(f"Net Income:         A={total['net_income_a']:>14,.2f}  B={total['net_income_b']:>14,.2f}  Var={total['net_income_variance']:>14,.2f}")
        lines.append(f"\nHeadcount FTE (as of {headcount['as_of_month_a']}): A={headcount['period_a_fte']}   (as of {headcount['as_of_month_b']}): B={headcount['period_b_fte']}")

        lines.append("\n" + "=" * 70)
        lines.append("FLAGGED VARIANCES (threshold: >5% AND >$10,000)")
        lines.append("=" * 70)
        if flagged:
            for fv in flagged:
                pct_str = f"{fv['variance_pct']:.1f}%" if fv['variance_pct'] is not None else "no prior-period baseline"
                fav_str = "FAVORABLE" if fv["favorable"] else "UNFAVORABLE"
                lines.append(f"  [{fav_str}] {fv['product_line']} / {fv['account']}: A={fv['a']:,.2f} B={fv['b']:,.2f} Var={fv['variance']:,.2f} ({pct_str})")
        else:
            lines.append("  None.")

        lines.append("\n" + "=" * 70)
        lines.append("INTERCOMPANY NOTE")
        lines.append(intercompany_note)
        lines.append("=" * 70)

        print("\n".join(lines))

    return result
