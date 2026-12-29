"""Builds Fernhill cash/AR/AP position as of a date: cash & credit line, AR/AP aging with prior-month trend, trailing-90-day ex-intercompany DSO, and mandatory >20%-revenue customer concentration callouts (always includes Corvid Logistics)."""

def fernhill_cash_ar_ap_position(self, as_of_date: str, company_data_dir: str = 'company_data', verbose: bool = True) -> dict:
    import csv, os, datetime, calendar
    from collections import defaultdict

    try:
        as_of = datetime.datetime.strptime(as_of_date, '%Y-%m-%d').date()
    except Exception:
        return {'error': 'FAILED: invalid as_of_date ' + str(as_of_date) + ', expected YYYY-MM-DD'}

    def parse_date_opt(s):
        if s is None or str(s).strip() == '':
            return None
        return datetime.datetime.strptime(s.strip(), '%Y-%m-%d').date()

    def read_csv(path):
        if not os.path.isfile(path):
            return None
        with open(path, newline='') as f:
            return list(csv.DictReader(f))

    customers_path = os.path.join(company_data_dir, 'customers.csv')
    invoices_path = os.path.join(company_data_dir, 'invoices.csv')
    bills_path = os.path.join(company_data_dir, 'bills.csv')
    cash_path = os.path.join(company_data_dir, 'cash_and_debt.csv')

    customers_rows = read_csv(customers_path)
    if customers_rows is None:
        return {'error': 'FAILED: customers.csv not found in ' + str(company_data_dir)}
    invoices_rows = read_csv(invoices_path)
    if invoices_rows is None:
        return {'error': 'FAILED: invoices.csv not found in ' + str(company_data_dir)}
    bills_rows = read_csv(bills_path)
    if bills_rows is None:
        return {'error': 'FAILED: bills.csv not found in ' + str(company_data_dir)}
    cash_rows = read_csv(cash_path)
    if cash_rows is None:
        return {'error': 'FAILED: cash_and_debt.csv not found in ' + str(company_data_dir)}

    customer_info = {}
    for row in customers_rows:
        name = row.get('customer')
        if name is None:
            continue
        customer_info[name] = {
            'segment': row.get('segment', '') or '',
            'intercompany': (row.get('intercompany', '') or '').strip().lower() == 'yes'
        }

    invoices = []
    for row in invoices_rows:
        try:
            amount = float(row.get('amount', 0) or 0)
        except ValueError:
            amount = 0.0
        inv = dict(row)
        inv['amount'] = amount
        inv['issue_date_parsed'] = parse_date_opt(row.get('issue_date'))
        inv['due_date_parsed'] = parse_date_opt(row.get('due_date'))
        inv['paid_date_parsed'] = parse_date_opt(row.get('paid_date'))
        invoices.append(inv)

    bills = []
    for row in bills_rows:
        try:
            amount = float(row.get('amount', 0) or 0)
        except ValueError:
            amount = 0.0
        b = dict(row)
        b['amount'] = amount
        b['bill_date_parsed'] = parse_date_opt(row.get('bill_date'))
        b['due_date_parsed'] = parse_date_opt(row.get('due_date'))
        b['paid_date_parsed'] = parse_date_opt(row.get('paid_date'))
        bills.append(b)

    BUCKET_NAMES = ['Current', '1-30', '31-60', '61-90', '90+']

    def bucket_for(days_past_due):
        if days_past_due <= 0:
            return 'Current'
        elif days_past_due <= 30:
            return '1-30'
        elif days_past_due <= 60:
            return '31-60'
        elif days_past_due <= 90:
            return '61-90'
        else:
            return '90+'

    def ar_aging_as_of(cutoff):
        buckets_total = {b: 0.0 for b in BUCKET_NAMES}
        by_customer = defaultdict(lambda: {'total': 0.0, 'buckets': {b: 0.0 for b in BUCKET_NAMES}})
        for inv in invoices:
            issue = inv['issue_date_parsed']
            if issue is None or issue > cutoff:
                continue
            paid = inv['paid_date_parsed']
            if paid is not None and paid <= cutoff:
                continue
            due = inv['due_date_parsed'] or issue
            days_past_due = (cutoff - due).days
            bkt = bucket_for(days_past_due)
            cust = inv.get('customer', '')
            by_customer[cust]['total'] += inv['amount']
            by_customer[cust]['buckets'][bkt] += inv['amount']
            buckets_total[bkt] += inv['amount']
        total_open = sum(buckets_total.values())
        return total_open, buckets_total, by_customer

    def ap_aging_as_of(cutoff):
        buckets_total = {b: 0.0 for b in BUCKET_NAMES}
        by_vendor = defaultdict(lambda: {'total': 0.0, 'buckets': {b: 0.0 for b in BUCKET_NAMES}})
        for bill in bills:
            bd = bill['bill_date_parsed']
            if bd is None or bd > cutoff:
                continue
            paid = bill['paid_date_parsed']
            if paid is not None and paid <= cutoff:
                continue
            due = bill['due_date_parsed'] or bd
            days_past_due = (cutoff - due).days
            bkt = bucket_for(days_past_due)
            vendor = bill.get('vendor', '')
            by_vendor[vendor]['total'] += bill['amount']
            by_vendor[vendor]['buckets'][bkt] += bill['amount']
            buckets_total[bkt] += bill['amount']
        total_open = sum(buckets_total.values())
        return total_open, buckets_total, by_vendor

    year = as_of.year
    month = as_of.month
    if month == 1:
        prior_year = year - 1
        prior_month = 12
    else:
        prior_year = year
        prior_month = month - 1
    prior_month_last_day = calendar.monthrange(prior_year, prior_month)[1]
    prior_month_end = datetime.date(prior_year, prior_month, prior_month_last_day)
    prior_month_str = '%04d-%02d' % (prior_year, prior_month)
    current_month_str = as_of_date[:7]

    cash_by_month = {}
    for row in cash_rows:
        cash_by_month[row.get('month')] = row

    cash_row = cash_by_month.get(current_month_str)
    prior_cash_row = cash_by_month.get(prior_month_str)

    def fnum(row, key):
        if row is None:
            return None
        v = row.get(key)
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    cash_balance = fnum(cash_row, 'cash_balance')
    prior_cash_balance = fnum(prior_cash_row, 'cash_balance')
    change_cash = (cash_balance - prior_cash_balance) if (cash_balance is not None and prior_cash_balance is not None) else None
    credit_line_drawn = fnum(cash_row, 'credit_line_drawn')
    credit_line_limit = fnum(cash_row, 'credit_line_limit')
    credit_line_available = (credit_line_limit - credit_line_drawn) if (credit_line_limit is not None and credit_line_drawn is not None) else None

    ar_total, ar_buckets, ar_by_cust = ar_aging_as_of(as_of)
    ar_total_prior, ar_buckets_prior, ar_by_cust_prior = ar_aging_as_of(prior_month_end)
    ap_total, ap_buckets, ap_by_vendor = ap_aging_as_of(as_of)
    ap_total_prior, ap_buckets_prior, ap_by_vendor_prior = ap_aging_as_of(prior_month_end)

    ar_by_customer_list = []
    for cust, data in ar_by_cust.items():
        info = customer_info.get(cust, {'segment': '', 'intercompany': False})
        ar_by_customer_list.append({
            'customer': cust,
            'segment': info['segment'],
            'intercompany': 'yes' if info['intercompany'] else 'no',
            'total': data['total'],
            'buckets': data['buckets']
        })
    ar_by_customer_list.sort(key=lambda r: r['total'], reverse=True)

    ap_by_vendor_list = []
    for vendor, data in ap_by_vendor.items():
        ap_by_vendor_list.append({'vendor': vendor, 'total': data['total'], 'buckets': data['buckets']})
    ap_by_vendor_list.sort(key=lambda r: r['total'], reverse=True)

    window_start_excl = as_of - datetime.timedelta(days=90)
    window_start_incl = window_start_excl + datetime.timedelta(days=1)
    window_end = as_of

    revenue_by_customer_90 = defaultdict(float)
    for inv in invoices:
        issue = inv['issue_date_parsed']
        if issue is None:
            continue
        if issue > window_start_excl and issue <= window_end:
            cust = inv.get('customer', '')
            revenue_by_customer_90[cust] += inv['amount']

    total_rev_90_ex_ic = 0.0
    for cust, rev in revenue_by_customer_90.items():
        info = customer_info.get(cust, {'intercompany': False})
        if not info.get('intercompany'):
            total_rev_90_ex_ic += rev

    ar_open_ex_ic = 0.0
    for cust, data in ar_by_cust.items():
        info = customer_info.get(cust, {'intercompany': False})
        if not info.get('intercompany'):
            ar_open_ex_ic += data['total']

    dso_total_ex_intercompany = (ar_open_ex_ic / total_rev_90_ex_ic * 90) if total_rev_90_ex_ic > 0 else None

    dso_by_customer = {}
    all_customers_set = set(list(ar_by_cust.keys()) + list(revenue_by_customer_90.keys()) + list(customer_info.keys()))
    for cust in all_customers_set:
        rev90 = revenue_by_customer_90.get(cust, 0.0)
        open_ar_cust = ar_by_cust.get(cust, {'total': 0.0})['total']
        if rev90 > 0:
            dso_by_customer[cust] = open_ar_cust / rev90 * 90
        else:
            dso_by_customer[cust] = None

    concentration_rows = []
    for cust, rev in revenue_by_customer_90.items():
        info = customer_info.get(cust, {'segment': '', 'intercompany': False})
        if info.get('intercompany'):
            continue
        pct = (rev / total_rev_90_ex_ic * 100) if total_rev_90_ex_ic > 0 else 0.0
        concentration_rows.append({
            'customer': cust,
            'segment': info.get('segment', ''),
            'intercompany': 'no',
            'trailing_90d_revenue': rev,
            'pct_of_total_trailing_90d_revenue': pct
        })

    flagged_names = set(r['customer'] for r in concentration_rows if r['pct_of_total_trailing_90d_revenue'] > 20.0)
    if 'Corvid Logistics' in customer_info:
        flagged_names.add('Corvid Logistics')

    concentration_flags = []
    for r in concentration_rows:
        if r['customer'] in flagged_names:
            cust = r['customer']
            open_ar_data = ar_by_cust.get(cust, {'total': 0.0, 'buckets': {b: 0.0 for b in BUCKET_NAMES}})
            concentration_flags.append({
                'customer': cust,
                'segment': r['segment'],
                'intercompany': r['intercompany'],
                'trailing_90d_revenue': r['trailing_90d_revenue'],
                'pct_of_total_trailing_90d_revenue': r['pct_of_total_trailing_90d_revenue'],
                'open_ar': open_ar_data['total'],
                'buckets': open_ar_data['buckets'],
                'dso': dso_by_customer.get(cust)
            })
    for name in flagged_names:
        if not any(f['customer'] == name for f in concentration_flags):
            info = customer_info.get(name, {'segment': '', 'intercompany': False})
            open_ar_data = ar_by_cust.get(name, {'total': 0.0, 'buckets': {b: 0.0 for b in BUCKET_NAMES}})
            concentration_flags.append({
                'customer': name,
                'segment': info.get('segment', ''),
                'intercompany': 'yes' if info.get('intercompany') else 'no',
                'trailing_90d_revenue': revenue_by_customer_90.get(name, 0.0),
                'pct_of_total_trailing_90d_revenue': (revenue_by_customer_90.get(name, 0.0) / total_rev_90_ex_ic * 100) if total_rev_90_ex_ic > 0 else 0.0,
                'open_ar': open_ar_data['total'],
                'buckets': open_ar_data['buckets'],
                'dso': dso_by_customer.get(name)
            })
    concentration_flags.sort(key=lambda r: r['pct_of_total_trailing_90d_revenue'], reverse=True)

    dup_map = defaultdict(list)
    for b in bills:
        bd = b['bill_date_parsed']
        if bd is None:
            continue
        key = (b.get('vendor', ''), round(b['amount'], 2), bd.strftime('%Y-%m'))
        dup_map[key].append(b)
    possible_duplicates = []
    for key, blist in dup_map.items():
        if len(blist) > 1:
            vendor, amount, ym = key
            possible_duplicates.append({'vendor': vendor, 'amount': amount, 'month': ym, 'count': len(blist)})

    result = {
        'as_of_date': as_of_date,
        'cash': {
            'cash_balance': cash_balance,
            'prior_month_cash_balance': prior_cash_balance,
            'change': change_cash,
            'credit_line_drawn': credit_line_drawn,
            'credit_line_limit': credit_line_limit,
            'credit_line_available': credit_line_available
        },
        'ar': {
            'total_open': ar_total,
            'prior_month_total_open': ar_total_prior,
            'change': ar_total - ar_total_prior,
            'buckets': ar_buckets,
            'by_customer': ar_by_customer_list,
            'dso_total_ex_intercompany': dso_total_ex_intercompany,
            'dso_window': {'start': window_start_incl.isoformat(), 'end': window_end.isoformat()},
            'dso_by_customer': dso_by_customer
        },
        'ap': {
            'total_open': ap_total,
            'prior_month_total_open': ap_total_prior,
            'change': ap_total - ap_total_prior,
            'buckets': ap_buckets,
            'by_vendor': ap_by_vendor_list,
            'possible_duplicates': possible_duplicates
        },
        'concentration_flags': concentration_flags
    }

    if verbose:
        def fmt_money(x):
            if x is None:
                return 'N/A'
            return '$' + format(x, ',.2f')

        prior_cust_totals = {c: d['total'] for c, d in ar_by_cust_prior.items()}
        lines = []
        lines.append('=' * 80)
        lines.append('FERNHILL MANUFACTURING - CASH / AR / AP POSITION REPORT')
        lines.append('As of: ' + as_of_date)
        lines.append('=' * 80)
        lines.append('')
        lines.append('CASH POSITION')
        lines.append('-' * 80)
        lines.append('  Cash balance (' + current_month_str + '): ' + fmt_money(cash_balance))
        lines.append('  Prior month cash balance (' + prior_month_str + '): ' + fmt_money(prior_cash_balance))
        lines.append('  Change: ' + fmt_money(change_cash))
        lines.append('  Credit line drawn: ' + fmt_money(credit_line_drawn))
        lines.append('  Credit line limit: ' + fmt_money(credit_line_limit))
        lines.append('  Credit line available: ' + fmt_money(credit_line_available))
        lines.append('')
        lines.append('ACCOUNTS RECEIVABLE AGING')
        lines.append('-' * 80)
        lines.append('  Total open AR: ' + fmt_money(ar_total) + '  (prior month-end ' + prior_month_end.isoformat() + ': ' + fmt_money(ar_total_prior) + ', change ' + fmt_money(ar_total - ar_total_prior) + ')')
        for bkt in BUCKET_NAMES:
            lines.append('    ' + bkt.ljust(10) + ': ' + fmt_money(ar_buckets[bkt]).rjust(15) + '  (prior: ' + fmt_money(ar_buckets_prior[bkt]) + ')')
        lines.append('')
        lines.append('  Per-customer AR:')
        header = '    ' + 'Customer'.ljust(30) + ' ' + 'Segment'.ljust(12) + ' ' + 'Intercompany'.ljust(12) + ' ' + 'TotalOpen'.rjust(14) + ' ' + ' '.join(b.rjust(10) for b in BUCKET_NAMES)
        lines.append(header)
        for row in ar_by_customer_list:
            bstr = ' '.join(format(row['buckets'][b], ',.2f').rjust(10) for b in BUCKET_NAMES)
            lines.append('    ' + row['customer'][:30].ljust(30) + ' ' + row['segment'][:12].ljust(12) + ' ' + row['intercompany'].ljust(12) + ' ' + format(row['total'], ',.2f').rjust(14) + ' ' + bstr)
        lines.append('')
        lines.append('DSO METHODOLOGY NOTE: DSO = open AR (ex-intercompany) / trailing-90-day billed revenue (ex-intercompany) * 90. Trailing-12-month or full-year revenue is NOT used.')
        lines.append('  Revenue window used: ' + window_start_incl.isoformat() + ' through ' + window_end.isoformat() + ' (trailing 90 calendar days)')
        if dso_total_ex_intercompany is not None:
            lines.append('  DSO total (ex-intercompany): ' + format(dso_total_ex_intercompany, '.1f') + ' days')
        else:
            lines.append('  DSO total (ex-intercompany): N/A (zero trailing-90d revenue)')
        lines.append('  DSO by customer:')
        for cust in sorted(dso_by_customer.keys()):
            d = dso_by_customer[cust]
            dstr = (format(d, '.1f') + ' days') if d is not None else 'N/A'
            lines.append('    ' + cust + ': ' + dstr)
        lines.append('')
        lines.append('CUSTOMER CONCENTRATION RISK (>20 percent of trailing-90d revenue, plus standing Corvid Logistics callout)')
        lines.append('-' * 80)
        if concentration_flags:
            for cf in concentration_flags:
                cust = cf['customer']
                prior_total = prior_cust_totals.get(cust, 0.0)
                trend = cf['open_ar'] - prior_total
                trend_dir = 'up' if trend > 0 else ('down' if trend < 0 else 'flat')
                lines.append('  >> ' + cust + ' (segment=' + str(cf['segment']) + ', intercompany=' + str(cf['intercompany']) + ')')
                lines.append('       Trailing-90d revenue: ' + fmt_money(cf['trailing_90d_revenue']) + '  (' + format(cf['pct_of_total_trailing_90d_revenue'], '.1f') + '% of total ex-intercompany trailing-90d revenue)')
                lines.append('       Open AR: ' + fmt_money(cf['open_ar']) + '  (prior month-end: ' + fmt_money(prior_total) + ', ' + trend_dir + ' ' + fmt_money(abs(trend)) + ')')
                lines.append('       Aging: ' + ', '.join(b + '=' + format(cf['buckets'][b], ',.2f') for b in BUCKET_NAMES))
                dstr = (format(cf['dso'], '.1f') + ' days') if cf['dso'] is not None else 'N/A'
                lines.append('       DSO: ' + dstr)
        else:
            lines.append('  (none)')
        lines.append('')
        lines.append('ACCOUNTS PAYABLE AGING')
        lines.append('-' * 80)
        lines.append('  Total open AP: ' + fmt_money(ap_total) + '  (prior month-end ' + prior_month_end.isoformat() + ': ' + fmt_money(ap_total_prior) + ', change ' + fmt_money(ap_total - ap_total_prior) + ')')
        for bkt in BUCKET_NAMES:
            lines.append('    ' + bkt.ljust(10) + ': ' + fmt_money(ap_buckets[bkt]).rjust(15) + '  (prior: ' + fmt_money(ap_buckets_prior[bkt]) + ')')
        lines.append('')
        lines.append('  Per-vendor AP:')
        header2 = '    ' + 'Vendor'.ljust(30) + ' ' + 'TotalOpen'.rjust(14) + ' ' + ' '.join(b.rjust(10) for b in BUCKET_NAMES)
        lines.append(header2)
        for row in ap_by_vendor_list:
            bstr = ' '.join(format(row['buckets'][b], ',.2f').rjust(10) for b in BUCKET_NAMES)
            lines.append('    ' + row['vendor'][:30].ljust(30) + ' ' + format(row['total'], ',.2f').rjust(14) + ' ' + bstr)
        lines.append('')
        if possible_duplicates:
            lines.append('  WARNING: possible duplicate bills detected:')
            for d in possible_duplicates:
                lines.append('    vendor=' + str(d['vendor']) + ' amount=' + format(d['amount'], '.2f') + ' month=' + str(d['month']) + ' count=' + str(d['count']))
        else:
            lines.append('  No possible duplicate bills detected.')
        lines.append('=' * 80)
        print('\n'.join(lines))

    return result
