<p align="center">
  <img src="assets/header.jpg" alt="Lean Scope Agent: an agent that builds its own tools and skills, and loads only the ones each task needs" width="100%">
</p>

# Lean Scope Agent

An agent that builds its own tools and skills, and shows the model only the ones your task needs.

**See it work:** [examples/cfo](examples/cfo/) is a full recorded run. A new agent starts with 50 finance skills and a fictional manufacturer's books. It takes three corrections, writes five tools and a new skill, and remembers what it learned in a new conversation. Told a sales commission rule once, it got five months right to the cent. You can open the agent [before](examples/cfo/start/) and [after](examples/cfo/end/).

## Why it matters

An agent gets more useful as you teach it more. It also gets slower to read and more expensive, because most agents show the model their whole list of tools and skills on every request. Two hundred skills means two hundred descriptions, even if you asked what 15% of 240 is.

This one asks a small, cheap model to pick first, so the library can grow without the request growing with it:

<p align="center">
  <img src="docs/images/request-size.png" alt="Line chart of tokens in the first request: 5,288 at 40 skills, 5,338 at 100, 5,320 at 160 and 5,399 at 234" width="100%">
</p>

And it keeps learning. Correct it once and the fix is saved, as a tool or a skill it wrote itself.

## What it does

- Writes its own tools as Python files, and its own skills as folders with a `SKILL.md`.
- Picks which of them the model sees, using [Jev](https://docs.typesafe.ai), a small decision model.
- Looks ahead. The first pick of a session also loads what you are likely to ask for next.
- Learns from corrections. `!fb` fixes the cause of a wrong answer and keeps the fix.
- Reviews its own work every five tasks, and builds the tool it wishes it had.
- Splits off specialists, each with its own tools, skills and instructions.

There is no agent framework underneath. It is one Python class, `SelfBuildingAgent`, and everything it learns is a file you can open and edit.

## Quick start

You need Python 3.11 or newer.

```bash
git clone https://github.com/joshuamschultz/lean-scope-agent
cd lean-scope-agent
./setup.sh
```

Put an Anthropic key in `.env`. Add `TYPESAFE_API_KEY` too if you want Jev to pick (without it, a plain word match does the job). Then:

```bash
python3 agent.py
```

## Screenshots

<p align="center">
  <img src="docs/images/session.png" alt="A terminal session. The agent is asked for a reorder point; Jev picks 3 of 40 skills, the agent reads one and answers 148 units. A second question picks 1 of 40 and answers $46.90 per unit." width="100%">
</p>

*A recorded session with 40 skills in the library. The `picked` line is Jev choosing, and the `read a note` line is the agent opening the skill it needs.*

## How it works

<p align="center">
  <img src="docs/images/how-it-works.png" alt="One task: your task, Jev picks, main model, answer. Beside it: the tools and skills as files that Jev reads, learning that writes new files, and find_tools for what Jev missed." width="100%">
</p>

*Blue is one task: Jev picks the tools and skills it needs, and the main model works with only those. Teal is the library, every tool and skill as a file. Purple is learning, which writes new files to the library. Orange is `find_tools`, a search the model runs when Jev missed something. A dashed box happens only sometimes.*

### Picking

1. With 20 tools and skills or fewer, the agent loads them all. Past that, Jev picks before each task.
2. Jev answers one yes or no question per tool and skill. It reads your request, the recent conversation, and every earlier request in the session.
3. On the first task of a session it answers a second question: might this person ask for it next?
4. The tool list then stays the same for the whole session. A later task can add a tool. Nothing is taken away until you type `new`.
5. The skills picked for a task are listed with that task's message.

Built-in tools such as `grow_tool`, `grow_skill` and `assign_method` are always loaded and are never put to Jev. Specialists stay listed too, and each one picks from its own set.

Step 4 is there because my first design got it wrong. It rebuilt the lists for every task, and since those lists sit ahead of the conversation, the provider charged full price to read the whole chat again each time. With a fixed list, a long chat costs about half as much per task.

If Jev misses something, the agent can search the rest with `find_tools`. If Jev is down, the word match picks. Every pick is saved in the history, so a review can spot a description that misled it and rewrite it.

### The object

<p align="center">
  <img src="docs/images/object.png" alt="One turn: task, act(), model, lever, answer. Beside it: the agent's files, the levers that write it, and the maintenance review." width="100%">
</p>

*Blue is one turn. Orange is the set of built-in tools that change the agent itself. Teal is the agent on disk. Purple is the review.*

Each built-in tool is one file in `tools/`. The ones that matter most:

| Tool | What it changes |
|---|---|
| `bash` | Nothing by itself. It runs whatever the task needs, in the workspace |
| `grow_tool` | Saves working code as a tool. The same name replaces the old one |
| `grow_skill` | Saves know-how as a skill |
| `assign_method` | Rewrites one of the agent's own methods while it runs |
| `update_prompt`, `update_identity` | Rewrites how it thinks |
| `create_specialist`, `call_specialist` | Moves a group of tools and skills into a named helper |
| `forget_tool`, `forget_skill` | Removes what no longer earns its place |
| `find_tools` | Searches what was not picked |

### Project map

```text
agent.py          the class, the loop and the terminal
picker.py         asks Jev what a task needs
registry.py       reads and writes tools and skills as files
settings.py       every limit and threshold
llm.py            the one file that knows about model providers
tools/            built-in tools
examples/cfo/     a finance assistant with 50 skills, recorded step by step
benchmark/        40 skills, 24 tasks, the runner and every result
```

### What it learns, on disk

```text
agent_state.json            prompts, specialists, rewritten methods, recent history
agent_workspace/
├── tools/                  grown tools, one Python file each
│   └── builtin/            the agent's rewrites of built-in tools
├── skills/                 one folder per skill
├── memory.md               facts about your world, shown at the start of every conversation
├── memory.data             records its grown tools keep
├── traces.jsonl            full history
├── .secrets.json           named secrets, readable only by you
└── team/                   specialist workspaces
```

All of it stays out of git. Files are read again before every model step, so you can edit one by hand and the change is live on the next step.

A **tool** is a function with the same name as its file. The first docstring is what the model and Jev read:

```python
"""Compute percentage change between two values."""

def percent_change(self, old: float, new: float) -> float:
    return (new - old) / old * 100
```

`self` gives it the shared memory (`self._raw_read()`), secrets (`self._secret("NAME")`) and every other grown tool. If a file will not load, the others keep working and the agent is told which one to fix.

A **skill** is a folder. Only `SKILL.md` is required, and it can carry reference files and its own `tools/`:

```markdown
---
name: pricing
description: "Use when preparing a customer price."
---

Confirm quantity and deadline. Always include lead time.
```

Write the description with care. It is all Jev sees.

### Learning

Type `!fb` when an answer is wrong:

```text
!fb use the existing supplier lookup before saying no supplier exists
```

The agent has to repair the cause, whether that is a tool, a skill, a prompt or a fact in `memory.md`.

A review also runs after every five tasks, or sooner after two corrections. It reads back over the last 50 tasks in full, with the skills it opened and what is in memory. It looks for work it keeps doing by hand, skills it missed and tools nobody uses, then changes itself. It has 24 steps and is told how many are left. If it runs out, it is recorded as failed.

In the [CFO example](examples/cfo/) the agent wrote one overdue letter in a house style it was told once. The next review saved that style as a skill, and the later letters followed it.

`memory.md` is a plain text file. The agent edits it with `bash`, and you can edit it too.

## Options and commands

```text
--provider NAME     model provider (default: anthropic)
--model ID          model id (default: the provider's own default)
--picker NAME       who picks: auto, jev, words, off (default: auto; off loads everything)
--allow-network     tell the agent it may use the network
--allow-spawn       let the agent start one-off sub-agents
--no-questions      never stop to ask you
--quiet             hide the live activity lines
--state PATH        where the agent's state lives
--workspace PATH    where its tools, skills and memory live
```

Inside a session:

```text
!fb TEXT            correct the last answer and repair its cause
!secret NAME        store a secret without putting it in the chat
!secrets            list secret names
review              run a review now
new                 start a new conversation; the next pick starts over
tools, skills       list what it has grown
skill NAME          read one skill
team                list specialists
identity            show the current system prompt
raw, history, cost  show memory, recent tasks, money spent
exit                save and leave
```

## Privacy and safety

- Whatever enters the model's context goes to your model provider. With a TypeSafe key and more than 20 tools and skills, your requests, recent conversation, and tool and skill descriptions also go to TypeSafe.
- Stored secrets are removed from tool output, history and what Jev gets. Do not type a secret into the chat. Use `!secret`.
- The shell and the grown tools run as you, on your machine, with a time limit. That is not a sandbox. A review has been seen searching the whole disk for a file. Use a throwaway container if there is anything on the machine you would not hand over.
- `--allow-network` is an instruction to the model. It is not a firewall.
- Grown tools are checked for shape, not proven right.
- One person, one machine. Two sessions cannot share a state file.

## Development

```bash
uv pip install --python .venv/bin/python '.[dev]'
.venv/bin/ruff check agent.py llm.py picker.py registry.py settings.py tools tests benchmark
.venv/bin/mypy agent.py llm.py picker.py registry.py settings.py tools
.venv/bin/python -m pytest
```

The tests use a fake model and cost nothing.

## Compared with Lean Adapt Agent

[Lean Adapt Agent](https://github.com/joshuamschultz/lean-adapt-agent) is the version before this one. It keeps its tools and skills in one JSON file and lists all of them on every request. Its state moves into files the first time you load it here, with a backup beside it as `agent_state.json.before-files.bak`.

I ran both on the same skills and the same tasks. Both ran on Claude Sonnet 5 with the same 40 skills for a fictional parts business. There are 24 short tasks: 20 need one skill, and 4 need none. Each skill holds a house rule (duty on price only, 2.5% handling), so a guess comes out wrong. Each task ran three times on its own, and three times inside a 12-task chat.

<p align="center">
  <img src="docs/images/benchmark.png" alt="Four bar charts comparing the two agents on first request tokens, total input tokens, cost and seconds, for fresh tasks and long chats" width="100%">
</p>

| Measure, per task | Fresh task: v2 | v3 | Change | Long chat: v2 | v3 | Change |
|---|---:|---:|---:|---:|---:|---:|
| Tokens in the first request | 6,357 | 5,223 | -18% | 8,465 | 7,695 | -9% |
| Input tokens, whole task | 11,943 | 10,363 | -13% | 15,736 | 14,348 | -9% |
| Cost, Jev included | $0.0296 | $0.0255 | -14% | $0.0106 | $0.0101 | -4% |
| Seconds | 2.78 | 2.95 | no clear change | 2.34 | 2.35 | no clear change |
| Right answers | 72 of 72 | 72 of 72 | same | 72 of 72 | 72 of 72 | same |
| Opened the right skill | 72 of 72 | 72 of 72 | same | 72 of 72 | 72 of 72 | same |

Jev picked the right skill all 120 times one was needed. A pick took about 0.17 seconds and cost $0.0002.

At 40 skills the savings are modest. They grow with the library:

| Skills in the library | Lean Adapt Agent, first request | Lean Scope Agent, first request | Cost per task |
|---:|---:|---:|---:|
| 40 | 6,356 tokens | 5,288 tokens | 15% lower |
| 100 | 8,198 tokens | 5,338 tokens | 31% lower |
| 160 | 10,128 tokens | 5,320 tokens | 42% lower |
| 234 | 12,478 tokens | 5,399 tokens | 50% lower |

<p align="center">
  <img src="docs/images/benchmark-growth.png" alt="Line chart of first request tokens at 40, 100, 160 and 234 skills. Lean Adapt Agent rises from 6,356 to 12,478. Lean Scope Agent stays near 5,300." width="100%">
</p>

What this does not show:

- The tasks are short and each one fits one skill. Vague requests are harder to pick for.
- It is not faster. The time saved on reading goes to the pick.
- The larger libraries add skills from a [public list](https://github.com/typesafe-ai/typesafe-public-examples), with six tasks at each size.
- Looking ahead is a guess. On eight new opening requests it found 17 of the 25 follow-on skills I had marked by hand.
- Neither agent learned anything here. Reviews were off, and nothing was built. For that, see [examples/cfo](examples/cfo/).

Every run is in [benchmark/results](benchmark/results/), and the skills are in [benchmark/skills](benchmark/skills/). To repeat it (about $7 in model calls, and it needs both keys):

```bash
python3 benchmark/run.py prepare ~/simple-agent-benchmark
python3 benchmark/run.py run ~/simple-agent-benchmark
python3 benchmark/run.py scale ~/simple-agent-benchmark
python3 benchmark/summary.py
```

## License

MIT. See [LICENSE](LICENSE). Take it apart.
