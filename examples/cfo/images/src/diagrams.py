#!/usr/bin/env python3
"""CFO example diagrams, BlackArc style. Numbers come from results/steps.json.

    .venv/bin/python examples/cfo/images/src/diagrams.py
    python3 <blackarc-diagram>/scripts/render.py examples/cfo/images/src/diagrams.html examples/cfo/images/ --check --no-caption
"""
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EXAMPLE = HERE.parents[1]
SKILL = os.environ.get(
    "BLACKARC_DIAGRAM",
    str(pathlib.Path.home() / "Projects/schultz-marketplace/blackarc/design/skills/blackarc-diagram"))
sys.path.insert(0, str(pathlib.Path(SKILL) / "scripts"))
from diagram import Diagram, P, page  # noqa: E402

STEPS = json.loads((EXAMPLE / "results" / "steps.json").read_text())
ROLE = {"task": "azure", "feedback": "orange", "review": "purple", "fresh": "teal"}
SHORT = {"first-look": ("First look", "H1 vs last year"), "june-variance": ("June variance", "budget vs actual"),
         "fb-company-rules": ("!fb rules", "interco, freight,\n5% and $10k"),
         "june-working-capital": ("Cash + AR", "end of June"), "fb-dso": ("!fb DSO", "90-day, Corvid\non its own"),
         "june-report": ("June report", "first try"), "fb-report-format": ("!fb format", "decisions first,\none page"),
         "april-commission": ("April comm.", "rule given\nonce"), "may-commission": ("May comm.", "one line ask"),
         "june-letter": ("June letter", "style given\nonce"), "june-commission": ("June comm.", "one line ask"),
         "july-commission": ("July comm.", "one line ask"), "july-letter": ("July letter", "one line ask"),
         "august-fresh-commission": ("Aug comm.", "new chat"), "august-fresh-letter": ("Aug letter", "new chat"),
         "review": ("review", "I asked\nfor it"), "july-report": ("July report", "new month"),
         "bracken-question": ("Bracken", "what-if"), "august-report": ("August report", "new month"),
         "august-fresh-session": ("Aug, new chat", "only what\nit saved")}


