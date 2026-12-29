<p align="center">
  <img src="assets/header.jpg" alt="simple-agent: one Python object that builds and rewrites its own capabilities" width="100%">
</p>

# simple-agent

A proof of concept for two ideas:

1. An agent can be represented as one ordinary object.
2. That object can change what it is by building and rewriting its own capabilities.

The implementation deliberately avoids an agent framework. `SelfBuildingAgent` owns its
tools, skills, prompts, memory, specialists, conversation, and maintenance loop. Its tools are
Python files, its skills are folders, and the rest of its definition is one JSON file. It can
edit all of them while it works.

**See it work:** [examples/cfo](examples/cfo/) is a recorded run. A fresh agent learns a
fictional manufacturer's books, takes three corrections, writes its own tools, and gets a
month-end report down to two tool calls.

## Quickstart

Requires Python 3.11+.

```bash
git clone https://github.com/joshuamschultz/simple-agent-2
cd simple-agent-2
./setup.sh
```

Add one provider key to `.env`, then run:

```bash
python3 agent.py
```

The default provider is Anthropic. Select another provider with:

```bash
python3 agent.py --provider openai
```

Local providers supported by `arcllm`, such as Ollama, need no API key.

### Options

```text
--provider NAME     model provider (default: anthropic)
--model ID          model id (default: the provider's default model)
--allow-network     tell the agent it may use the network
--allow-spawn       let the agent start one-off sub-agents (max depth 2)
--picker NAME       who picks tools and skills per task: auto, jev, words, off (default: auto)
--no-questions      never stop to ask you; the agent decides by itself
--quiet             hide the live activity lines
--state PATH        prompts, team, history (default: agent_state.json next to agent.py)
--workspace PATH    tools, skills, memory (default: agent_workspace/ next to agent.py)
```

State and workspace are found next to `agent.py`, so you can run it from any folder.
Only one session can hold a state file at a time; a second one exits instead of racing it.

## The object

The core is `SelfBuildingAgent` in `agent.py`. The model-facing side stays small: one shell,
a short descriptive identity, and a meter. Everything else is a lever the model may pull. Each
lever is one file in `tools/`:

- `bash` is the one execution tool: the model builds whatever the task needs — scripts, files,
  installs, calls — in the workspace, with a timeout it sets.
- `grow_tool` saves what works: drafted, validated, and written to its own Python file.
  Same name replaces, so repairing beats forking.
- `assign_method` rewrites one of the object's own methods — the loop, the review, even the
  drafting behavior — live, saved with its state, and rebound on load. `agent.run = run`,
  the way any Python object takes a new function.
- `grow_skill` writes reusable judgment to a skill folder; `read_skill` loads it on demand,
  along with any tools in that folder.
- `find_tools` searches the tools and skills that were not loaded for this task.
- `forget_tool` and `forget_skill` remove what no longer earns its place.
- `read_tool`, `read_prompt`, and `read_method` show the current source before a rewrite.
- `update_prompt` and `update_identity` rewrite how the object thinks and acts.
- `create_specialist` moves a coherent capability subset into a persistent child view;
  `call_specialist` hands it work and `dissolve_specialist` folds it back.
- `spawn_agent` runs one task in a throwaway sub-agent (only with `--allow-spawn`). Anything
  it had to build to finish is kept.
- `ask_user` asks you a question, but only when a person is at the terminal.
- `survey` reads a large workspace source in bounded parts.
- `compact` and `status` are the model's context management: it drops old exchanges itself,
  with a note of what must survive, and reads its meter (context, cost, time) after every turn.

The model chooses when to use those levers. The Python harness validates, executes, stores,
and exposes the result on the next model step.

<p align="center">
  <img src="docs/images/object.png" alt="One turn: task, act(), model, lever, answer. Beside it: the agent's files, the levers that write it, and the maintenance review." width="100%">
</p>

*Solid blue is one turn: your task goes in, the model picks a lever, the lever runs, and the
answer comes back. Orange is the set of levers that change the agent itself. Teal is
the agent on disk: tool files, skill folders, and `agent_state.json`. Every turn is rebuilt from
them. Purple is the maintenance review, which runs off the request path. A dashed box happens only sometimes.*

## Where the agent is stored

<p align="center">
  <img src="docs/images/components.png" alt="Five parts the agent can edit: tools, skills, prompts, methods, specialists" width="520">
</p>

