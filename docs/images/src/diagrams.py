#!/usr/bin/env python3
"""README diagrams, BlackArc style. Edit this file, not the PNGs.

    python3 docs/images/src/diagrams.py
    python3 <blackarc-diagram>/scripts/render.py docs/images/src/diagrams.html docs/images/ --check --no-caption

Needs the blackarc-diagram skill's scripts/ on BLACKARC_DIAGRAM or the default path below.
"""
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = os.environ.get(
    "BLACKARC_DIAGRAM",
    str(pathlib.Path.home() / "Projects/schultz-marketplace/blackarc/design/skills/blackarc-diagram"))
sys.path.insert(0, str(pathlib.Path(SKILL) / "scripts"))
from diagram import Diagram, P, page  # noqa: E402


def the_object():
    """Two planes: one turn on the left, the stored definition and its upkeep on the right."""
    d = Diagram(960, 640, aria="One turn of Lean Scope Agent. On the left, an azure request path: your task, "
                "act() assembling the prompt and tool list from the current state, the model choosing a lever, "
                "the lever running, then the answer and a save. On the right, an orange container of "
                "self-modification levers, a teal box for the agent's files, and a purple maintenance box.")
    d.header(60, 26, "ONE TURN", "per task", role="azure")
    d.header(560, 26, "THE AGENT ITSELF", "its files + its levers", role="teal")

    you = d.box(60, 40, 340, 56, "You", "a task at the > prompt, or !fb <correction>")
    act = d.box(60, 148, 340, 62, "SelfBuildingAgent.act()",
                "system prompt + tool list, rebuilt from files", role="azure", emph=True, tag="HARNESS")
    model = d.box(60, 262, 340, 62, "Model", "answers, or picks one lever", role="azure", emph=True, tag="PROVIDER")
    lever = d.box(60, 376, 340, 62, "Lever runs", "bash · a grown tool · a specialist", role="azure")
    out = d.box(60, 490, 340, 56, "Answer + meter", "context, cost, time · state saved", role="azure", tint=True)
    d.arrow(you.bottom, act.top, label="task")
    d.arrow(act.bottom, model.top, label="messages + tools")
    d.arrow(model.bottom, lever.top, label="tool call")
    d.arrow(lever.bottom, out.top, label="final reply")
    d.loop(lever)
    d.note(432, 458, "up to 24 rounds", role="azure", anchor="middle", size=11)
    for i, b in enumerate([you, act, model, lever, out], 1):
        d.step(i, b)

    st = d.box(558, 40, 342, 98, "The agent on disk", ["tools/<name>.py", "skills/<name>/SKILL.md",
                                                       "agent_state.json: prompts, team, history"],
               role="teal", tint=True, tag="FILES")
    d.container(558, 196, 342, 236, "Levers", "the object edits itself", role="orange")
    d.box(578, 254, 304, 50, "grow_tool · grow_skill", "save what worked")
    d.box(578, 310, 304, 50, "assign_method", "rewrite run, act, review, live")
    d.box(578, 366, 304, 50, "update_prompt · create_specialist", "change how it thinks, who does what")
    rv = d.box(558, 470, 342, 62, "Maintenance review", "every 5 tasks, or after 2 corrections",
               role="purple", dashed=True)

    d.curve(st.left, act.at("right", 0.5), role="teal", label="loads each turn", label_pos=P(476, 120))
    d.curve(P(558, 400), lever.at("right", 0.12), role="orange", label="lever call", label_pos=P(478, 372))
    d.curve(P(820, 196), P(820, 138), role="orange", vertical=True)
    d.note(830, 172, "writes", role="orange", size=11.5)
    d.curve(rv.left, out.at("right", 0.3), role="purple", label="reads traces,\nmakes fixes",
            label_pos=P(480, 532))
    d.strip(30, 590, 900, 30, "agent.py + llm.py on Python 3.11, the ground under every box above")
    return d.figure("object", "Solid azure is one turn: your task goes in, the model picks a lever, the lever runs, "
                    "and the answer comes back. Orange is the set of levers that change the agent itself. Teal is the "
                    "agent on disk: tool files, skill folders, and agent_state.json. Purple is the "
                    "maintenance review, which runs off the request path. A dashed box happens only sometimes.")


