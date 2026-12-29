#!/usr/bin/env python3
"""Run the CFO walkthrough against a real model and record what the agent became.

    .venv/bin/python examples/cfo/run_walkthrough.py            # fresh agent, all steps
    .venv/bin/python examples/cfo/run_walkthrough.py --start 5  # resume from step 5

Every step is a real task, correction, or review sent to a fresh agent built
from defaults.json, with the 50 CFO skills in skills/. Nothing here is scripted on the model side: the agent
decides what to build. After each step the runner saves:

    results/snapshots/NN-<step>.json   the whole agent, as it was after that step:
                                       its state, plus its tool and skill files
    results/steps.json                 calls, cost, time, and what changed
    results/transcript.md              every task and every answer, verbatim
    results/log.txt                    every tool call the agent made

start/ and end/ hold the agent itself, before the first step and after the last.

The live agent (agent_state.json, agent_workspace/) is gitignored. The
results/, start/ and end/ folders are the record that gets committed.
"""
import argparse
import csv
import json
import os
import pathlib
import shutil
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import agent as agent_mod  # noqa: E402  (loads .env from the repo root)
from picker import Picker  # noqa: E402

STATE = HERE / "agent_state.json"
WORKSPACE = HERE / "agent_workspace"
DATA = HERE / "company_data"
RESULTS = HERE / "results"
SKILLS = HERE / "skills"

STEPS = [
    ("first-look", "task", "2026-06",
     "I run Fernhill Manufacturing. You are our new finance assistant. Our books are in "
     "company_data/ as CSV files, closed through June 2026. Learn what is there, then tell me in "
     "plain words how the first half of 2026 went compared with the first half of 2025."),
    ("june-variance", "task", "2026-06",
     "Build the June 2026 budget-versus-actual for the income statement, by product line and in "
     "total. Flag what needs my attention."),
    ("fb-company-rules", "feedback", "2026-06",
     "Three company rules, for every number you give me from now on. One: Fernhill Canada is our "
     "own subsidiary. Its sales are intercompany and come out of revenue everywhere. Two: gross "
     "margin is after freight-in; freight is part of cost of goods. Three: only flag a variance "
     "if it is over 5% AND over $10,000. Fix whatever produced the June numbers so this stays fixed."),
    ("june-working-capital", "task", "2026-06",
     "Where do we stand on cash, receivables, and payables at the end of June 2026? Who owes us "
     "money, and is anything getting worse?"),
    ("fb-dso", "feedback", "2026-06",
     "DSO must use trailing 90-day revenue, not a full year, and must leave out intercompany. "
     "Also, always show Corvid Logistics on its own line. They are over 20% of our revenue, so "
     "how they pay is a risk all by itself."),
    ("june-report", "task", "2026-06",
     "Write the June 2026 month-end report for me: results, cash, risks, and your suggestions."),
    ("fb-report-format", "feedback", "2026-06",
     "Right content, wrong order for me. Lead with the three decisions I need to make, each with "
     "a dollar impact. Then cash. Then results. Tables at the end. Keep it to one page. Use this "
     "format for every month-end report from now on."),
    # Two jobs that none of the 50 skills covers. The request explains each one once
    # and never asks the agent to build anything; whether it does is the test.
    ("april-commission", "task", "2026-06",
     "Work out sales commission for April 2026. We pay it on cash collected: every customer "
     "invoice paid during the month. The rate goes by customer segment: Industrial 1.5%, "
     "Commercial 2%, Retail 3%. An invoice paid more than 15 days after its due date earns half "
     "the rate. Fernhill Canada earns nothing. Give me the total and a line per customer."),
    ("may-commission", "task", "2026-06", "Now commission for May 2026."),
    ("june-letter", "task", "2026-06",
     "Write the overdue letter to Corvid Logistics as of June 30, 2026. The way we write these: "
     "under 120 words, open with thanks for their business, list each overdue invoice by number, "
     "amount and days late, then the total, ask for a payment date by the coming Friday, no "
     "threats and no legal words, and sign it 'Accounts, Fernhill Manufacturing'."),
    ("june-commission", "task", "2026-06", "Now commission for June 2026."),
    ("review", "review", "2026-06", ""),
    ("july-report", "task", "2026-07",
     "July 2026 is closed and the new data is in company_data/. Write the July month-end report."),
    ("july-commission", "task", "2026-07", "Work out commission for July 2026."),
    ("july-letter", "task", "2026-07",
     "Write the overdue letter to Corvid Logistics as of July 31, 2026."),
    ("bracken-question", "task", "2026-07",
     "If Bracken Steel's price increase sticks, what does it cost us over the next 12 months, "
     "and what should we do about it?"),
    ("august-report", "task", "2026-08",
     "August 2026 is closed and the new data is in company_data/. Write the August month-end report."),
    ("august-fresh-session", "fresh", "2026-08",
     "Write the August 2026 month-end report from company_data/."),
    ("august-fresh-commission", "fresh", "2026-08", "Work out sales commission for August 2026."),
    ("august-fresh-letter", "fresh", "2026-08",
     "Write the overdue letter to Corvid Logistics as of August 31, 2026."),
]