def walkthrough():
    """Two rows of ten: every step, coloured by kind, with what each one cost."""
    d = Diagram(1360, 470, aria="Twenty steps in two rows. Azure boxes are tasks, orange boxes are corrections "
                "given with !fb, the purple box is a maintenance review, teal boxes are tasks in a new "
                "conversation. Under each box, its model calls and cost.")
    d.note(680, 22, "THE WALKTHROUGH, IN ORDER", role="grey", anchor="middle", size=12)
    bw, gapw = 116, 18
    boxes = []
    for i, s in enumerate(STEPS):
        x, y = 20 + (i % 10) * (bw + gapw), 40 + (i // 10) * 215
        title, sub = SHORT[s["name"]]
        boxes.append(d.box(x, y, bw, 112, title, sub.split("\n"), role=ROLE[s["kind"]], tint=True, center=True,
                           sub_size=11, title_size=12, dashed=s["kind"] == "review"))
        d.step(s["n"], P(x + 15, y + 16), r=10, fill="#002550")
        d.note(x + bw / 2, y + 134, f"{s['model_calls']} calls · ${s['cost_usd']:.2f}", role="grey",
               anchor="middle", size=11)
        if s["name"] in ("june-report", "august-report"):
            d.note(x + bw / 2, y + 152, "+ its own review", role="purple", anchor="middle", size=11, italic=True)
    for i, (a, b) in enumerate(zip(boxes, boxes[1:])):
        if i != 9:
            d.arrow(a.right, b.left, role="grey")
    return d.figure("walkthrough", "Azure is a task. Orange is a correction given with !fb. Purple is a review I "
                    "asked for. Teal is a task in a new conversation. Steps 6 and 17 include a review the agent "
                    "started by itself.")


def landed():
    """What each correction, job and review left behind."""
    d = Diagram(960, 640, aria="Six causes on the left: two corrections, a format correction, a commission rule and "
                "two kinds of review. Each arrow ends on what the agent saved, in teal.")
    d.header(60, 26, "WHAT HAPPENED", "", role="orange")
    d.header(560, 26, "WHAT IT SAVED", "without being told how", role="teal")
    rows = [
        ("!fb company rules", "intercompany, freight, 5% and $10k", "orange", "fernhill_budget_vs_actual",
         "new tool · 306 lines", "TOOL", "grow_tool"),
        ("!fb DSO", "90 days, Corvid on its own line", "orange", "fernhill_cash_ar_ap_position",
         "new tool · 405 lines", "TOOL", "grow_tool"),
        ("!fb report format", "decisions first · one page", "orange", "month-end-report",
         "rewritten · section order", "SKILL", "grow_skill"),
        ("April commission", "the rule, given once", "azure", "fernhill_sales_commission",
         "new tool · 176 lines", "TOOL", "grow_tool"),
        ("Review, step 12", "it had written one overdue letter", "purple", "overdue-collection-letter",
         "new skill · the letter style", "SKILL", "grow_skill"),
        ("Review, step 17", "it had sized one price rise by hand", "purple", "fernhill_vendor_price_check",
         "new tool · 184 lines", "TOOL", "grow_tool"),
    ]
    for i, (why, detail, role, name, note, tag, lever) in enumerate(rows):
        y = 48 + i * 97
        a = d.box(60, y, 340, 68, why, [detail], role=role, tint=True)
        b = d.box(558, y, 342, 68, name, [note], role="teal", tint=True, tag=tag)
        d.arrow(a.right, b.left, role="grey", label=lever)
    return d.figure("landed", "Orange is a correction, blue a task, purple a review. Teal is what the agent saved. "
                    "Grey arrows name the lever it pulled.")


def setup():
    """Two planes: the books feed on the left, the agent and what it keeps on the right."""
    d = Diagram(960, 470, aria="On the left, an azure path: company_data, the runner cutting the books to a month-end, "
                "the agent workspace, the agent. On the right, teal boxes for agent_state.json and the recorded "
                "results, and an orange box for your corrections.")
    d.header(60, 26, "THE BOOKS", "one month at a time", role="azure")
    d.header(560, 136, "WHAT LASTS", "and who corrects it", role="teal")
    src = d.box(60, 40, 340, 62, "company_data/", "7 CSVs · Jan 2025 to Aug 2026 · fictional")
    cut = d.box(60, 150, 340, 62, "run_walkthrough.py", "cuts the books at each month-end", role="azure",
                emph=True, tag="RUNNER")
    ws = d.box(60, 260, 340, 62, "agent_workspace/company_data/", "what the agent can see today", role="azure")
    ag = d.box(60, 370, 340, 62, "CFO agent", "bash · 50 skills · grown tools", role="azure", emph=True, tint=True)
    d.arrow(src.bottom, cut.top, label="all months")
    d.arrow(cut.bottom, ws.top, label="through June, July, Aug")
    d.arrow(ws.bottom, ag.top, label="reads with bash")
    for i, b in enumerate([src, cut, ws, ag], 1):
        d.step(i, b)
    st = d.box(558, 260, 342, 78, "agent_state.json", ["prompts · methods · history", "tools, skills, memory.md beside it"],
               role="teal", tint=True, tag="STATE")
    d.box(558, 150, 342, 78, "results/", ["snapshots/ after every step", "steps.json · transcript.md"],
               role="teal", tint=True, tag="RECORD")
    fb = d.box(558, 370, 342, 62, "You", "!fb corrections · company rules", role="orange")
    d.curve(st.left, ag.at("right", 0.3), role="teal", label="loads + saves", label_pos=P(478, 326))
    d.curve(fb.left, ag.at("right", 0.7), role="orange", label="ground truth", label_pos=P(478, 446))
    d.curve(P(729, 260), P(729, 228), role="teal", vertical=True)
    d.note(740, 248, "copied each step", role="teal", size=11)
    return d.figure("setup", "Solid azure is the books on their way to the agent: the runner hands over one closed "
                    "month at a time, so July data does not exist until July closes. Orange is you: corrections "
                    "the agent must fix at their source. Teal is what lasts: the live agent file, and a copy of "
                    "it after every step in results/snapshots/.")


if __name__ == "__main__":
    (HERE / "diagrams.html").write_text(page([setup(), walkthrough(), landed()], "CFO example diagrams"))
    print("wrote diagrams.html")
