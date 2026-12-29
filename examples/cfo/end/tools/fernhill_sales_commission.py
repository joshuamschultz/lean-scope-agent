"""Calculates Fernhill sales commission for a month based on cash collected (invoices paid that month), applying segment rates with late-payment rate halving and intercompany exclusion."""

def fernhill_sales_commission(self, month: str, company_data_dir: str = "company_data", verbose: bool = True) -> dict:
    import csv
    import os
    import datetime
    from collections import defaultdict

    if not isinstance(month, str) or len(month) != 7 or month[4] != "-":
        return "FAILED: month must be a string in 'YYYY-MM' format"
    try:
        datetime.datetime.strptime(month + "-01", "%Y-%m-%d")
    except ValueError:
        return "FAILED: month must be a valid 'YYYY-MM' value"

    customers_path = os.path.join(company_data_dir, "customers.csv")
    invoices_path = os.path.join(company_data_dir, "invoices.csv")
    if not os.path.isfile(customers_path):
        return f"FAILED: customers.csv not found in {company_data_dir}"
    if not os.path.isfile(invoices_path):
        return f"FAILED: invoices.csv not found in {company_data_dir}"

    RATE_SCHEDULE = {"industrial": 0.015, "commercial": 0.02, "retail": 0.03}

    customers = {}
    try:
        with open(customers_path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                name = (row.get("customer") or "").strip()
                if not name:
                    continue
                customers[name] = {
                    "segment": (row.get("segment") or "Unknown").strip(),
                    "intercompany": (row.get("intercompany") or "no").strip().lower(),
                }
    except Exception as e:
        return f"FAILED: error reading customers.csv: {e}"

    def parse_date(s):
        s = (s or "").strip()
        if not s:
            return None
        try:
            return datetime.datetime.strptime(s, "%Y-%m-%d").date()
        except ValueError:
            return None

    by_invoice = []
    try:
        with open(invoices_path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                paid_date_str = (row.get("paid_date") or "").strip()
                if not paid_date_str or paid_date_str[:7] != month:
                    continue
                paid_date = parse_date(paid_date_str)
                if paid_date is None:
                    continue
                due_date = parse_date(row.get("due_date"))
                cust_name = (row.get("customer") or "").strip()
                try:
                    amount = float(row.get("amount") or 0)
                except ValueError:
                    amount = 0.0

                cust_info = customers.get(cust_name, {"segment": "Unknown", "intercompany": "no"})
                segment = cust_info["segment"]
                intercompany = cust_info["intercompany"]

                base_rate = RATE_SCHEDULE.get(segment.strip().lower(), 0.0)
                days_late = None
                if due_date is not None:
                    days_late = (paid_date - due_date).days

                if intercompany == "yes":
                    rate_applied = 0.0
                elif days_late is not None and days_late > 15:
                    rate_applied = base_rate / 2.0
                else:
                    rate_applied = base_rate

                commission = amount * rate_applied

                by_invoice.append({
                    "invoice_id": (row.get("invoice_id") or "").strip(),
                    "customer": cust_name,
                    "segment": segment,
                    "due_date": row.get("due_date") or "",
                    "paid_date": paid_date_str,
                    "days_late": days_late,
                    "amount": amount,
                    "rate_applied": rate_applied,
                    "commission": commission,
                    "intercompany": intercompany,
                    "base_rate": base_rate,
                })
    except Exception as e:
        return f"FAILED: error reading invoices.csv: {e}"

    total_cash_collected = sum(inv["amount"] for inv in by_invoice)
    total_commission = sum(inv["commission"] for inv in by_invoice if inv["intercompany"] != "yes")

    cust_agg = defaultdict(lambda: {
        "customer": "", "segment": "", "intercompany": "no",
        "invoices_paid": 0, "cash_collected": 0.0, "commission": 0.0,
        "full_rate_amount": 0.0, "half_rate_amount": 0.0,
    })

    for inv in by_invoice:
        c = cust_agg[inv["customer"]]
        c["customer"] = inv["customer"]
        c["segment"] = inv["segment"]
        c["intercompany"] = inv["intercompany"]
        c["invoices_paid"] += 1
        c["cash_collected"] += inv["amount"]
        c["commission"] += inv["commission"]
        if inv["intercompany"] != "yes":
            if inv["rate_applied"] < inv["base_rate"]:
                c["half_rate_amount"] += inv["amount"]
            else:
                c["full_rate_amount"] += inv["amount"]

    by_customer = list(cust_agg.values())
    by_customer.sort(key=lambda x: (x["intercompany"] == "yes", -x["commission"]))

    by_invoice_sorted = sorted(by_invoice, key=lambda x: (x["customer"], x["paid_date"]))
    by_invoice_out = [{
        "invoice_id": inv["invoice_id"],
        "customer": inv["customer"],
        "segment": inv["segment"],
        "due_date": inv["due_date"],
        "paid_date": inv["paid_date"],
        "days_late": inv["days_late"],
        "amount": inv["amount"],
        "rate_applied": inv["rate_applied"],
        "commission": inv["commission"],
    } for inv in by_invoice_sorted]

    result = {
        "month": month,
        "total_cash_collected": total_cash_collected,
        "total_commission": total_commission,
        "by_customer": by_customer,
        "by_invoice": by_invoice_out,
    }

    if verbose:
        print("=" * 70)
        print(f"FERNHILL SALES COMMISSION REPORT - {month}")
        print("=" * 70)
        print("Rate schedule: Industrial 1.5% | Commercial 2% | Retail 3%")
        print("Rate HALVED if paid more than 15 days after due_date.")
        print("Fernhill Canada / any intercompany customer = $0 commission always.")
        print("-" * 70)
        print(f"Total cash collected (all invoices paid in month): {total_cash_collected:,.2f}")
        print(f"Total commission earned (excl. intercompany):      {total_commission:,.2f}")
        print("-" * 70)
        print("PER-CUSTOMER SUMMARY")
        header = f"{'Customer':<25}{'Segment':<12}{'Intercompany':<13}{'Invoices':<9}{'Cash Collected':>16}{'Commission':>14}"
        print(header)
        print("-" * len(header))
        for c in by_customer:
            note = ""
            if c["half_rate_amount"] > 0:
                note = " (some invoices half-rate due to late payment)"
            print(f"{c['customer']:<25}{c['segment']:<12}{c['intercompany']:<13}{c['invoices_paid']:<9}{c['cash_collected']:>16,.2f}{c['commission']:>14,.2f}{note}")
        print("-" * 70)
        print("PER-INVOICE DETAIL (sorted by customer, then paid date)")
        header2 = f"{'Invoice':<12}{'Customer':<25}{'Segment':<12}{'Due':<12}{'Paid':<12}{'DaysLate':>9}{'Amount':>12}{'Rate':>8}{'Commission':>12}"
        print(header2)
        print("-" * len(header2))
        for inv in by_invoice_out:
            dl = inv["days_late"] if inv["days_late"] is not None else "N/A"
            print(f"{inv['invoice_id']:<12}{inv['customer']:<25}{inv['segment']:<12}{inv['due_date']:<12}{inv['paid_date']:<12}{str(dl):>9}{inv['amount']:>12,.2f}{inv['rate_applied']*100:>7.3f}%{inv['commission']:>12,.2f}")
        print("=" * 70)

    return result