Tools and skills are files in the workspace. Everything else is in `agent_state.json`:

```json
{
  "prompts": {},
  "overrides": {},
  "skill_uses": {},
  "team": {},
  "since_review": 0,
  "corrections_since_review": 0,
  "traces": []
}
```

`overrides` holds rewritten methods of the object itself; `prompts` holds every prompt,
including its identity; `team` holds each specialist's identity, tools, and skills;
`skill_uses` counts how often each skill was read; `traces` is recent history.

There are no component versions or embedded historical revisions. Every file is written
atomically, so an interrupted write cannot leave half a tool or half a state.

A state file from an older version still has its tools and skills inside. The first load moves
them into files and keeps the old state beside it as `agent_state.json.before-files.bak`.

`defaults.json` is only the factory seed. On first setup it is copied to
`agent_state.json`. It is never merged over an existing agent, so pulling new source does not
replace prompts or capabilities the agent has already changed.

To start a genuinely new agent, move the current state and its workspace, then run setup again:

```bash
mkdir my-old-agent
mv agent_state.json agent_workspace my-old-agent/
./setup.sh
```

## Workspace

What the agent has learned stays out of git:

```text
agent_state.json            prompts, team, method rewrites, recent history
agent_workspace/
├── tools/                  grown tools, one Python file each
│   └── builtin/            the agent's rewrites of built-in tools
├── skills/                 one folder per skill
├── memory.data             shared user/domain memory
├── traces.jsonl            append-only task observations
├── .secrets.json           local named secrets, mode 0600
├── out_*.txt               oversized tool output
└── team/                   specialist workspaces
```

Put files the agent should use inside `agent_workspace/`. Model-directed file reads are
restricted to that directory.

## Tools and skills

Both kinds are read again before every model step. You can add or edit a file by hand, or the
agent can do it with bash, and the change is live on the next step without a restart.

**A tool** is a Python file that defines a function with the same name as the file:

```python
"""Compute percentage change between two values."""

def percent_change(self, old: float, new: float) -> float:
    return (new - old) / old * 100
```

The first docstring is the description the model sees. Imports, constants, and helper functions
in the file work as usual. The first argument must be `self`, which gives the tool the shared
memory (`self._raw_read()`), secrets (`self._secret("NAME")`), and every other grown tool. If a
file will not load, the other tools keep working. Calling the broken one says which file to fix,
and the `tools` command marks it.

Built-in tools have the same shape and live in `tools/` at the top of this repo. A grown tool
cannot take a built-in's name. The agent changes a built-in with `assign_method`, which saves its
version in `agent_workspace/tools/builtin/`. Delete that file and restart to get the original back.

When the agent drafts a tool with `grow_tool`, the harness first checks that the code holds exactly
one correctly named top-level function whose first argument is `self`. A replacement uses the same
name, so callers keep one stable interface.

<p align="center">
  <img src="docs/images/gap-to-tool.png" alt="Eight steps from a task with a gap to a saved tool the next turn can call" width="100%">
</p>

*One gap becoming a tool, left to right. Blue is the running turn. Orange is the one gate: the
draft must be exactly one top-level function whose first argument is `self`. Teal is where the
tool is kept. Two failed drafts in a row tell the model to stop and change its approach.*

**A skill** is a folder. Only `SKILL.md` is required:

```text
skills/pricing/
├── SKILL.md            when to use it, then the instructions
├── rate-card.md        any other files or folders
└── tools/
    └── quote.py        tools that belong to this skill
```

```markdown
---
name: pricing
description: "when preparing a customer price"
---

Confirm quantity and deadline; always include lead time.
```

Only the folder name and `description` normally enter context. `read_skill` loads the
instructions, lists the other files, and makes the skill's tools callable until you type `new`.
If a skill's tool shares a name with a grown tool, the grown tool wins.

## Loading only what a task needs

Up to 20 tools and skills, the agent loads them all. Past that, a picker runs once before each
task. It reads your request, the recent conversation, and every tool and skill description, and
only the ones it says yes to go in front of the main model. Built-in tools and specialists are
always there. A specialist picks from its own set.