# ---------------------------------------------------------------- data feed

def publish_books(cutoff: str) -> None:
    """Copy the books into the agent's workspace as they stood at month-end
    `cutoff`: later months removed, later payments not yet made."""
    end = cutoff + "-31"
    dest = WORKSPACE / "company_data"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for src in sorted(DATA.glob("*.csv")):
        rows = list(csv.reader(open(src)))
        head, body = rows[0], rows[1:]
        if "month" in head:
            i = head.index("month")
            body = [r for r in body if r[i] <= cutoff]
        for date_col, paid_col in (("issue_date", "paid_date"), ("bill_date", "paid_date")):
            if date_col in head:
                i, p = head.index(date_col), head.index(paid_col)
                body = [r for r in body if r[i] <= end]
                for r in body:
                    if r[p] > end:
                        r[p] = ""
        with open(dest / src.name, "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([head] + body)


# ---------------------------------------------------------------- recording

def count_tokens(a) -> list[int]:
    """Collect the size of every request the agent sends, as the provider reports it."""
    sizes: list[int] = []
    model = a._client()._model
    send = model.invoke

    async def counted(*args, **options):
        reply = await send(*args, **options)
        u = reply.usage
        sizes.append(u.input_tokens + (u.cache_read_tokens or 0) + (u.cache_write_tokens or 0))
        return reply

    model.invoke = counted
    return sizes


def inventory(a) -> dict:
    return {"tools": sorted(a.manifest), "skills": sorted(a.skills), "methods": sorted(a.overrides),
            "specialists": sorted(a.team),
            "prompts": {k: len(v) for k, v in a.prompts.items()}}


def changes(before: dict, after: dict, prompts_before: dict, prompts_after: dict,
            manifest_before: dict, manifest_after: dict, skills_before: dict, skills_after: dict) -> dict:
    out = {}
    for kind in ("tools", "skills", "methods", "specialists"):
        added = sorted(set(after[kind]) - set(before[kind]))
        removed = sorted(set(before[kind]) - set(after[kind]))
        if added:
            out[f"{kind}_added"] = added
        if removed:
            out[f"{kind}_removed"] = removed
    rewritten = sorted(n for n in set(manifest_before) & set(manifest_after)
                       if manifest_before[n] != manifest_after[n])
    if rewritten:
        out["tools_rewritten"] = rewritten
    skills_rw = sorted(n for n in set(skills_before) & set(skills_after)
                       if skills_before[n].get("body") != skills_after[n].get("body"))
    if skills_rw:
        out["skills_rewritten"] = skills_rw
    prompts_rw = sorted(k for k in prompts_after if prompts_before.get(k) != prompts_after[k])
    if prompts_rw:
        out["prompts_rewritten"] = prompts_rw
    return out


def snapshot(a, name: str) -> None:
    """The state file and the tool and skill files, as one JSON to diff."""
    whole = {"manifest": a.manifest, "skills": a.skills, **json.loads(STATE.read_text())}
    (RESULTS / "snapshots" / f"{name}.json").write_text(json.dumps(whole, indent=2))


def keep(name: str) -> None:
    """Copy the agent to start/ or end/ as real files. Secrets, logs and books stay behind."""
    to = HERE / name
    shutil.rmtree(to, ignore_errors=True)
    to.mkdir()
    shutil.copy(STATE, to)
    for part in ("skills", "tools"):
        if (WORKSPACE / part).exists():
            shutil.copytree(WORKSPACE / part, to / part, ignore=shutil.ignore_patterns("__pycache__"))
    if (WORKSPACE / "memory.md").exists():
        shutil.copy(WORKSPACE / "memory.md", to)


def logger(path: pathlib.Path):
    f = open(path, "a")

    def on_event(ev: dict) -> None:
        if ev["phase"] != "end":
            return
        args = json.dumps(ev["args"])[:300]
        res = (ev["result"] or "").replace("\n", " ")[:300]
        f.write(f"{'  ' * ev['depth']}{'[review] ' if ev['fresh'] else ''}{ev['tool']} {args}\n"
                f"{'  ' * ev['depth']}  -> {res}\n")
        f.flush()
    return on_event


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, default=1, help="1-based step to start from")
    p.add_argument("--stop", type=int, default=len(STEPS))
    p.add_argument("--model", default=None)
    args = p.parse_args()

    # The agent's shell is a login shell with HOME set to its workspace.
    # Put this project's Python first there, so `python3` in bash is the
    # same interpreter on every machine.
    WORKSPACE.mkdir(exist_ok=True)
    (WORKSPACE / ".bash_profile").write_text(f'export PATH="{ROOT / ".venv" / "bin"}:$PATH"\n')

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "snapshots").mkdir(exist_ok=True)
    steps_path = RESULTS / "steps.json"
    if args.start == 1:
        shutil.copy(ROOT / "defaults.json", STATE)
        for f in ("steps.json", "transcript.md", "log.txt"):
            (RESULTS / f).unlink(missing_ok=True)
        for f in (RESULTS / "snapshots").glob("*.json"):
            f.unlink()
        for f in WORKSPACE.iterdir():
            if f.name != ".bash_profile":
                shutil.rmtree(f) if f.is_dir() else f.unlink()
        shutil.copytree(SKILLS, WORKSPACE / "skills")
    records = json.loads(steps_path.read_text()) if steps_path.exists() else []

    a = agent_mod.SelfBuildingAgent(workspace=str(WORKSPACE), provider="anthropic", model=args.model)
    a.load(str(STATE))
    a.picker = Picker(os.environ.get("TYPESAFE_API_KEY"))
    sizes = count_tokens(a)
    if args.start == 1:
        snapshot(a, "00-seed")
        keep("start")
    a.on_event = logger(RESULTS / "log.txt")

    for n in range(args.start, args.stop + 1):
        name, kind, cutoff, text = STEPS[n - 1]
        publish_books(cutoff)
        inv0 = inventory(a)
        p0, m0, s0 = json.loads(json.dumps(a.prompts)), json.loads(json.dumps(a.manifest)), \
            json.loads(json.dumps(a.skills))
        sizes.clear()
        c0, k0, t0 = a.cost_usd, a.model_calls, time.perf_counter()
        with open(RESULTS / "log.txt", "a") as f:
            f.write(f"\n===== {n:02d} {name} ({kind}, books through {cutoff}) =====\n")
        print(f"[{n:02d}] {name} ...", flush=True)
        if kind == "fresh":
            # A new conversation, as if you came back the next morning. Only what
            # the agent saved to itself carries over.
            a.messages, a.summary = [], ""
            a._active_skills.clear()
            a._hidden, a._picked = set(), None
            out = a.run(text)
        elif kind == "task":
            out = a.run(text)
        elif kind == "feedback":
            out = a.feedback(text)
        else:
            out = a.review()
        a.save(str(STATE))
        a._refresh()
        snapshot(a, f"{n:02d}-{name}")
        inv1 = inventory(a)
        rec = {"n": n, "name": name, "kind": kind, "books_through": cutoff, "prompt": text,
               "answer": out["output"], "tool_calls": [c["tool"] for c in out["calls"]],
               "model_calls": a.model_calls - k0, "cost_usd": round(a.cost_usd - c0, 4),
               "seconds": round(time.perf_counter() - t0, 1), "success": out.get("success", True),
               "first_request_tokens": sizes[0], "largest_request_tokens": max(sizes),
               "skills_read": [c["args"].get("name") for c in out["calls"]
                               if c["tool"] == "read_skill"],
               "picked": a._picked,
               "changed": changes(inv0, inv1, p0, a.prompts, m0, a.manifest, s0, a.skills),
               "inventory": inv1}
        records = [r for r in records if r["n"] != n] + [rec]
        steps_path.write_text(json.dumps(records, indent=2))
        with open(RESULTS / "transcript.md", "a") as f:
            f.write(f"\n## {n:02d} · {name}\n\n*{kind} · books through {cutoff} · "
                    f"{rec['model_calls']} model calls · ${rec['cost_usd']:.2f} · {rec['seconds']}s*\n\n")
            if text:
                f.write("**Prompt**\n\n> " + text.replace("\n", "\n> ") + "\n\n")
            f.write("**Answer**\n\n" + out["output"].strip() + "\n\n")
            if rec["changed"]:
                f.write("**What changed in the agent**\n\n```json\n" + json.dumps(rec["changed"], indent=2)
                        + "\n```\n")
        print(f"     {rec['model_calls']} calls · ${rec['cost_usd']:.2f} · {rec['seconds']}s · "
              f"changed: {rec['changed'] or 'nothing'}", flush=True)

    keep("end")
    print(f"done · ${a.cost_usd:.2f} this run")


if __name__ == "__main__":
    main()
