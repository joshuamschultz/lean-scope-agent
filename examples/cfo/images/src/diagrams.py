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
         "review": ("review", "looks back,\nprunes"), "july-report": ("July report", "new month"),
         "bracken-question": ("Bracken", "what-if"), "august-report": ("August report", "new month"),
         "august-fresh-session": ("Aug, new chat", "only what\nit saved")}


def walkthrough():
    """Hop row: the eleven steps, coloured by kind, with what each one cost."""
    d = Diagram(1360, 250, aria="Twelve steps left to right. Azure boxes are tasks, orange boxes are corrections "
                "given with !fb, the purple box is a maintenance review, the teal box is a task in a fresh "
                "conversation. Under each box, its model calls and cost.")
    d.note(680, 22, "THE WALKTHROUGH, IN ORDER", role="grey", anchor="middle", size=12)
    x, bw, gapw = 14, 96, 15
    boxes = []
    for s in STEPS:
        title, sub = SHORT[s["name"]]
        b = d.box(x, 40, bw, 118, title, sub.split("\n"), role=ROLE[s["kind"]], tint=True, center=True,
                  sub_size=10.5, title_size=11.5, dashed=s["kind"] == "review")
        d.step(s["n"], P(x + 15, 56), r=10, fill="#002550")
        d.note(x + bw / 2, 180, f"{s['model_calls']} calls", role="grey", anchor="middle", size=10.5)
        d.note(x + bw / 2, 196, f"${s['cost_usd']:.2f}", role="grey", anchor="middle", size=10.5)
        if s["name"] == "june-report":
            d.note(x + bw / 2, 214, "+ auto review", role="purple", anchor="middle", size=10.5, italic=True)
        boxes.append(b)
        x += bw + gapw
    for a, b in zip(boxes, boxes[1:]):
        d.arrow(a.right, b.left, role="grey")
    return d.figure("walkthrough", "Azure is a task. Orange is a correction given with !fb: the agent must change "
                    "the part that caused the mistake. Purple is the maintenance review, dashed because it runs only "
                    "sometimes. Teal is a task in a fresh conversation, which has only the saved agent to draw on. "
                    "Under each box: model round trips and cost. Step 6 includes a review that two corrections set off.")


def landed():
    """Where each correction ended up: the part of the agent that changed."""
    d = Diagram(960, 420, aria="Three corrections on the left in orange. Each arrow ends on the tools and skills it "
                "produced or rewrote, in teal.")
    d.header(60, 26, "WHAT YOU SAID", "three corrections", role="orange")
    d.header(560, 26, "WHERE IT LANDED", "parts of the agent", role="teal")
    f1 = d.box(60, 78, 340, 68, "!fb company rules", ["intercompany out · freight in COGS", "flag only >5% and >$10k"],
               role="orange", tint=True)
    f2 = d.box(60, 228, 340, 68, "!fb DSO", ["trailing 90 days, no intercompany", "Corvid Logistics on its own line"],
               role="orange", tint=True)
    f3 = d.box(60, 346, 340, 56, "!fb report format", "decisions first · one page", role="orange", tint=True)
    t1 = d.box(558, 40, 342, 62, "budget_vs_actual", ["new tool · 261 lines"], role="teal", tint=True, tag="TOOL")
    s1 = d.box(558, 116, 342, 62, "budget-vs-actual", ["rewritten · the three rules"], role="teal", tint=True,
               tag="SKILL")
    t2 = d.box(558, 192, 342, 62, "cash_ar_ap_position", ["new tool · 256 lines"], role="teal", tint=True, tag="TOOL")
    s2 = d.box(558, 268, 342, 62, "dso-analysis", ["and customer-concentration, rewritten"], role="teal",
               tint=True, tag="SKILL")
    s3 = d.box(558, 346, 342, 56, "month-end-report", "rewritten · section order and length", role="teal",
               tint=True, tag="SKILL")
    d.curve(f1.at("right", 0.3), t1.left, role="grey", label="grow_tool", label_pos=P(478, 74))
    d.curve(f1.at("right", 0.7), s1.left, role="grey", label="grow_skill", label_pos=P(478, 152))
    d.curve(f2.at("right", 0.3), t2.left, role="grey", label="grow_tool", label_pos=P(478, 226))
    d.curve(f2.at("right", 0.7), s2.left, role="grey", label="grow_skill", label_pos=P(478, 302))
    d.arrow(f3.right, s3.left, role="grey", label="grow_skill")
    return d.figure("landed", "Orange is a correction you gave. Teal is a part of the agent that is new or "
                    "rewritten because of it. Grey arrows name the lever the agent pulled.")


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
    st = d.box(558, 260, 342, 78, "agent_state.json", ["prompts · methods · history", "tools and skills are files beside it"],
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