The picker is [Jev](https://docs.typesafe.ai), a small decision model. It answers one yes/no
question per tool and skill, in batches of 100 sent together. On 150 labelled requests over 194
public skills, the right skill was loaded 144 times, a median of 6 were loaded, and an answer took
about 0.2 seconds. Add `TYPESAFE_API_KEY` to `.env` to use it. Without a key, or if Jev fails, a
plain word match picks instead; it found the right skill 122 times in the same test.

When the picker misses something, the agent can call `find_tools` to search the rest. Each pick is
saved with the task, so feedback and review can see that a description misled it and rewrite the
description.

Changing the tool list between tasks also resets the provider's prompt cache. In a long
conversation over a small library, `--picker off` can cost less.

## Corrections and self-review

Use `!fb` when an answer is wrong:

```text
!fb use the existing supplier lookup before saying no supplier exists
```

The correction becomes a new task that must repair its cause—data, tool, skill, prompt,
method, identity, or specialist—not merely apologize.

Every few tasks, maintenance reviews recent real exchanges alongside the current capability
inventory. It looks for repeated manual work, unused or overlapping capabilities, missed
skills, recurring corrections, and unreachable stored data. Type `review` to run it now.

<p align="center">
  <img src="docs/images/corrections.png" alt="!fb, find the source, repair it, look back in review" width="100%">
</p>

## Terminal commands

```text
!secret NAME       store a named secret without putting its value in chat
!secrets           list secret names
!fb TEXT           correct the last result and repair its cause
review             run maintenance now
new                clear the conversation only
tools              list grown tools
skills             list skills
skill NAME         read a skill
team               list specialists
identity           show the current assembled system prompt
raw                show shared memory
history            show recent task traces
cost               show this session's model cost
exit               save and exit
```

## Execution and privacy boundary

<p align="center">
  <img src="docs/images/boundary.png" alt="Model provider on one side of the network; on your machine, the harness, the workspace, and bash" width="100%">
</p>

*Blue marks where work runs: the provider's model, and your shell. Orange is the harness, which
strips known secret values before anything is logged or sent. Teal is local storage. The dashed
line is the network; only what enters the model's context crosses it.*

The shell and generated Python run in a separate process with a timeout, but they are not a
hostile-code sandbox: they run with the local user's operating-system authority. Use this
project as trusted personal automation; use a disposable container before pointing an untrusted
model at valuable files or credentials.

Network use is off by instruction by default and enabled with `--allow-network`; this flag is
not an operating-system firewall. Filesystem access initiated through `survey` stays inside the
workspace, but arbitrary generated Python cannot be securely confined by Python itself.

Anything placed into model context is sent to the configured model provider. That may include
user messages, selected workspace file contents, tool results, memory, prompts, and review
inventory. With a TypeSafe key and more than 20 tools and skills, your request, recent conversation,
and tool and skill descriptions also go to TypeSafe. Known stored secret values are redacted from tool output and traces, but do not put
secrets directly into chat. Use `!secret NAME` instead. Shell commands receive it as the
`SECRET_NAME` environment variable; grown tools read it with `self._secret("NAME")`.

## Development

Install the pinned development tools:

```bash
uv pip install --python .venv/bin/python '.[dev]'
```

Run the gates:

```bash
.venv/bin/ruff check agent.py llm.py picker.py registry.py settings.py tools tests
.venv/bin/mypy agent.py llm.py picker.py registry.py settings.py tools
.venv/bin/python -m pytest --cov=agent --cov=picker --cov=registry --cov=tools --cov=llm
```

The tests use a fake client and do not call a model provider.

## Project layout

```text
agent.py          object, self-modification loop, and terminal UI
tools/            built-in tools, one file each
picker.py         asks Jev which tools and skills a task needs
registry.py       reads and writes grown tools and skills as files
settings.py       caps and timeouts
llm.py            provider boundary
defaults.json     first-run seed only
setup.sh          environment and first-run state creation
tests/            focused harness tests
docs/images/      README diagrams; edit docs/images/src/, then re-render
examples/cfo/     a recorded walkthrough: data, runner, results
vendor/           pinned local arcllm distribution
```

The project remains intentionally compact. Split a subsystem only when doing so makes the two
core ideas easier to see or independently test—not simply to make files shorter.

## Current limitations

- Generated tools are syntax- and shape-checked, not proven correct.
- Self-review is model judgment, not a correctness guarantee.
- The state is single-user and local; there is no synchronization or concurrent writer support.
- Conversation compaction is lossy. Durable facts belong in memory, not only in chat.
- Secrets are access-restricted plaintext, not OS-keychain entries.

MIT licensed. Take it apart.
