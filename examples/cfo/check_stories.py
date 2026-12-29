#!/usr/bin/env python3
"""Check each recorded answer against the truth in the data.

    .venv/bin/python examples/cfo/check_stories.py

A plain keyword check: does the answer name the thing at all? It cannot tell
a good explanation from a bad one, so read results/transcript.md for that.
It is here to make one question cheap to answer: did the agent find it?
The reports are checked for the six planted stories, and the later ones for
the amount past due. The commission answers and
the overdue letters have one right result each, so those are worked out here
from the books and compared. Writes results/story_checks.json.
"""
import csv
import datetime
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent

STORIES = {
    "bracken_price_rise": r"bracken",
    "corvid_slow_paying": r"corvid",
    "intercompany_removed": r"fernhill canada|intercompany|inter-company",
    "duplicate_software": r"cindral|halberd|software",
    "may_travel_spike": r"travel",
    "credit_line_and_interest": r"credit line|line of credit|revolver|interest",
}


RATES = {"Industrial": 0.015, "Commercial": 0.02, "Retail": 0.03}
MONTHS = {"april": "2026-04", "may": "2026-05", "june": "2026-06", "july": "2026-07",
          "august": "2026-08"}


def invoices() -> list[dict]:
    with open(HERE / "company_data" / "invoices.csv", newline="") as f:
        return list(csv.DictReader(f))


def days_late(due: str, on: str) -> int:
    return (datetime.date.fromisoformat(on) - datetime.date.fromisoformat(due)).days


def commission(month: str) -> float:
    with open(HERE / "company_data" / "customers.csv", newline="") as f:
        customers = {r["customer"]: r for r in csv.DictReader(f)}
    total = 0.0
    for i in invoices():
        who = customers[i["customer"]]
        if i["paid_date"].startswith(month) and who["intercompany"] == "no":
            half = 0.5 if days_late(i["due_date"], i["paid_date"]) > 15 else 1
            total += float(i["amount"]) * RATES[who["segment"]] * half
    return total


def overdue(month: str) -> list[dict]:
    """Corvid's unpaid, late invoices as the books stood at the end of `month`."""
    year, number = map(int, month.split("-"))
    end = str(datetime.date(year, number + 1, 1) - datetime.timedelta(1))
    return [i for i in invoices() if i["customer"] == "Corvid Logistics" and i["due_date"] < end
            and i["issue_date"] <= end and (not i["paid_date"] or i["paid_date"] > end)]


def past_due_right(name: str, answer: str) -> bool:
    """The first dollar figure a report calls past due, against the books."""
    said = re.search(r"\$([\d,]+)\s+(?:currently\s+)?past due", answer)
    owed = sum(float(i["amount"]) for i in overdue(MONTHS[name.split("-")[0]]))
    return bool(said) and abs(int(said[1].replace(",", "")) - owed) < 1


def check_job(name: str, answer: str) -> dict[str, bool]:
    month = MONTHS[name.split("-")[0]]
    plain = answer.replace(",", "")
    if name.endswith("commission"):
        total = commission(month)
        return {"right_total": f"{total:.2f}" in plain or f"${total:.0f}" in plain}
    late = overdue(month)
    return {"every_invoice": all(i["invoice_id"] in answer for i in late),
            "right_total": f"{sum(float(i['amount']) for i in late):.0f}" in plain
            or f"{sum(float(i['amount']) for i in late):.2f}" in plain,
            "thanks_them": "thank" in answer.lower(),
            "asks_for_friday": "friday" in answer.lower(),
            "signed": "Accounts, Fernhill Manufacturing" in answer}


def main() -> None:
    steps = json.loads((HERE / "results" / "steps.json").read_text())
    out = []
    for s in steps:
        if s["kind"] not in ("task", "fresh"):
            continue
        text = s["answer"].lower()
        if s["name"].endswith(("commission", "letter")):
            found = check_job(s["name"], s["answer"])
        else:
            found = {k: bool(re.search(p, text)) for k, p in STORIES.items()}
            if s["name"] in ("july-report", "august-report", "august-fresh-session"):
                found["past_due_total"] = past_due_right(s["name"], s["answer"])
        out.append({"n": s["n"], "name": s["name"], "found": found, "score": sum(found.values()),
                    "of": len(found)})
        missing = [k for k, v in found.items() if not v]
        print(f"{s['n']:02d} {s['name']:<24} {sum(found.values())}/{len(found)}"
              + (f"  missing: {', '.join(missing)}" if missing else ""))
    (HERE / "results" / "story_checks.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