def how_it_works():
    """Two planes: one task on the left; the library, the fallback search and learning on the right."""
    d = Diagram(960, 530, aria="How Lean Scope Agent handles one task. On the left, an azure request path: your "
                "task, Jev picking the tools and skills it needs, the main model working with only those, then "
                "the answer. On the right, a teal library of tools and skills as files that Jev reads, a purple "
                "learning box that writes new files to it, and an orange find_tools search the model uses when "
                "something is missing.")
    d.header(60, 26, "ONE TASK", "per request", role="azure")
    d.header(558, 26, "THE LIBRARY", "tools and skills as files", role="teal")

    you = d.box(60, 40, 340, 56, "Your task", "a request at the > prompt")
    jev = d.box(60, 148, 340, 76, "Jev picks", ["one yes or no per tool and skill", "first task: asked for next?"],
                role="azure", emph=True, tag="PICKER")
    model = d.box(60, 276, 340, 62, "Main model", "sees only what Jev picked", role="azure", emph=True,
                  tag="MODEL")
    ans = d.box(60, 390, 340, 56, "Answer", "the picked list stays for the session", role="azure", tint=True)
    d.arrow(you.bottom, jev.top, label="request + recent chat")
    d.arrow(jev.bottom, model.top, label="every yes")
    d.arrow(model.bottom, ans.top, label="reply")
    for i, b in enumerate([you, jev, model, ans], 1):
        d.step(i, b)

    lib = d.box(558, 40, 342, 98, "Tools and skills", ["tools/<name>.py", "skills/<name>/SKILL.md",
                                                       "a description is all Jev reads"],
                role="teal", tint=True, tag="FILES")
    learn = d.box(558, 196, 342, 74, "Learning", ["grow_tool · grow_skill · !fb", "review every 5 tasks"],
                  role="purple", dashed=True)
    find = d.box(558, 330, 342, 62, "find_tools", "searches what Jev did not pick", role="orange", dashed=True)

    d.curve(lib.left, jev.at("right", 0.35), role="teal", label="every description", label_pos=P(478, 118))
    d.curve(model.at("right", 0.25), learn.left, role="purple", label="what it learned", label_pos=P(478, 250))
    d.curve(learn.top, lib.bottom, role="purple", vertical=True)
    d.note(740, 172, "new file", role="purple", size=11.5)
    d.curve(find.left, model.at("right", 0.8), role="orange", label="tools it missed", label_pos=P(478, 372))
    d.strip(30, 476, 900, 30, "agent.py · picker.py · registry.py on Python 3.11, the ground under every box above")
    return d.figure("how-it-works", "Solid azure is one task: your request goes in, Jev picks the tools and skills "
                    "it needs, the main model works with only those, and the answer comes back. Teal is the "
                    "library, every tool and skill as a file. Purple is learning, which writes new files to the "
                    "library. Orange is find_tools, a search the model runs when Jev missed something. A dashed "
                    "box happens only sometimes.")


def gap_to_tool():
    """Hop row: how a gap becomes a permanent tool."""
    d = Diagram(1000, 210, aria="Eight numbered hops from a task to a saved tool. Azure for the turn, orange for "
                "the validation gate, teal for the saved state.")
    d.note(500, 22, "ONE GAP, ONE NEW TOOL", role="grey", anchor="middle", size=12)
    hops = [("Task", "needs something\nit cannot do", "azure", {}),
            ("Model", "sees the gap", "azure", {}),
            ("bash", "builds and runs\na script", "azure", {}),
            ("grow_tool", "drafts one\nPython method", "azure", {"emph": True}),
            ("Validate", "one function,\nself first", "orange", {}),
            ("Bind", "method on\nthe object", "azure", {}),
            ("Save", "a file in\ntools/", "teal", {}),
            ("Next turn", "calls it like\nany tool", "azure", {})]
    x, bw, gapw = 20, 104, 18
    boxes = []
    for i, (t, sub, role, kw) in enumerate(hops, 1):
        b = d.box(x, 40, bw, 116, t, sub.split("\n"), role=role, tint=True, center=True, sub_size=11.5,
                  title_size=13, **kw)
        d.step(i, P(x + 18, 58), r=11, fill="#002550")
        boxes.append(b)
        x += bw + gapw
    for a, b in zip(boxes, boxes[1:]):
        d.arrow(a.right, b.left, role="grey")
    d.note(boxes[4].cx, 180, "fails twice? stop and rethink", role="grey", anchor="middle", size=11, italic=True)
    return d.figure("gap-to-tool", "Numbered boxes trace one gap becoming a tool, left to right. Azure is the "
                    "running turn. Orange is the one gate: the draft must be exactly one top-level function whose "
                    "first argument is self. Teal is where the tool is kept. Same name replaces, so a repair never "
                    "forks a second tool.")


def boundary():
    """Boundary: what leaves your machine and what stays."""
    d = Diagram(1000, 360, aria="The model provider on the left. A dashed network line. Your machine on the "
                "right: the harness redacts secrets, the workspace holds data, and bash runs with your authority.")
    d.box(30, 80, 250, 200, "MODEL PROVIDER", "(sees what enters context)", role="azure", tint=True, upper=True,
          bullets=["your messages", "tool results", "files you point it at", "memory + prompts",
                   "review inventory"])
    d.gap(360, 32, 335, label="NETWORK")
    d.container(440, 30, 530, 315, role="grey", style="dashed", pill="YOUR MACHINE")
    h = d.box(468, 55, 474, 62, "HARNESS · AGENT.PY", "redacts stored secret values from output and traces",
              role="orange", tint=True, center=True, upper=True, title_size=12.5, sub_size=11)
    ws = d.box(468, 150, 474, 75, "AGENT_WORKSPACE/",
               ["tools/ · skills/ · memory.data · team/", ".secrets.json, mode 0600, never in git"],
               role="teal", tint=True, center=True, upper=True, title_size=13, sub_size=11)
    sh = d.box(468, 258, 474, 62, "BASH + GROWN TOOLS", "your OS authority · timeout · not a sandbox",
               role="azure", tint=True, center=True, upper=True, title_size=12.5, sub_size=11)
    d.arrow(P(440, 180), P(280, 180), role="grey")
    d.note(360, 170, "context out", anchor="middle", size=10)
    d.arrow(h.bottom, ws.top, role="grey")
    d.arrow(ws.bottom, sh.top, role="grey")
    return d.figure("boundary", "Azure marks where work runs: the provider's model on the left, your shell on the "
                    "right. Orange is the one gate, the harness, which strips known secret values before "
                    "anything is logged or sent. Teal is local storage. The dashed line is the network; only "
                    "what enters the model's context crosses it.")


if __name__ == "__main__":
    (HERE / "diagrams.html").write_text(page([how_it_works(), the_object(), gap_to_tool(), boundary()], "Lean Scope Agent diagrams"))
    print("wrote diagrams.html")
