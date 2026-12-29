"""Lean Adapt Agent against Lean Scope Agent: same model, same 40 skills, same tasks.

    python3 benchmark/run.py prepare DIR     clone both agents into DIR and give each the skills
    python3 benchmark/run.py run DIR         run every task on both (about $5 of model calls)
    python3 benchmark/run.py scale DIR       six tasks each at 40 to 234 skills (about $2)

Two ways of working, because they cost differently:
    fresh   every task starts a new conversation
    chat    twelve tasks in a row in one conversation, in a shuffled order

Every process works on its own copy of the agent. A line unique to each
conversation goes in front of what the provider caches, so no conversation gets a
discount for text another one sent. Self-review is off in both agents. Every
number comes from the provider's own usage report, not an estimate.
"""

from __future__ import annotations

import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
AGENTS = ("simple-agent-2", "simple-agent-3")
GITHUB = "https://github.com/joshuamschultz/{}.git"
REPEATS = 3
FRESH_PARTS = 2          # each repeat's fresh tasks are split over this many processes
CHAT_LENGTH = 12
SCALE = (40, 100, 160, 234)      # our 40 skills, then more from a public list of 194
SCALE_TASKS = ("landed", "reorder", "latefee", "partno", "incident", "percent")
PUBLIC_SKILLS = ("https://raw.githubusercontent.com/typesafe-ai/typesafe-public-examples/"
                 "pub-20261213-b20456/cookbooks/skill_suggestion/hermes_roster.json")
FORMAT = "\n\nEnd with one last line in the form ANSWER: <the answer only>."


def load_skills() -> dict[str, dict]:
    skills = {}
    for file in sorted((HERE / "skills").glob("*/SKILL.md")):
        _, head, body = file.read_text().split("---\n", 2)
        when = json.loads(re.search(r"^description: (.*)$", head, re.M).group(1))
        skills[file.parent.name] = {"when": when, "body": body.strip(), "uses": 0}
    return skills


def prepare(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name in AGENTS:
        home = folder / name
        subprocess.run(["git", "clone", "-q", GITHUB.format(name), str(home)], check=True)
        shutil.copy(HERE.parent / ".env", home / ".env")
        subprocess.run(["./setup.sh"], cwd=home, check=True, capture_output=True)
    state = folder / AGENTS[0] / "agent_state.json"          # version 2 keeps skills in JSON
    data = json.loads(state.read_text())
    data["skills"] = load_skills()
    state.write_text(json.dumps(data, indent=2))
    shutil.copytree(HERE / "skills", folder / AGENTS[1] / "agent_workspace/skills",
                    dirs_exist_ok=True)                      # version 3 keeps them as folders


def add_public_skills(copy: Path, size: int) -> None:
    """Grow one agent's library to `size`. Names and descriptions are real;
    the bodies are left out, because no task here needs them."""
    roster = json.loads(Path(os.environ["BENCH_ROSTER"]).read_text())[:size - 40]
    state = json.loads((copy / "state.json").read_text())
    for item in roster:
        when = item["description_full"]
        if "skills" in state:
            state["skills"].setdefault(item["name"], {"when": when, "body": "-", "uses": 0})
        folder = copy / "ws/skills" / item["name"]
        if "skills" not in state and not folder.exists():
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(
                f"---\nname: {item['name']}\ndescription: {json.dumps(when)}\n---\n\n-\n")
    (copy / "state.json").write_text(json.dumps(state))


def is_right(output: str, wanted: str) -> bool:
    lines = re.findall(r"ANSWER:\s*(.+)", output)
    if not lines:
        return False
    given = re.sub(r"[*`$,]", "", lines[-1]).strip().upper()
    try:
        number = float(wanted)
    except ValueError:
        if wanted == "DIRECTOR":
            return "DIRECTOR" in given
        return given.rstrip(".") == wanted
    found = re.findall(r"-?\d+(?:\.\d+)?", given)
    return bool(found) and abs(float(found[0]) - number) < 0.006


def worker(home: Path, mode: str, repeat: int, part: int) -> None:
    """One process: some tasks on one agent. Prints one JSON line per task."""
    sys.path.insert(0, str(home))
    import agent as module
    tasks = json.loads((HERE / "tasks.json").read_text())
    random.Random(repeat).shuffle(tasks)                     # same order for both agents
    if mode == "scale":                                      # here `repeat` is the library size
        tasks = [t for t in tasks if t["id"] in SCALE_TASKS]
    size = CHAT_LENGTH if mode == "chat" else len(tasks) // (FRESH_PARTS if mode == "fresh" else 1)
    tasks = tasks[part * size:(part + 1) * size]
    usage: list = []
    salt = ""

    def new_agent():
        nonlocal salt
        salt = uuid.uuid4().hex[:8]
        copy = Path(tempfile.mkdtemp(prefix="bench_"))
        shutil.copytree(home / "agent_workspace", copy / "ws")
        shutil.copy(home / "agent_state.json", copy / "state.json")
        if mode == "scale":
            add_public_skills(copy, repeat)
        fresh = module.SelfBuildingAgent(workspace=str(copy / "ws"))
        fresh.load(str(copy / "state.json"))
        fresh.tasks_since_maintenance = -10**6               # no self-review mid-test
        if hasattr(fresh, "picker"):
            from picker import Picker
            fresh.picker = Picker(os.environ["TYPESAFE_API_KEY"])
        model = fresh._client()._model
        send = model.invoke

        async def counted(messages, tools=None, **options):
            first = tools[0].model_copy(update={"description": f"{tools[0].description} [{salt}]"})
            reply = await send(messages, [first, *tools[1:]], **options)
            usage.append(reply.usage)
            return reply

        model.invoke = counted
        return fresh

    current = new_agent()
    for position, task in enumerate(tasks):
        if mode != "chat" and position:
            current = new_agent()
        usage.clear()
        spent, started = current.cost_usd, time.perf_counter()
        result = current.run(task["ask"] + FORMAT)
        seconds = time.perf_counter() - started
        sent = [u.input_tokens + (u.cache_read_tokens or 0) + (u.cache_write_tokens or 0)
                for u in usage]
        opened = [c["args"].get("name") for c in result["calls"] if c["tool"] == "read_skill"]
        picked = getattr(current, "_picked", None)
        print(json.dumps({
            "agent": home.name, "mode": mode, "repeat": repeat, "part": part,
            "position": position, "task": task["id"], "skill": task["skill"],
            "right": is_right(result["output"], task["answer"]),
            "answer": result["output"][-120:], "opened": opened,
            "calls": [c["tool"] for c in result["calls"]], "steps": len(usage),
            "first_window": sent[0], "tokens_in": sum(sent),
            "tokens_out": sum(u.output_tokens for u in usage),
            "cache_read": sum(u.cache_read_tokens or 0 for u in usage),
            "cache_write": sum(u.cache_write_tokens or 0 for u in usage),
            "seconds": round(seconds, 2), "cost_usd": round(current.cost_usd - spent, 6),
            "picked": picked}), flush=True)


def run(folder: Path, repeats: int = REPEATS) -> None:
    """Both agents at the same time and under the same load, so time compares fairly."""
    start(folder, "runs.jsonl", [(name, mode, repeat, part) for repeat in range(repeats)
                                 for mode in ("fresh", "chat") for part in range(2) for name in AGENTS])


def scale(folder: Path) -> None:
    roster = Path(tempfile.mkdtemp(prefix="bench_")) / "roster.json"
    urllib.request.urlretrieve(PUBLIC_SKILLS, roster)
    os.environ["BENCH_ROSTER"] = str(roster)
    start(folder, "scale.jsonl", [(name, "scale", size, 0) for size in SCALE for name in AGENTS])


def start(folder: Path, save_as: str, jobs: list[tuple]) -> None:
    results = HERE / "results"
    results.mkdir(exist_ok=True)
    lines: list[str] = []
    for i in range(0, len(jobs), 12):
        started = [(job, subprocess.Popen(
            [str(folder / job[0] / ".venv/bin/python"), __file__, "worker", str(folder / job[0]),
             *map(str, job[1:])], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
            for job in jobs[i:i + 12]]
        for job, process in started:
            out, err = process.communicate()
            lines += [line for line in out.splitlines() if line.startswith("{")]
            if process.returncode:
                print("FAILED", job, err[-600:], file=sys.stderr)
    (results / save_as).write_text("\n".join(lines) + "\n")
    print(f"{len(lines)} task runs saved")


if __name__ == "__main__":
    command, folder = sys.argv[1], Path(sys.argv[2]).expanduser().resolve()
    if command == "prepare":
        prepare(folder)
    elif command == "run":
        run(folder, int(sys.argv[3]) if len(sys.argv) > 3 else REPEATS)
    elif command == "scale":
        scale(folder)
    elif command == "worker":
        worker(folder, sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
