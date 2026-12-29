"""
Self-building agent, v7 — ONE CLASS, FREEHAND-BASED, TOOLS AND SKILLS AS FILES.

The harness is the bitter lesson applied to a self-building agent: preset
workflows help weaker models but cage frontier ones. So the model-facing side
is minimal — a short descriptive identity, one code tool, one growth tool,
and a meter — and every decision (what to do, what to build, what to
remember, what its own prompt should say) belongs to the model.

What the object can do to itself:
- WORK. bash is the one execution tool: one shell in the workspace, a
  timeout the model sets, and it builds whatever the task needs — scripts,
  files, installs, calls. Nothing about how the work happens is preset.
- CHANGE. Tools are Python methods: grow_tool drafts one, validates it,
  and binds it to the object — same name replaces, so repairing beats
  forking. assign_method rewrites a method of the agent ITSELF, live and
  saved — agent.run = run, the way any Python object takes a new
  function. The loop, the review, the drafting prompt, even the identity
  are methods and prompts like any other: readable, rewritable, rebound.
- LEARN. Skills are prose for judgment code can't hold; memory is facts.
  A skill is a folder: SKILL.md, plus any files and tools it needs.
  A meter after every turn (context, cost, time) plus a periodic review
  of the transcript make feedback a first-class input.

Context is yours: the model manages its own window with the compact lever
(what leaves rides along as a running note). Automatic compaction exists
only as a last resort at the window edge, so a small model does not end its
turn mid-thought — off in spirit, on only when it must be.

Team model (mixture-of-experts):
- ONE central registry — every grown tool and skill, wherever it was grown,
  lives here. Single source of truth, no cross-specialist drift.
- Specialists are persistent named VIEWS over that registry: an identity, a
  tool subset, a skill subset, and their own memory file that persists
  between calls (this is what tunes over months). Between calls a specialist
  is just a registry entry — agents are objects, nothing runs idle.
- Whatever a specialist owns leaves the root's context — the root SHRINKS as
  the team grows. That's the overload relief.
- Ad-hoc spawn_agent stays for one-off subtasks: assembled, run, wound
  down, nothing registered.

The model lives behind llm.py — one method, plain dicts, no provider types
in this file. Swap that file for litellm, a raw client, anything, and
nothing here changes.

Run:  export ANTHROPIC_API_KEY=...  &&  python3 agent.py
Sandbox note: subprocess isolation stops accidents (hangs, crashes, casual
vault access), not malice — same user, same filesystem. Container-wrap the
identical runner before real stakes.

Beside this file:

  tools/<name>.py           the built-in tools, one function per file, bound onto
                            the class at import: bash, grow_tool, call_specialist...
  picker.py                 which tools and skills this task needs, asked of Jev
  registry.py               how grown tools and skills look on disk
  settings.py               every cap and knob

The file, in the order you would read it:

  _RUNNER                   the sandbox every grown tool runs in
  __init__ & the vault      what the object starts as; secrets custody
  the library               grown tools and skills: files, reread every model step,
                            and which of them the model gets to see
  _raw_read/_raw_write      the memory store, one file, written atomically
  _run_sandboxed            the one door into execution
  _child & _absorb          how a specialist or sub-agent is born and folded back
  _draft_method             drafting a new tool, for grow_tool
  act & the loop            one task: model call -> tools -> answer, with a meter
  trimming & compaction     the window edge — the last resort, not a policy
  traces & review           the record, the inventory, the periodic review
  run & feedback            the entry points; a correction is ground truth
  save & load               the state file: prompts, team, history, method rewrites
  REPL                      _main, the reporter, the asker
"""

from __future__ import annotations
import ast
import fcntl
import inspect
import json
import os
import re as _re
import shutil
import stat
import subprocess
import sys
import textwrap
import time
import uuid
from importlib import import_module
from typing import TYPE_CHECKING, Any

import registry
from picker import Pick, Picker
from settings import (
    COMPACT_RESULT_CHARS,
    CORRECTIONS_BEFORE_REVIEW,
    FAILED,
    LATER_LIMIT,
    LATER_THRESHOLD,
    MAX_SPAWN_DEPTH,
    MAX_TOKENS,
    MAX_TOOL_ITERS,
    PICK_ABOVE,
    PICK_CONTEXT_CHARS,
    PICK_THRESHOLD,
    REVIEW_EVERY,
    REVIEW_WINDOW,
    SANDBOX_TIMEOUT,
    TOOL_SUMMARY_CHARS,
    TRACES_IN_STATE,
    WINDOW_CHARS,
    WINDOW_MESSAGES,
    WORDS_SKILLS,
    WORDS_TOOLS,
)

_HERE = os.path.dirname(os.path.abspath(__file__))

# The only thing this file knows about models: whether the seam imports.
# If it doesn't, llm.py decides what to do about it.
try:
    from llm import LLM, bootstrap, venv_handoff
except ImportError:
    try:
        from llm import venv_handoff          # deps missing, seam still importable
        venv_handoff(__file__)
    except ImportError:                       # the seam itself can't load
        _venv = os.path.join(_HERE, ".venv", "bin", "python")
        if os.path.realpath(sys.argv[0] or "") == os.path.realpath(__file__) \
                and os.path.exists(_venv) \
                and os.path.realpath(sys.prefix) != os.path.realpath(os.path.join(_HERE, ".venv")):
            os.execv(_venv, [_venv, os.path.abspath(__file__), *sys.argv[1:]])
        sys.exit(f"Not set up yet. Run {os.path.join(_HERE, 'setup.sh')} once, "
                 f"then `python3 agent.py`.")

# Every prompt this file fills in. There is no copy of them in the source: the
# words are written into agent_state.json once, by setup.sh, and belong to the
# agent from then on. So a key can go missing — a prompt it edited badly, a
# hand-edit that dropped one — and a missing prompt is not a crash, it is an
# agent quietly stopping being told something. Check on load, where it can
# still be fixed.
# How an answer starts when the loop ended without one.
NO_ANSWER = "[no final answer"
NO_MEMORY = "(no file yet; writing the first fact there creates it)"

REQUIRED_PROMPTS = ("identity", "draft", "survey", "merge", "carried", "review")

bootstrap(__file__)

_JSON_TYPE: dict[object, str] = {
    str: "string", int: "integer", float: "number", bool: "boolean",
    list: "array", dict: "object",
}
# `from __future__ import annotations` hands every annotation over as its NAME,
# so a lever declared `tools: list` would be advertised as a string — and then
# handed one. Both spellings mean the same JSON type.
_JSON_TYPE.update({
    "str": "string", "int": "integer", "float": "number", "bool": "boolean",
    "list": "array", "dict": "object",
})

# Runs in its own process. The tools, the one to call and its arguments arrive on
# stdin, because hundreds of tools do not fit on a command line. A tool's file is
# loaded the first time something calls it, so the size of the library is free.
_RUNNER = '''
import json, os, sys, types
_job = json.load(sys.stdin)
class AgentShim:
    def _raw_read(self):
        try:
            with open("memory.data") as f: return f.read()
        except FileNotFoundError: return ""
    def _raw_write(self, content):
        if not isinstance(content, str): content = json.dumps(content)
        with open("memory.data.tmp", "w") as f: f.write(content)
        os.replace("memory.data.tmp", "memory.data")
    def _secret(self, name):
        return os.environ.get("SECRET_" + name, "")
    def __getattr__(self, name):
        if name not in _job["tools"]:
            raise AttributeError("no such tool: " + name)
        code, path = _job["tools"][name]
        # Each file is its own module, so its imports, constants and helpers
        # work and cannot collide with another tool's.
        ns = {"__name__": name, "__file__": path, "json": json, "os": os, "sys": sys}
        try:
            exec(compile(code, path, "exec"), ns)
            method = types.MethodType(ns[name], self)
        except Exception as e:
            raise AttributeError(f"{path} does not load: {type(e).__name__}: {e}")
        setattr(self, name, method)
        return method
_result = getattr(AgentShim(), _job["call"])(**_job["args"])
print("__RESULT__" + json.dumps({"result": str(_result)}))
'''


class SelfBuildingAgent:
    if TYPE_CHECKING:       # the built-in tools are bound on from tools/, below
        def __getattr__(self, name: str) -> Any: ...

    _META_ROOT = ("bash", "grow_tool", "read_tool", "grow_skill", "read_skill",
                   "forget_skill", "forget_tool", "update_identity", "read_prompt",
                   "update_prompt", "assign_method", "read_method", "create_specialist",
                   "call_specialist", "dissolve_specialist", "spawn_agent",
                   "survey", "ask_user", "compact", "status", "find_tools")
    _META_CHILD = ("bash", "grow_tool", "read_tool", "grow_skill", "read_skill",
                    "update_identity", "spawn_agent", "survey", "ask_user",
                    "compact", "status", "find_tools")

    def __init__(self, client=None, workspace: str = "agent_workspace",
                 allow_network: bool = False, allow_spawn: bool = False,
                 provider: str = "anthropic", model: str | None = None):
        self.client = client          # an llm.LLM; built lazily if None
        self.provider = provider
        self.model = model            # None -> provider's default_model
        self.cost_usd = 0.0
        self.model_calls = 0          # how many round trips, and how long they took —
        self.model_seconds = 0.0      # the only honest way to locate a slow turn
        # Absolute from here on. Grown code runs in a subprocess with cwd set to
        # this directory, and children are handed the same string — a relative
        # one would re-resolve against whatever cwd each of those happened to
        # have, and the store would quietly split in two.
        self.workspace = os.path.abspath(workspace)
        os.makedirs(self.workspace, exist_ok=True)
        # Empty on purpose. The words come from agent_state.json, which setup.sh
        # writes before this ever runs; a child gets them handed down from its
        # parent. Nothing here invents a default, so there is only ever one copy.
        self.prompts: dict[str, str] = {}
        # Rewritten methods of THIS object, by name — assign_method writes
        # here, load() rebinds from here. The class below is the stock
        # agent; anything in here is the one that has been living.
        self.overrides: dict[str, str] = {}
        # Tools and skills are files under this folder. The two dicts are what
        # this object can see of them: the root rereads the files before every
        # model step, a child keeps the slice it was handed at birth.
        self.library = self.workspace
        self.manifest: dict[str, dict[str, str]] = {}  # all grown tools
        self.skills: dict[str, dict] = {}           # name -> {when, body, uses}
        self._active_skills: set[str] = set()       # read this conversation: their tools are live
        # Which of them the model is shown. None loads everything. _hidden holds
        # what is not, as "tool:<name>" and "skill:<name>": a list of what is OUT,
        # so anything new is in without being told. While _picking, the system
        # prompt and the tool list hold still for the whole session, because the
        # provider rereads a conversation cheaply only if nothing before it moved.
        self.picker: Picker | None = None
        self._hidden: set[str] = set()
        self._picking = False
        self._picked: dict | None = None            # the last pick, for the record
        self._given_skills: dict[str, dict] = {}    # what a child was handed, to spot its changes
        self.team: dict[str, dict] = {}             # name -> {identity, tools, skills, description}
        self.traces: list[dict] = []
        # --- the conversation, the live part ---
        self.messages: list[dict] = []         # this session's window: user/assistant/tool
        self.summary = ""                      # what has fallen off the front, as a note
        self.on_event = None        # optional observer; the REPL uses it to narrate
        self.ask_human = None       # optional questioner; set only when a person
                                    # is at the terminal. None -> ask_user is not
                                    # offered at all, and it decides for itself.
        self.allow_network = allow_network
        self.allow_spawn = allow_spawn
        self.tasks_since_maintenance = 0
        self._memory_shown = ""
        self._memory_at = ""
        self.corrections_since_review = 0
        # A one-element list because every child shares this exact object: the
        # budget belongs to the TASK, not to whoever happens to be working on
        # it. Three questions from the root and three more from a specialist it
        # handed off to is six questions, and six is an interview.
        self._asked = [0]
        self._fresh_turn = False
        self._spawn_depth = 0
        self._pruned = 0                  # exchanges dropped by manual compaction, not
                                          # lost — folded into the running note
        self._turn_start: float | None = None   # meter: wall time this turn
        self._turn_calls = 0              # meter: model calls this turn
        self._turn_cost = 0.0             # meter: dollars this turn
        self._draft_failures = 0          # consecutive failed drafts, by this object
        self._broken_tools: set[str] = set()  # manifest entries that will not compile:
                                              # invisible to the schema, uncallable at run time
        self._state_path: str | None = None   # set by load(); saves guard on it
        self._loaded_stamp: tuple[int, int] | None = None  # (mtime_ns, size) at load
        self._vault_path = os.path.join(self.workspace, ".secrets.json")
        if not os.path.exists(self._vault_path):
            with open(self._vault_path, "w") as f:
                f.write("{}")
            os.chmod(self._vault_path, stat.S_IRUSR | stat.S_IWUSR)

    # ---------------- secrets vault ----------------

    def _secrets(self) -> dict:
        with open(self._vault_path) as f:
            return json.load(f)

    def secret_store(self, name: str, value: str):
        """Harness/REPL-side only — values must arrive via a local channel
        (getpass), never through chat or model-visible text."""
        d = self._secrets()
        d[name] = value
        with open(self._vault_path, "w") as f:
            json.dump(d, f)
        os.chmod(self._vault_path, stat.S_IRUSR | stat.S_IWUSR)

    def secret_names(self) -> list[str]:
        return list(self._secrets().keys())

    def _redact(self, text: str) -> str:
        for name, value in self._secrets().items():
            if value and value in text:
                text = text.replace(value, f"[REDACTED:{name}]")
        return text

    def _inside_workspace(self, path: str) -> str:
        """Resolve a model-supplied path and keep it on the agent's desk."""
        resolved = os.path.realpath(os.path.join(self.workspace, path))
        if os.path.commonpath((self.workspace, resolved)) != self.workspace:
            raise ValueError("path must stay inside the workspace")
        return resolved

    # ---------------- the library: tools and skills on disk ----------------

    @property
    def tools_dir(self) -> str:
        return os.path.join(self.library, "tools")

    @property
    def skills_dir(self) -> str:
        return os.path.join(self.library, "skills")

    def _refresh(self) -> None:
        """Take the files as they are now. Whoever wrote one — grow_tool, bash,
        or a person in an editor — it counts from the next model step on."""
        if self._spawn_depth:
            return
        self.manifest = {n: e for n, e in registry.read_tools(self.tools_dir).items()
                         if n not in self._META_ROOT}
        self.skills = {n: {**s, "uses": self.skills.get(n, {}).get("uses", 0)}
                       for n, s in registry.read_skills(self.skills_dir).items()}

    def _keep_tool(self, name: str, entry: dict[str, str]) -> None:
        """A tool is yours from here on. Only the root writes the file: what a
        child grows reaches disk when the root takes the child back in."""
        self.manifest[name] = entry
        self._hidden.discard(f"tool:{name}")
        if not self._spawn_depth:
            registry.write_tool(self.tools_dir, name, entry)

    def _keep_skill(self, name: str, entry: dict) -> None:
        self.skills[name] = entry
        self._hidden.discard(f"skill:{name}")
        if not self._spawn_depth:
            registry.write_skill(self.skills_dir, name, entry["when"], entry["body"])

    def _skill_tools(self, skill: str) -> dict[str, dict[str, str]]:
        """The tools that ship inside one skill's folder."""
        folder = os.path.join(self.skills_dir, skill, "tools")
        return {n: {**e, "path": os.path.join(folder, f"{n}.py")}
                for n, e in registry.read_tools(folder).items() if n not in self._META_ROOT}

    def _live_tools(self) -> dict:
        """Every tool callable now: the tools of each skill read so far, then
        your own, which win when two share a name."""
        live: dict = {}
        for skill in sorted(self._active_skills & set(self.skills)):
            live.update(self._skill_tools(skill))
        return {**live, **self.manifest}

    # ---------------- picking: what the model is shown of it ----------------

    def _library_items(self, hidden: bool = False) -> dict[str, str]:
        """Every tool and skill this object could list, with its description.
        What a specialist owns is not the root's to list."""
        root = self._spawn_depth == 0
        tools = self._assigned("tools") if root else set()
        skills = self._assigned("skills") if root else set()
        items = {f"tool:{n}": self._summary(self._describe(e))
                 for n, e in self.manifest.items() if n not in tools}
        items.update({f"skill:{n}": s["when"][:PICK_CONTEXT_CHARS // 10]
                      for n, s in self.skills.items() if n not in skills})
        return {k: v for k, v in items.items() if k in self._hidden} if hidden else items

    def _score(self, request: str, recent: str, items: dict[str, str],
               earlier: str = "", look_ahead: bool = False) -> Pick:
        """Ask the picker, on this object's account. What it is sent leaves
        this machine, so stored secrets are taken out first."""
        assert self.picker
        pick = self.picker.score(self._redact(request), self._redact(recent),
                                 {k: self._redact(v) for k, v in items.items()},
                                 self._redact(earlier), look_ahead)
        self.cost_usd += pick.cost_usd
        self._turn_cost += pick.cost_usd
        return pick

    def _choose(self, task: str, fresh: bool) -> None:
        """Decide which tools and skills the model sees while it does this task.

        The first pick of a session also looks ahead, to what the session is
        likely to need. After that, tools are only ever added, and only when a
        task needs one. Skills ride with the task, so they can differ each time.
        """
        items = self._library_items()
        self._picking = bool(self.picker) and len(items) > PICK_ABOVE
        if not self._picking:
            self._hidden, self._picked = set(), None
            return
        if fresh:
            # A review reads the whole inventory anyway. Listing it all again
            # beside that would only fill the window.
            if not self._picked:
                self._hidden = set(items)
            return
        half = PICK_CONTEXT_CHARS // 2
        request = task if len(task) <= 2 * half else f"{task[:half]}\n...\n{task[-half:]}"
        start = not self.messages
        asked = [self._render([m])[:PICK_CONTEXT_CHARS // 10]
                 for m in self.messages if m["role"] == "user"]
        pick = self._score(request, self._render(self.messages[-8:])[-PICK_CONTEXT_CHARS:], items,
                           "\n".join(asked)[-PICK_CONTEXT_CHARS:], look_ahead=start)
        ranked = sorted((k for k in items if pick.scores[k] >= PICK_THRESHOLD),
                        key=lambda k: -pick.scores[k])
        later = sorted((k for k, v in pick.later.items() if v >= LATER_THRESHOLD
                        and k not in ranked), key=lambda k: -pick.later[k])[:LATER_LIMIT]
        tools = [k for k in ranked if k.startswith("tool:")]
        skills = [k for k in ranked if k.startswith("skill:")]
        if pick.by == "words":
            tools, skills = tools[:WORDS_TOOLS], skills[:WORDS_SKILLS]
        shown = {f"skill:{n}" for n in self._active_skills}
        if not start:
            shown |= {k for k in items if k.startswith("tool:") and k not in self._hidden}
        self._hidden = set(items) - set(tools) - set(skills) - set(later) - shown
        self._picked = {"by": pick.by, "of": len(items),
                        "tools": [k[5:] for k in tools], "skills": [k[6:] for k in skills],
                        "seconds": round(pick.seconds, 3), "tokens": pick.tokens}
        if later:
            self._picked["later"] = [k.split(":", 1)[1] for k in later]
            self._picked["later_skills"] = [k[6:] for k in later if k.startswith("skill:")]
        if pick.problem:
            self._picked["problem"] = pick.problem
        self._emit("end", "pick", self._picked, "picked", meta=True)

    def _with_skills(self, task: str) -> str | list[dict]:
        """The task as the model gets it: with the skills picked for it, if any."""
        names = (self._picked["skills"] + self._picked.get("later_skills", [])
                 if self._picking and self._picked else [])
        if not names:
            return task
        index = "\n".join(f"- {n}: {self.skills[n]['when']}" for n in names)
        return [{"type": "text", "text": task},
                {"type": "text", "text": "[Skills that may fit. read_skill loads the full text; "
                                         f"read one BEFORE doing the work it covers.]\n{index}"}]

    @staticmethod
    def _loaded_line(picked: dict) -> str:
        names = ", ".join(picked["tools"] + [f"{s} (skill)" for s in picked["skills"]]
                          + [f"{n} (for later)" for n in picked.get("later", [])])
        return f"loaded by {picked['by']}: {names or 'nothing'} (of {picked['of']})"

    def _tool_path(self, name: str, entry) -> str:
        return entry.get("path") or os.path.join(self.tools_dir, f"{name}.py")

    # ---------------- raw storage ----------------

    def _raw_read(self) -> str:
        try:
            with open(os.path.join(self.workspace, "memory.data")) as f:
                return f.read()
        except FileNotFoundError:
            return ""

    def _raw_write(self, content: str) -> None:
        """Write the store atomically: serialize, write a temp file, rename
        over the original. A failure leaves the previous contents intact."""
        if not isinstance(content, str):
            content = json.dumps(content)
        path = os.path.join(self.workspace, "memory.data")
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            f.write(content)
        os.replace(tmp, path)

    def _memory(self) -> str:
        """memory.md: what the agent knows about the user's world, in plain
        text. It writes the file with bash; there is no lever for it."""
        try:
            with open(os.path.join(self.workspace, "memory.md")) as f:
                return self._redact(f.read().strip())
        except (OSError, UnicodeDecodeError):
            return ""

    # ---------------- sandboxed execution ----------------

    @staticmethod
    def _code(entry) -> str:
        """A manifest entry is {'code', 'description'}. Older states stored
        the code string alone; both are read through here."""
        return entry["code"] if isinstance(entry, dict) else entry

    @staticmethod
    def _describe(entry) -> str:
        if isinstance(entry, dict) and entry.get("description"):
            return entry["description"]
        m = _re.search(r'"""(.*?)"""', SelfBuildingAgent._code(entry), _re.S)
        return " ".join(m.group(1).split()) if m else ""

    def _validate(self, code: str, fn_name: str) -> bool:
        try:
            tree = ast.parse(code, "<grown>", "exec")
        except (SyntaxError, ValueError):
            return False
        functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
        if len(functions) != 1 or functions[0].name != fn_name:
            return False
        args = functions[0].args
        return bool(args.args and args.args[0].arg == "self")

    def _run_sandboxed(self, fn_name: str, kwargs: dict) -> str:
        """Call one grown tool in a subprocess and bring back one string.

        The single door into execution. The tool runs bound to a shim, so
        self.<other tool>(...), self._raw_read() and self._secret(...) work.
        What comes back is whatever it printed plus what it returned, with
        every stored secret redacted out of it.
        """
        job = json.dumps({"call": fn_name, "args": kwargs, "tools": {
            n: [self._code(e), self._tool_path(n, e)] for n, e in self._live_tools().items()}})
        env = {"PATH": os.environ.get("PATH", ""),
               **{f"SECRET_{k}": v for k, v in self._secrets().items()}}
        try:
            proc = subprocess.run([sys.executable, "-c", _RUNNER], input=job,
                                    capture_output=True, text=True, timeout=SANDBOX_TIMEOUT,
                                    cwd=self.workspace, env=env)
        except subprocess.TimeoutExpired:
            return f"{FAILED}exceeded {SANDBOX_TIMEOUT}s timeout"
        out = proc.stdout
        if "__RESULT__" in out:
            prefix, payload = out.split("__RESULT__", 1)
            try:
                result = json.loads(payload.strip())["result"]
            except (json.JSONDecodeError, KeyError):
                result = payload.strip()
            combined = (prefix.strip() + "\n" + result).strip() if prefix.strip() else result
            return self._redact(combined)
        return self._redact(f"{FAILED}{(proc.stderr or 'no output').strip()[-800:]}")

    # ---------------- children: the one way an agent is born ----------------
    #
    # Every path that runs another agent — a specialist call, a one-off
    # spawn, a survey reader — comes through _child here. One connection,
    # one vault, one narration, one level deeper. Only who it is, where it
    # works, and which slice of the registry it can see ever differ.

    def _absorb(self, child: "SelfBuildingAgent") -> None:
        """Take back everything a finished child produced.

        Not just what it spent — what it BUILT. A tool a reader had to write
        to get through its part is as real as one you wrote yourself, and
        discarding it only means the next child writes it again. Every path
        that runs a child goes through here, so growth is kept the same way
        whoever did the growing.

        A child never clobbers a tool you already have (its copy may be a
        stale fork of yours); it does hand back skills, which is how a
        specialist sharpens shared judgment.
        """
        self.cost_usd += child.cost_usd
        self.model_calls += child.model_calls
        self.model_seconds += child.model_seconds
        self._refresh()              # files may have changed while it worked
        for name, entry in child.manifest.items():
            if name not in self.manifest:
                self._keep_tool(name, entry)
        for name, skill in child.skills.items():
            if skill is not child._given_skills.get(name):
                self._keep_skill(name, skill)

    def _run_child(self, child: "SelfBuildingAgent", task: str) -> str:
        """Run a child to completion and take back everything it produced."""
        result = child.run(task)
        self._absorb(child)
        return result["output"]

    def _child(self, identity: str, workspace: str | None = None,
               tools: list | None = None, skills: list | None = None) -> "SelfBuildingAgent":
        """The one way a child agent is born, used by every path that makes
        one — a specialist, a one-off spawn, a survey reader.

        Same connection pool, same harness-owned vault, same narration, one
        level deeper. Only three things ever differ: who it is, where it
        works, and which subset of the registry it can see. None is a subset
        meaning "all of it".
        """
        child = SelfBuildingAgent(client=self._client(),
                                  workspace=workspace or self.workspace,
                                  allow_network=self.allow_network,
                                  allow_spawn=self.allow_spawn,
                                  provider=self.provider, model=self.model)
        child._vault_path = self._vault_path      # one vault, harness-owned
        child._spawn_depth = self._spawn_depth + 1
        child.on_event = self.on_event            # its work narrates under yours
        child.ask_human = self.ask_human          # and it asks the same person,
        child._asked = self._asked                # out of the same budget
        child.manifest = (dict(self.manifest) if tools is None else
                          {n: self.manifest[n] for n in tools if n in self.manifest})
        child.skills = (dict(self.skills) if skills is None else
                        {n: self.skills[n] for n in skills if n in self.skills})
        child._given_skills = dict(child.skills)
        child.library = self.library
        child.picker = self.picker
        # Your words, not stock ones. If you sharpened how you draft a tool or
        # read a store, a child doing that work for you drafts and reads the
        # sharpened way. Only who it is differs, and that is set next.
        child.prompts = dict(self.prompts)
        child.identity = identity
        return child

    def _client(self):
        """Long-lived — one connection pool, shared with every specialist
        and sub-agent this agent creates."""
        if self.client is None:
            self.client = LLM(self.provider, self.model, label=f"selfbuilder:{self.workspace}")
        return self.client

    def _complete(self, system: str, messages: list[dict], tools: list[dict] | None = None) -> dict:
        started = time.perf_counter()
        try:
            reply = self._client().complete(system, messages, tools, max_tokens=MAX_TOKENS)
        finally:
            # Count the wait even when the call raises — a slow failure is
            # still where the time went.
            self.model_seconds += time.perf_counter() - started
            self.model_calls += 1
        self.cost_usd += reply["cost_usd"] or 0.0
        self._turn_calls += 1
        self._turn_cost += reply["cost_usd"] or 0.0
        return reply

    @staticmethod
    def _summary(doc: str) -> str:
        """First paragraph of a docstring, capped, for the tool schema.

        Same contract as a skill: the summary is always loaded, the full text
        loads on demand via read_tool. Model-authored docstrings have no
        length limit, so the cap is what keeps the schema small."""
        first = doc.strip().split("\n\n")[0].strip()
        first = " ".join(first.split())
        if len(first) <= TOOL_SUMMARY_CHARS:
            return first
        cut = first[:TOOL_SUMMARY_CHARS]
        stop = max(cut.rfind(". "), cut.rfind("; "))
        return (cut[:stop + 1] if stop > TOOL_SUMMARY_CHARS // 2 else cut.rstrip() + "...") \
            + " [read_tool for the full contract]"

    def _tool_contract(self, name: str, entry) -> str:
        """A tool as a caller needs it: how to call it, what it promises.
        Never its body — that is what read_tool is for."""
        lines = self._code(entry).split("\n")
        sig = next((x for x in lines if x.startswith(f"def {name}(")), lines[0]).strip()
        sig = sig[4:-1] if sig.startswith("def ") and sig.endswith(":") else name
        doc = self._summary(self._describe(entry))
        return f"- self.{sig}\n    {doc or '(no description)'}"

    # ---------------- growth: the model's levers, in the order you meet them ----------------

    def _draft_method(self, gap_description: str) -> dict:
        import re as _re
        # Contracts, not source: a caller needs the interface, and seeing the
        # existing implementation only anchors the new tool to its shape.
        existing = "\n".join(self._tool_contract(n, c) for n, c in self.manifest.items()) or "(none yet)"
        network = ("You may use urllib/sockets and any installed package to call APIs — network is enabled."
                   if self.allow_network else "No network calls.")
        prompt = self.prompts["draft"].format(
            gap_description=gap_description, existing=existing, network=network,
            TOOL_SUMMARY_CHARS=TOOL_SUMMARY_CHARS)
        reply = self._complete("", [{"role": "user", "content": prompt}])
        cleaned = _re.sub(r"^```(?:json)?|```$", "", (reply["content"] or "").strip(),
                          flags=_re.MULTILINE).strip()
        spec = json.loads(cleaned)
        spec.setdefault("description", self._describe(spec.get("code", "")))
        # Compile once, here, so a draft that does not compile dies as a
        # concrete failure at the door — not a mystery one three levers later.
        try:
            compile(spec["code"], "<draft>", "exec")
        except (SyntaxError, ValueError) as e:
            raise ValueError(f"draft does not compile: {e}") from e
        return spec

    # ---------------- meta-tools (the model's levers) ----------------

    def _clip(self, text: str, limit: int, verb: str) -> str:
        """Keep an oversized result out of the window without losing any of it.

        Anything past the limit is written to a file in the workspace and the
        head comes back with the path. Nothing is silently dropped — a
        truncated answer that does not say it was truncated is the one failure
        mode worse than no answer. The path is the handoff between the two
        ways of reading something too long: narrow it with more code, or hand
        it to survey when it needs judgment.
        """
        if len(text) <= limit:
            return text
        path = os.path.join(self.workspace, f"out_{uuid.uuid4().hex[:8]}.txt")
        try:
            with open(path, "w") as f:
                f.write(text)
        except OSError as e:
            return (f"{text[:limit]}\n\n[{len(text):,} characters {verb}. The rest could "
                    f"not be saved either ({e}), so it is gone. Print less.]")
        return (f"{text[:limit]}\n\n[{len(text):,} characters {verb} — far too many to read "
                f"here, and this is the first {limit:,}. All of it is saved at {path}. "
                f"Run more code against that file to narrow it down, or survey it if "
                f"finding the answer takes judgment.]")

    def _read_part(self, identity: str, part: str) -> str:
        """One reader, one part, its own window.

        A real child agent while there is spawn depth left, so a reader can
        call a tool or open a file the part points at rather than only
        describing it. Past that depth it degrades to a plain model call,
        which is what bounds the recursion.
        """
        if self._spawn_depth >= MAX_SPAWN_DEPTH:
            reply = self._complete(identity, [{"role": "user", "content": part}])
            return (reply["content"] or "").strip()
        reader = self._child(identity)   # same world, its own window
        return (self._run_child(reader, part) or "").strip()

    def _source_text(self, source: str) -> str:
        """The three places a long string lives here: the shared store, the
        record of everything grown, or a file on disk."""
        if source == "memory":
            return self._raw_read()
        if source == "state":
            return json.dumps({"manifest": self.manifest, "skills": self.skills,
                               "prompts": self.prompts, "team": self.team}, indent=2)
        with open(self._inside_workspace(source)) as f:
            return f.read()

    # ---------------- context: the model's window, its call ----------------

    def _unassign(self, field: str, name: str) -> str:
        """Drop a deleted name from every specialist that listed it, so no
        roster points at something that is no longer there."""
        owners = [sn for sn, spec in self.team.items() if name in spec.get(field, ())]
        for sn in owners:
            self.team[sn][field] = [x for x in self.team[sn][field] if x != name]
        return f" Also removed from {', '.join(owners)}." if owners else ""

    @property
    def identity(self) -> str:
        return self.prompts["identity"]

    @identity.setter
    def identity(self, value: str) -> None:
        self.prompts["identity"] = value

    def _bind(self, name: str, fn) -> None:
        """Put a function onto THIS object the way a method belongs there:
        a bare function assigned to an instance takes no self, so it is
        bound first. Instance-level only — the class keeps the stock method,
        so children and siblings are untouched by one object's rewrite."""
        import types as _t
        setattr(self, name, _t.MethodType(fn, self))

    @staticmethod
    def _name_list(value) -> list[str]:
        """Names, however the model sends them: a real list, a JSON text
        ('["a", "b"]'), a comma-separated string ('a, b'), or one bare name.
        A string is never iterated into its characters."""
        if value is None:
            return []
        if isinstance(value, str):
            s = value.strip()
            if s[:1] in "[{":
                try:
                    parsed = json.loads(s)
                except json.JSONDecodeError:
                    parsed = None
                if isinstance(parsed, list):
                    return [str(v).strip() for v in parsed if str(v).strip()]
            return [p.strip() for p in _re.split(r"[,;\n]", s) if p.strip()]
        if isinstance(value, (list, tuple)):
            return [str(v).strip() for v in value if str(v).strip()]
        return [str(value).strip()]

    @staticmethod
    def _options(options: list) -> list[tuple]:
        """Options as (label, description). A plain string is a label with no
        description; a dict may carry both. A whole list arriving as one JSON
        string is unpacked — that is a normal thing for a model to send."""
        if isinstance(options, str):
            try:
                options = json.loads(options)
            except json.JSONDecodeError:
                options = [options]
        out = []
        for opt in options or []:
            if isinstance(opt, dict):
                label = str(opt.get("label") or opt.get("option") or "").strip()
                detail = str(opt.get("description") or opt.get("detail") or "").strip()
            else:
                label, detail = str(opt).strip(), ""
            if label:
                out.append((label, detail))
        return out

    # ---------------- what the model sees ----------------
    #
    # The tool schemas, the system prompt, and the narration events — the
    # whole model-facing surface of the object, assembled fresh every turn
    # from what it currently is. Rewrite a method or a prompt and the next
    # turn's surface shows the rewrite; nothing is cached.

    def _meta_names(self):
        """Which levers exist this turn. A lever with nothing behind it is not
        offered at all — asking is only a tool while someone is there to answer,
        and never during a review it gave itself."""
        names = self._META_ROOT if self._spawn_depth == 0 else self._META_CHILD
        return [n for n in names
                if (n != "spawn_agent"
                    or (self.allow_spawn and self._spawn_depth < MAX_SPAWN_DEPTH))
                and (n != "ask_user" or (self.ask_human and not self._fresh_turn))
                and (n != "find_tools" or self._picking)]

    def _schema_for(self, name: str, fn, skip_self=False) -> dict:
        sig = inspect.signature(fn)
        props, required = {}, []
        for pname, param in sig.parameters.items():
            if skip_self and pname == "self":
                continue
            ann = param.annotation if param.annotation is not inspect.Parameter.empty else str
            props[pname] = {"type": _JSON_TYPE.get(ann, "string")}
            if param.default is inspect.Parameter.empty:
                required.append(pname)
        doc = (inspect.getdoc(fn) or "").strip() or f"Call {name}."
        if skip_self:                      # a grown tool — model-authored, unbounded
            doc = self._summary(doc)
        return {"name": name, "description": doc,
                "parameters": {"type": "object", "properties": props, "required": required}}

    @staticmethod
    def _stub(name: str, code: str):
        """A tool's signature as a function, without running any of its file:
        the imports, defaults and body stay behind."""
        fn = next(n for n in ast.parse(code).body
                  if isinstance(n, ast.FunctionDef) and n.name == name)
        if not fn.args.args or fn.args.args[0].arg != "self":
            raise ValueError("the first argument must be self")
        fn.decorator_list = []
        fn.args.defaults = [ast.Constant(None) for _ in fn.args.defaults]
        fn.args.kw_defaults = [d and ast.Constant(None) for d in fn.args.kw_defaults]
        doc = ast.get_docstring(fn) or ""
        fn.body = [ast.Expr(ast.Constant(doc))]
        ns: dict = {}
        exec(compile(ast.fix_missing_locations(ast.Module([fn], [])), "<schema>", "exec"),
             {"__builtins__": {}}, ns)
        return ns[name]

    def _assigned(self, field: str) -> set:
        """Everything the team owns, and so everything the root stops carrying."""
        out = set()
        for spec in self.team.values():
            out.update(spec.get(field, ()))
        return out

    def _tools_schema(self) -> list[dict]:
        schema = [self._schema_for(name, getattr(self, name)) for name in self._meta_names()]
        assigned = self._assigned("tools") if self._spawn_depth == 0 else set()
        self._broken_tools = set()
        for name, entry in self._live_tools().items():
            if name in assigned:
                continue  # a specialist owns it — out of the root's context
            if name in self.manifest and f"tool:{name}" in self._hidden:
                continue  # not picked for this task; find_tools can bring it in
            try:
                tool = self._schema_for(name, self._stub(name, self._code(entry)), skip_self=True)
                tool["description"] = self._summary(self._describe(entry)) or tool["description"]
                schema.append(tool)
            except Exception:
                # A tool that will not compile is NOT callable and never was.
                # Dropping it silently from the schema is how it becomes a
                # ghost: the model calls it, the harness says "no such tool",
                # and the loop burns its budget rediscovering the same fact.
                self._broken_tools.add(name)
                continue
        return schema

    def _build_system(self) -> str:
        parts = [self.identity]
        assigned = self._assigned("skills") if self._spawn_depth == 0 else set()
        index = [f"- {n}: {s['when']}" for n, s in self.skills.items()
                 if n not in assigned and not self._picking]
        if index:
            # Only the index rides in the prompt. Bodies load through
            # read_skill, so the library can grow without the prompt growing.
            parts.append("Your skills (read_skill loads the full text — read one BEFORE "
                          "doing the work it covers):\n" + "\n".join(index))
        if self._picking:
            parts.append("You have more tools and skills than you are shown. Skills that may fit "
                         "a task are listed with it; read_skill loads one. find_tools searches "
                         "everything else.")
        parts.append(f"What you know, from {os.path.join(self.workspace, 'memory.md')}. Edit it with "
                     f"bash to keep a fact for later conversations:\n{self._memory_shown or NO_MEMORY}")
        if self.team:
            roster = "\n".join(
                f"- {n}: {s['description']} ({len(s['tools'])} tools, "
                f"{len(s.get('skills', []))} skills)" for n, s in self.team.items())
            parts.append(f"Your team (route matching tasks with call_specialist):\n{roster}")
        if self.summary:
            # Rides in the prompt rather than in the message list, so the next
            # trim cannot throw away the record of the last one. The wording
            # around it is a prompt like any other: it lives in state, and the
            # agent can rewrite it. Only the note itself is filled in here.
            parts.append(self.prompts["carried"].format(summary=self.summary))
        return "\n\n".join(parts)

    # ---------------- narration ----------------

    def _emit(self, phase: str, tool: str, args: dict | None = None,
              result: str = "", fresh: bool = False, meta: bool | None = None) -> None:
        """Tell an observer what the agent is doing, as it does it.

        Two phases per tool call — 'start' before it runs, 'end' after — so a
        watcher can print a handoff line BEFORE the specialist's own activity
        nests underneath it. 'answer' fires once, when a turn produces its
        final reply. Narration is decoration: every failure here is swallowed,
        because a broken display must never cost you a task.
        """
        if not self.on_event:
            return
        try:
            self.on_event({"phase": phase, "tool": tool, "args": args or {},
                           "result": result, "ok": not result.startswith(FAILED),
                           "meta": (tool in self._meta_names()) if meta is None else meta,
                           "depth": self._spawn_depth, "fresh": fresh})
        except Exception:
            pass

    # ---------------- the loop ----------------

    def act(self, task: str, fresh: bool = False):
        """One task, inside the running conversation.

        `fresh` isolates meta-work — a review, a draft — so it reasons about
        the session without becoming part of it.
        """
        self._fresh_turn = fresh
        # The meter resets with every task: turn-scoped counters, so what
        # comes back at the end of the turn is about THIS turn.
        self._turn_start = time.perf_counter()
        self._turn_calls = 0
        self._turn_cost = 0.0
        if self._spawn_depth == 0:
            self._asked[0] = 0      # a fresh budget per task, spent by whoever
                                    # ends up doing the work
        self._refresh()
        if not self.messages or self.summary != self._memory_at:
            # Read when a conversation starts, and again when older messages
            # leave it. In between, a changed prompt would only make the
            # provider charge for the whole conversation again.
            self._memory_shown, self._memory_at = self._memory(), self.summary
        self._choose(task, fresh)
        if fresh:
            messages: list[dict] = [{"role": "user", "content": task}]
        else:
            self.messages.append({"role": "user", "content": self._with_skills(task)})
            messages = self.messages
        calls: list[dict] = []
        for step in range(1, MAX_TOOL_ITERS + 1):
            self._refresh()
            reply = self._complete(self._build_system(), messages, self._tools_schema())
            if reply["stop_reason"] != "tool_use":
                # A turn cut off at the token cap has no usable answer; name
                # it so run() records the task as failed.
                if reply["stop_reason"] == "max_tokens" and not reply["content"]:
                    answer = f"{NO_ANSWER} — hit the {MAX_TOKENS} token cap mid-response]"
                else:
                    answer = reply["content"] or ""
                self._emit("answer", "", result=answer, fresh=fresh)
                if not fresh:
                    messages.append({"role": "assistant", "content": answer or "(no answer)"})
                    self._trim_conversation()
                    self._meter_note(messages)
                return answer, calls
            blocks = ([{"type": "text", "text": reply["content"]}] if reply["content"] else []) + [
                {"type": "tool_use", "id": c["id"], "name": c["name"], "arguments": c["arguments"]}
                for c in reply["tool_calls"]]
            messages.append({"role": "assistant", "content": blocks})
            tool_results = []
            meta = set(self._meta_names())
            for call in reply["tool_calls"]:
                name, args = call["name"], call["arguments"]
                self._emit("start", name, args, fresh=fresh)
                try:
                    # Two kinds of call, two ways to run them. A lever runs
                    # here on THIS object — which is why a method rewrite
                    # takes effect mid-flight. A grown tool runs in the
                    # sandbox subprocess, bound to its own shim instance.
                    if name in meta:
                        result = getattr(self, name)(**args)
                    elif name in self._live_tools() and name not in self._broken_tools:
                        self._hidden.discard(f"tool:{name}")     # known by name: it stays
                        result = self._run_sandboxed(name, args)
                    else:
                        result = f"{FAILED}no such tool: {name}.{self._why_missing(name)}"
                except Exception as e:
                    result = f"{FAILED}{type(e).__name__}: {e}"
                result = str(result)
                self._emit("end", name, args, result, fresh=fresh)
                calls.append({"tool": name, "ok": not result.startswith(FAILED),
                              "args": args, "result": result[:200]})
                tool_results.append({"type": "tool_result", "tool_use_id": call["id"],
                                      "content": result})
            tool_results[-1]["content"] += self._steps_note(MAX_TOOL_ITERS - step, fresh)
            messages.append({"role": "tool", "content": tool_results})
        if not fresh:
            self._trim_conversation()
            self._meter_note(messages)
        return f"{NO_ANSWER} — exceeded tool-use iteration budget]", calls

    @staticmethod
    def _steps_note(left: int, reviewing: bool) -> str:
        """What the model is told about its own limit. The loop stops at
        MAX_TOOL_ITERS whether or not the work is saved, so it has to hear
        that coming while there is still time to act on it."""
        if left == 1:
            return ("\n\n[This is your last step. Give your final answer now. "
                    "Nothing after it will run.]")
        if reviewing and left == MAX_TOOL_ITERS // 2:
            return (f"\n\n[{left} steps left in this review. Stop reading. Make the changes you "
                    f"already have a reason for, now, then say what changed.]")
        if left == MAX_TOOL_ITERS // 4:
            return f"\n\n[{left} steps left. Finish what matters most, then answer.]"
        return ""

    def _why_missing(self, name: str) -> str:
        """The name may be real but unreachable. Say so: a bare "no such tool"
        reads as "you imagined it", and the model loops."""
        entry = self._live_tools().get(name)
        if entry:
            return (f" Its file is there but will not load: {self._tool_path(name, entry)}. "
                    f"read_tool it, then fix the file or grow_tool it again under the same name.")
        owner = next((s for s in self.skills if name in self._skill_tools(s)), None)
        return f" It belongs to the skill '{owner}' — read_skill that first." if owner else ""

    def _meter_note(self, messages: list[dict]) -> None:
        """One meter line after every turn, the way a dashboard sits under a
        gauge: what the context holds now, what this turn cost, what the
        session has cost. The model reads it and decides whether its own
        context needs managing — the number is the prompt, the decision is
        the model's."""
        waited = time.perf_counter() - self._turn_start if self._turn_start else 0.0
        note = (f"[meter: context {len(self.messages)} messages · "
                f"turn {self._turn_calls} model calls · ${self._turn_cost:.4f} this turn · "
                f"${self.cost_usd:.4f} session · {waited:.0f}s this turn]")
        messages.append({"role": "user", "content": note})

    def _trim_conversation(self) -> None:
        """The last resort at the window edge — not a policy.

        The agent manages its own context with the compact lever. This only
        fires when the window would actually overflow — too many messages,
        or too many characters in them — and then it does the minimum: the
        oldest exchange leaves, whole (cutting mid-exchange would orphan a
        tool call), and is folded into the running note rather than deleted.
        A trim that loses data silently is the failure mode worse than the
        overflow it prevents."""
        def oversized() -> bool:
            return (len(self.messages) > WINDOW_MESSAGES
                    or sum(len(str(m["content"])) for m in self.messages) > WINDOW_CHARS)

        dropped: list[dict] = []
        while oversized() and self.messages:
            dropped.append(self.messages.pop(0))
            while self.messages and self.messages[0]["role"] != "user":
                dropped.append(self.messages.pop(0))
        if dropped:
            self._compact(dropped)

    def _compact(self, dropped: list[dict]) -> None:
        """Fold the exchanges that just left into the running summary.

        One model call, and it must never cost a turn: those messages are
        already out of the window by the time we get here, so a compaction
        that fails leaves a visible hole in the note rather than raising.
        Saying the hole is there beats pretending nothing was lost.
        """
        transcript = self._render(dropped)
        if not transcript.strip():
            return
        try:
            reply = self._complete(
                self.prompts["compact"].format(summary=self.summary or "(nothing yet)"),
                [{"role": "user", "content": transcript}])
            note = (reply["content"] or "").strip()
        except Exception:
            note = ""
        self.summary = note or (
            f"{self.summary}\n[{len(dropped)} earlier messages left the window and could "
            f"not be summarized — whatever was in them is gone]").strip()
        self._emit("end", "compact", {"messages": len(dropped), "note": self.summary},
                   f"summary now {len(self.summary)} chars", meta=True)

    @staticmethod
    def _render(messages: list[dict]) -> str:
        """A stretch of conversation as plain text, for a reader who gets the
        text and nothing else. Tool results are clipped — the compactor needs
        to see what a call came back with, not read all of it again."""
        out = []
        for m in messages:
            who, content = m["role"].upper(), m["content"]
            if m["role"] == "user" and not isinstance(content, str):
                content = content[0]["text"]     # what was asked, without the skill list
            if isinstance(content, str):
                out.append(f"{who}: {content}")
                continue
            for block in content:
                kind = block.get("type")
                if kind == "text":
                    out.append(f"{who}: {block['text']}")
                elif kind == "tool_use":
                    out.append(f"  tool {block['name']}"
                               f"({json.dumps(block.get('arguments', {}))[:200]})")
                elif kind == "tool_result":
                    out.append(f"  -> {str(block.get('content', ''))[:COMPACT_RESULT_CHARS]}")
        return "\n".join(out)

    # ---------------- traces ----------------

    def _record(self, task: str, calls: list[dict], output: str, success: bool) -> dict:
        """Append one trace. The full history is an append-only log on disk;
        only the recent tail rides along in the state file."""
        safe_calls = json.loads(self._redact(json.dumps(calls)))
        trace = {"task": self._redact(task), "output": self._redact(output),
                 "used": [c["tool"] for c in calls], "outcome": success,
                 "correction": None, "calls": safe_calls}
        if self._picked and task != "[maintenance]":
            trace["loaded"] = self._picked
        self.traces.append(trace)
        try:
            with open(os.path.join(self.workspace, "traces.jsonl"), "a") as f:
                f.write(json.dumps(trace) + "\n")
        except OSError:
            pass          # the log is for hindsight; never let it break a task
        return trace

    def _session_review(self, limit: int = REVIEW_WINDOW) -> str:
        """Render the recent session verbatim: each task, the tool calls it
        made, and the whole answer given. The inventory says what machinery
        you had; only the transcript shows whether the user was served by it —
        every correction, rephrase and repeat is in here. Nothing is cut
        unless it would overflow the window, and then the oldest exchanges
        leave first."""
        kept: list[str] = []
        room = WINDOW_CHARS
        recent = self._window(limit)
        for i, t in reversed(list(enumerate(recent, 1))):
            out = [f"--- exchange {i} ---", f"USER: {t['task']}"]
            if t.get("loaded"):
                out.append(f"  {self._loaded_line(t['loaded'])}")
            for c in t.get("calls", []):
                mark = "  [FAILED]" if not c["ok"] else ""
                out.append(f"  tool {c['tool']}({json.dumps(c['args'])}) -> {c['result']}{mark}")
            out.append(f"YOU: {t.get('output') or ''}")
            if t.get("correction"):
                out.append(f"  ** THE USER THEN CORRECTED YOU: {t['correction']}")
            text = "\n".join(out)
            room -= len(text)
            if room < 0:
                kept.append(f"({i} older exchanges did not fit; they are in traces.jsonl)")
                break
            kept.append(text)
        return "\n".join(reversed(kept)) or "(no session yet)"

    def _window(self, limit: int = REVIEW_WINDOW) -> list[dict]:
        """The traces a review covers: real exchanges, newest last. Its own
        maintenance turns are excluded — reviewing them would grade the
        grader, and every count here is meant to be about the work."""
        real = [t for t in self.traces if t["task"] != "[maintenance]"]
        return real[-limit:]

    def _reach(self, limit: int = REVIEW_WINDOW) -> tuple[dict[str, int], dict[str, int]]:
        """What you actually reached for across the window: how many times
        each tool was called, and how many times each skill was read. A count
        of zero is the interesting number in both — it means a capability you
        paid to build sat there while you worked around it."""
        tools: dict[str, int] = {}
        skills: dict[str, int] = {}
        for t in self._window(limit):
            for c in t.get("calls", []):
                tools[c["tool"]] = tools.get(c["tool"], 0) + 1
                if c["tool"] == "read_skill":
                    name = (c.get("args") or {}).get("name")
                    if name:
                        skills[name] = skills.get(name, 0) + 1
        return tools, skills

    def _self_inventory(self, limit: int = REVIEW_WINDOW) -> str:
        """Everything you are made of, laid out beside the transcript: every
        tool with what it claims and how often it earned a call, every skill
        with when it loads and how often it was read, and the full text of the
        prompts that wrote both.

        The transcript shows what happened. This shows what you had to work
        with while it happened, which is the only way to see the second kind
        of finding — not a call that went wrong, but a capability that was
        never reached for, or one that should exist and does not. Descriptions
        are given in full here; on a normal turn you only ever see the first
        line, so this is your one chance to notice that the rest of it lies.
        """
        tool_calls, skill_reads = self._reach(limit)
        out = [f"=== YOUR TOOLS ({len(self.manifest)}) — what each claims, and how often "
               f"you called it in this window ==="]
        for n, entry in self.manifest.items():
            tally = f"{tool_calls[n]}x" if tool_calls.get(n) else "NEVER CALLED"
            if n in self._broken_tools:
                tally += ", FILE WILL NOT LOAD"
            out.append(f"- {n} [{tally}] — {self._describe(entry) or '(no description)'}")
        if not self.manifest:
            out.append("(none — you have grown nothing yet)")
        in_skills = {t: s for s in self.skills for t in self._skill_tools(s)}
        builtin = sorted(((n, c) for n, c in tool_calls.items()
                          if n not in self.manifest and n not in in_skills),
                          key=lambda p: -p[1])
        if builtin:
            # How you spent your turns outside your own tools. Heavy bash
            # or raw-store use is a tool you never got around to growing.
            out.append("Built-in calls this window: " + ", ".join(f"{n} {c}x" for n, c in builtin))

        out.append(f"\n=== YOUR SKILLS ({len(self.skills)}) — when each loads, how often you "
                   f"read it in this window, and how often ever ===")
        for n, s in self.skills.items():
            tally = f"{skill_reads[n]}x" if skill_reads.get(n) else "NEVER READ HERE"
            out.append(f"- {n} [{tally}, {s.get('uses', 0)}x lifetime] — {s.get('when', '')}")
            for t in [t for t, owner in in_skills.items() if owner == n]:
                out.append(f"    tool {t} [{tool_calls.get(t, 0)}x]")
        if not self.skills:
            out.append("(none — every judgment you have made, you made from scratch)")

        out.append("\n=== THE SKILLS YOU OPENED, in full ===")
        for n in skill_reads:
            if n in self.skills:
                out.append(f"--- skill '{n}' ---\n{self.skills[n].get('body', '')}")
        out.append(f"\n=== YOUR MEMORY, memory.md ===\n{self._memory() or NO_MEMORY}")
        out.append("\n=== WHAT YOUR TOOLS STORED, memory.data ===\n"
                   f"{self._redact(self._raw_read()) or '(empty)'}")

        if self._picked or self._hidden:
            out.append("\nWith this many, a task starts with only the tools and skills whose "
                       "name and description matched it: the 'loaded by' lines above. A needed one "
                       "that was not loaded, or a find_tools call, means its description did not "
                       "say when it is needed. Fix the description.")
        out.append("\n=== YOUR PROMPTS, in full — the words that produced everything above. "
                   "A tool that came out badly is a 'draft' problem. A miss this review keeps "
                   "making is a 'review' problem. Fix the words, not the instance ===")
        for n, text in self.prompts.items():
            out.append(f"--- prompt '{n}' ({len(text)} chars) ---\n{text}")
        return "\n".join(out)

    def _act_review(self):
        """The periodic review: hand the model its own transcript AND its own
        inventory, then ask one question of it. Runs isolated, so it never
        joins the conversation."""
        prompt = self.prompts["review"]
        transcript, inventory = self._session_review(), self._self_inventory()
        if "{inventory}" not in prompt:
            # A review prompt written before the inventory existed still gets
            # it, appended to the transcript rather than silently dropped.
            transcript = f"{transcript}\n\n{inventory}"
        return self.act(
            prompt.format(REVIEW_WINDOW=REVIEW_WINDOW,
                          transcript=transcript, inventory=inventory),
            fresh=True)

    def review(self) -> dict:
        """Run the review immediately instead of waiting for the cadence."""
        self.tasks_since_maintenance = 0
        self.corrections_since_review = 0
        output, calls = self._act_review()
        self._record("[maintenance]", calls, output, not output.startswith(NO_ANSWER))
        return {"output": output, "calls": calls}

    def run(self, task: str, grader=None) -> dict:
        output, calls = self.act(task)
        success = grader(output) if grader else not output.startswith(NO_ANSWER)
        self._record(task, calls, output, success)
        if self._spawn_depth == 0:
            self.tasks_since_maintenance += 1
            # Cadence or signal: corrections pull the review forward.
            if (self.tasks_since_maintenance >= REVIEW_EVERY
                    or self.corrections_since_review >= CORRECTIONS_BEFORE_REVIEW):
                self.tasks_since_maintenance = 0
                self.corrections_since_review = 0
                mout, mcalls = self._act_review()
                self._record("[maintenance]", mcalls, mout, not mout.startswith(NO_ANSWER))
        return {"output": output, "success": success, "used": [c["tool"] for c in calls],
                "calls": calls}

    def feedback(self, correction: str) -> dict:
        """User correction — ground truth. Marks the last real trace failed
        and runs one reconciliation turn so the fix persists."""
        last = next((t for t in reversed(self.traces) if t["task"] != "[maintenance]"), None)
        prior = f"Task: {last['task']}" if last else "(no prior task)"
        if last:
            last["outcome"] = False
            last["correction"] = correction
        self.corrections_since_review += 1
        output, calls = self.act(
            f"CORRECTION from the user. {prior}\nThe user says: {correction}\n"
            f"This is ground truth. Fix whatever produced the error — stored memory, a tool, a specialist, "
            f"or your identity — so it stays fixed. Confirm what you changed.\n\n"
            f"Your recent history, for context:\n{self._session_review(10)}")
        self._record(f"[correction] {correction}", calls, output, True)
        return {"output": output, "calls": calls}

    # ---------------- persistence ----------------

    @staticmethod
    def _stamp_of(path: str) -> tuple[int, int] | None:
        """(mtime_ns, size) of a file, or None if it is not there."""
        try:
            st = os.stat(path)
        except OSError:
            return None
        return (st.st_mtime_ns, st.st_size)

    def save(self, path: str) -> None:
        # Only the recent tail of history lives here. The rest is already in
        # workspace/traces.jsonl, so state.json stays a roughly fixed size no
        # matter how many months this agent has been running.
        #
        # Staleness guard: this object loaded its copy at some point, and if
        # the file on disk has changed since — a second agent instance saved,
        # or a human or script edited it — writing would silently revert
        # whatever landed in the meantime. Keep their version next to the
        # state file instead of discarding it, then save this session's.
        if self._state_path == path and self._loaded_stamp is not None:
            if self._stamp_of(path) != self._loaded_stamp:
                backup = f"{path}.conflict-{time.strftime('%Y%m%d-%H%M%S')}"
                try:
                    shutil.copy2(path, backup)
                    kept = f"their version kept at {backup}; "
                except OSError:
                    kept = ""
                print(f"[state warning: {path} changed on disk since this session "
                      f"loaded it — {kept}saving this session's state over it]",
                      file=sys.stderr)
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            # Tools and skills are not here: they are files in the workspace,
            # written the moment they change.
            json.dump({"prompts": self.prompts,      # identity lives in here too
                        "overrides": {n: c for n, c in self.overrides.items()
                                      if n not in self._META_ROOT},  # rewritten methods of self
                        "skill_uses": {n: s["uses"] for n, s in self.skills.items()
                                       if s.get("uses")},
                        "team": self.team,
                        "since_review": self.tasks_since_maintenance,
                        "corrections_since_review": self.corrections_since_review,
                        "traces": self.traces[-TRACES_IN_STATE:]}, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        # Re-stamp: this process just wrote the file, so its own next save
        # must not mistake this write for an external change.
        self._state_path = path
        self._loaded_stamp = self._stamp_of(path)

    def load(self, path: str):
        with open(path) as f:
            data = json.load(f)
        self._state_path = path
        self._loaded_stamp = self._stamp_of(path)
        moved = self._move_into_files(path, data)
        self.skills = {n: {"uses": uses} for n, uses in data.get("skill_uses", {}).items()}
        self._active_skills = set()
        self._refresh()
        # This file is the only place the words live. setup.sh put them here on
        # install; every edit since is the agent's own. Nothing overlays a
        # default on top, because there is no default to overlay.
        self.prompts = data.get("prompts", {})
        # Rewritten methods, rebound the same way assign_method bound them:
        # the instance takes the new function, so the rewrite is live the
        # moment the object comes back. An override that no longer compiles
        # is skipped, never fatal — the stock method stands until it is fixed.
        self.overrides = {}
        rewritten = {n: self._code(e) for n, e in
                     registry.read_tools(os.path.join(self.tools_dir, "builtin")).items()}
        for name, code in {**(data.get("overrides") or {}), **rewritten}.items():
            try:
                ns: dict = {}
                exec(compile(code, "<override>", "exec"), ns)
                self._bind(name, ns[name])
                self.overrides[name] = code
            except Exception as e:
                print(f"[skipped the rewrite of {name}: {type(e).__name__}: {e}]", file=sys.stderr)
        if "identity" in data:          # state written before identity moved in
            self.prompts["identity"] = data["identity"]
        self.team = data.get("team", {})
        self.traces = data.get("traces", [])[-TRACES_IN_STATE:]
        # The conversation is deliberately NOT restored, and neither is the
        # compacted note of it — that note IS the conversation, in shorter
        # form. A restart is a clean slate for the thread; what persists is
        # what was learned — tools, skills, memory, identity.
        self.messages = []
        self.summary = ""
        self.tasks_since_maintenance = data.get("since_review", 0)
        self.corrections_since_review = data.get("corrections_since_review", 0)
        if moved:
            self.save(path)

    def _move_into_files(self, path: str, data: dict) -> bool:
        """A state file from before tools and skills were files: write them out
        once, keeping a copy of the old state. A file that is already there is
        never overwritten. Names in `data` are updated to match."""
        overrides = data.get("overrides") or {}
        tools = data.get("manifest") or {}
        skills = data.get("skills") or {}
        rewritten = {n: c for n, c in overrides.items() if n in self._META_ROOT}
        if not (tools or skills or rewritten):
            return False
        backup = f"{path}.before-files.bak"
        if not os.path.exists(backup):
            shutil.copy2(path, backup)

        have = registry.read_tools(self.tools_dir)
        for name, entry in tools.items():
            if name.isidentifier() and name not in have and name not in self._META_ROOT:
                registry.write_tool(self.tools_dir, name, {
                    "code": self._code(entry), "description": self._describe(entry)})
        builtin = os.path.join(self.tools_dir, "builtin")
        have = registry.read_tools(builtin)
        for name, code in rewritten.items():
            if name not in have:
                registry.write_tool(builtin, name, {"code": code})
            del overrides[name]
        # A skill's name becomes a folder, so spaces and the like turn into dashes.
        renamed = {n: _re.sub(r"[^A-Za-z0-9_-]+", "-", n).strip("-_")[:64] or "skill"
                   for n in skills}
        existing = registry.read_skills(self.skills_dir)
        for name, skill in skills.items():
            if renamed[name] not in existing:
                registry.write_skill(self.skills_dir, renamed[name],
                                     skill.get("when", ""), skill.get("body", ""))
        data["skill_uses"] = {renamed[n]: s.get("uses", 0) for n, s in skills.items()}
        for spec in (data.get("team") or {}).values():
            spec["skills"] = [renamed.get(n, n) for n in spec.get("skills", [])]
        print(f"[tools and skills are files now: moved {len(tools)} tool(s) and {len(skills)} "
              f"skill(s) into {self.library}; the old state is kept at {backup}]", file=sys.stderr)
        return True


for _name in SelfBuildingAgent._META_ROOT:
    # tools/<name>.py defines one function called <name>. On the class it is a
    # method like any other: callable, readable, and rewritable.
    setattr(SelfBuildingAgent, _name, getattr(import_module(f"tools.{_name}"), _name))


# ---------------- narration for the REPL ----------------

# What each lever looks like when you watch it happen. The point is that
# building a tool, writing a note and promoting a specialist are all visibly
# ordinary moves — not hidden machinery.
_ACTIVITY = {
    "bash":                ("$", "ran"),
    "grow_tool":           ("✎", "built a tool"),
    "read_tool":           ("↳", "read a tool"),
    "grow_skill":          ("✎", "wrote a note"),
    "read_skill":          ("↳", "read a note"),
    "forget_skill":        ("✗", "dropped a note"),
    "forget_tool":         ("✗", "dropped a tool"),
    "update_identity":     ("⟲", "rewrote itself"),
    "read_prompt":         ("↳", "read a prompt"),
    "assign_method":       ("⟲", "reassigned a method"),
    "read_method":         ("↳", "read a method"),
    "survey":              ("⌕", "read all of"),
    "compact":             ("⇲", "compacted"),
    "status":              ("◷", "read the meter"),
    "update_prompt":       ("⟲", "rewrote a prompt"),
    "create_specialist":   ("⚑", "new specialist"),
    "call_specialist":     ("→", "handed off to"),
    "dissolve_specialist": ("✗", "dissolved"),
    "spawn_agent":         ("→", "sub-agent"),
    "pick":                ("⌕", "picked"),
    "find_tools":          ("⌕", "looked for"),
}
# These two run a whole other agent. Announce them BEFORE they run, so that
# agent's own activity reads as nested underneath.
_HANDOFF = ("call_specialist", "spawn_agent")

# Colour says WHAT KIND of thing a name is, so a tool never reads as a note.
_ANSI = {"tool": "36", "skill": "32", "prompt": "35", "team": "33",
         "store": "34", "ok": "32", "bad": "31", "dim": "2"}
_KIND = {"bash": "tool", "grow_tool": "tool", "read_tool": "tool",
         "forget_tool": "tool",
         "grow_skill": "skill", "read_skill": "skill", "forget_skill": "skill",
         "read_prompt": "prompt", "update_prompt": "prompt", "update_identity": "prompt",
         "assign_method": "prompt", "read_method": "prompt",
         "pick": "store", "find_tools": "store", "survey": "store", "compact": "prompt", "status": "store",
         "create_specialist": "team", "call_specialist": "team",
         "dissolve_specialist": "team", "spawn_agent": "team"}


def _painter():
    """Colour only when a human is watching. Pipes and NO_COLOR opt out, so
    redirected output stays free of escape codes."""
    if os.environ.get("NO_COLOR") or not sys.stdout.isatty():
        return lambda text, kind: text
    return lambda text, kind: f"\033[{_ANSI[kind]}m{text}\033[0m"


def _cell(text: str, width: int, kind: str, paint) -> str:
    """Paint the text, pad with the PLAIN width — escape codes are invisible
    to the eye but not to str.ljust."""
    return paint(text, kind) + " " * max(0, width - len(text))


def _one_line(text, limit: int) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[:limit - 1] + "…"


def _described(result: str) -> str:
    """read_tool and read_skill both answer '<name> — <description>' on line
    one, then the body. The description is the part worth showing."""
    head = (result or "").split("\n", 1)[0]
    return head.split(" — ", 1)[1] if " — " in head else ""


def _columns(tool: str, args: dict, result: str) -> tuple[str, str]:
    """(what it acted on, what that is) — the two right-hand columns."""
    name = _one_line(args.get("name") or "", 22)
    if tool == "grow_tool":
        m = _re.match(r"Grew (\w+)", result)          # the harness names it back
        return (m.group(1) if m else "?"), _one_line(args.get("description"), 44)
    if tool == "grow_skill":
        return name, _one_line(args.get("when_to_use"), 44)
    if tool in ("read_skill", "read_tool"):
        return name, _one_line(_described(result), 44)
    if tool == "pick":
        names = args["tools"] + args["skills"] + args.get("later", [])
        return f"{len(names)} of {args['of']} ({args['by']})", \
            _one_line(args.get("problem") or ", ".join(names), 44)
    if tool == "find_tools":
        return _one_line(args.get("query"), 22), _one_line(
            ", ".join(_re.findall(r"^- \w+ ([\w-]+)", result, _re.M)) or result, 44)
    if tool == "bash":
        # The command is the readable part, and its first line usually says
        # what it is for. The return is whatever it chose to print.
        return _one_line(args.get("command"), 22), _one_line(result, 44)
    if tool == "assign_method":
        return name, ""
    if tool == "compact":
        return f"{args.get('exchanges', 1)} exchange(s)", _one_line(args.get("note"), 44)
    if tool == "survey":
        return _one_line(args.get("source") or "memory", 22), \
            _one_line(args.get("question"), 44)
    if tool == "create_specialist":
        return name, _one_line(args.get("description"), 44)
    if tool == "call_specialist":
        return name, _one_line(args.get("task"), 44)
    if tool == "spawn_agent":
        return "one-off", _one_line(args.get("task"), 44)
    if tool == "update_identity":
        return f"{len(args.get('new_identity') or '')} chars", ""
    return name, ""


def _call_args(args: dict) -> str:
    """A grown tool's call, the way you'd say it out loud. Values get room to
    stay whole — a filename cut in half tells you nothing."""
    vals = [_one_line(v, 26) for v in args.values() if v not in (None, "", [], {})]
    return ", ".join(vals)


def _reporter():
    """Print what the agent is doing, while it does it.

    Returns a callback for SelfBuildingAgent.on_event. Specialists and
    sub-agents share the same callback and report their own depth, so their
    work indents under the handoff that started it.
    """
    was_fresh = [False]
    paint = _painter()

    def report(ev: dict) -> None:
        fresh = ev["fresh"]
        if fresh and not was_fresh[0]:
            print(paint("  ┌── reviewing its own work " + "─" * 44, "dim"), flush=True)
        was_fresh[0] = fresh
        # A rail down the left edge so the review reads as one block, plainly
        # separate from the task you actually asked for.
        pad = "  " + (paint("│ ", "dim") if fresh else "") + "  " * ev["depth"]

        if ev["phase"] == "answer":
            if fresh and ev["depth"] == 0:
                print(paint("  └── done reviewing", "dim") + "\n", flush=True)
                return
            print(f"{pad}{paint('✓ answered', 'ok')}", flush=True)
            # Say it the moment it exists. The maintenance review runs inside
            # the same run() call, and printing after it made a one-call task
            # look like a twenty-call one.
            if ev["depth"] == 0:
                print("\n" + (ev["result"] or "(no answer)") + "\n", flush=True)
            return

        tool, handoff = ev["tool"], ev["tool"] in _HANDOFF
        failed = ev["phase"] == "end" and not ev["ok"]
        if tool == "ask_user" and not failed:
            return              # the question drew its own block, and its own answer
        if not failed and (ev["phase"] == "start") != handoff:
            return                                    # otherwise each call prints once

        if failed:
            mark, verb, subject, kind = "✗", "failed", _one_line(tool, 22), "bad"
            tail = _one_line(ev["result"][len(FAILED):], 44)
        elif ev["meta"]:
            mark, verb = _ACTIVITY.get(tool, ("·", tool))
            subject, tail = _columns(tool, ev["args"], ev["result"])
            kind = _KIND.get(tool, "tool")
        else:
            # A tool it grew, doing its job. What it was called WITH is the
            # readable part; the raw return is usually a wall of JSON.
            mark, verb, subject, kind = "▸", "ran it", _one_line(tool, 22), "tool"
            inputs = _one_line(_call_args(ev["args"]), 26)
            tail = (inputs + " " * max(0, 28 - len(inputs))
                    + paint("→  " + _one_line(ev["result"], 22), "dim"))
        print((f"{pad}{paint(f'{mark} {verb:<17}', 'dim')}"
               f"{_cell(subject, 24, kind, paint)}{tail}").rstrip(), flush=True)

    return report


# ---------------- asking, at the terminal ----------------

_ESCAPE_HATCH = ("Something else", "say it in your own words")


def _read_key() -> str:
    """One keypress, unbuffered. 'up' | 'down' | 'enter' | 'esc' | 'space' |
    the character itself. Raises KeyboardInterrupt on ctrl-C, as usual.

    Raw mode is entered and left around a single read, so a question never
    leaves the terminal in a strange state if the turn dies mid-choice.
    """
    import select
    import termios
    import tty
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        # os.read, never sys.stdin.read — a buffered read swallows the rest of
        # an arrow sequence into Python's own buffer, where select cannot see
        # it, and every arrow then arrives as a bare ESC.
        data = os.read(fd, 8)
        if data == b"\x1b" and select.select([fd], [], [], 0.05)[0]:
            data += os.read(fd, 7)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
    if data in (b"\x1b[A", b"\x1bOA"):
        return "up"
    if data in (b"\x1b[B", b"\x1bOB"):
        return "down"
    if data == b"\x03":
        raise KeyboardInterrupt
    if not data or data[:1] == b"\x1b":
        return "esc"                      # a bare ESC, or the terminal closed
    ch = data.decode("utf-8", "ignore")[:1]
    return {"\r": "enter", "\n": "enter", " ": "space"}.get(ch, ch)


def _asker():
    """Ask the person one multiple-choice question, in place, and return what
    they said (empty string = they'd rather it decided).

    Returns a callback for SelfBuildingAgent.ask_human. The block redraws over
    itself while they move, then collapses to a single line once they've
    chosen — so the scrollback keeps the decision and not the menu.
    """
    paint = _painter()

    def draw(q, options, cursor, picked, multi, width) -> list[str]:
        head = _one_line(q["header"], 40)
        lines = [paint("  ┌ ", "dim") + paint(head, "team")
                 + paint(" " + "─" * max(0, width - len(head) - 7), "dim")]
        for line in textwrap.wrap(q["question"], max(20, width - 6)) or [""]:
            lines.append(paint("  │ ", "dim") + line)
        lines.append(paint("  │", "dim"))
        labels = [(("[x] " if i in picked else "[ ] ") if multi else "") + label
                  for i, (label, _) in enumerate(options)]
        column = min(max(len(x) for x in labels) + 3, 46)
        room = width - column - 9        # what is left for the descriptions
        for i, ((_, detail), label) in enumerate(zip(options, labels)):
            here = i == cursor
            cell = label + " " * max(2, column - len(label))
            # On a narrow terminal the choices themselves win the space. Half a
            # description is worse than none — it reads as a different reason.
            tail = _one_line(detail, room) if room >= 18 else ""
            lines.append((paint("  │ ", "dim")
                          + paint("❯ " if here else "  ", "ok")
                          + (paint(cell, "team") if here else cell)
                          + (paint(tail, "dim") if tail else "")).rstrip())
        hint = ("↑↓ move · space pick · enter confirm · esc it decides" if multi
                else "↑↓ move · 1-9 jump · enter choose · esc it decides")
        lines.append(paint("  └ " + _one_line(hint, width - 4), "dim"))
        return lines

    def erase(height: int) -> None:
        """Take the menu back off the screen. Once it is answered it is noise,
        and a session full of spent menus is unreadable."""
        sys.stdout.write(f"\033[{height}A" + "\033[2K\n" * height + f"\033[{height}A")
        sys.stdout.flush()

    def note(header: str, answer: str) -> None:
        """What is left behind: one line, the same shape as everything else the
        agent reports doing."""
        print("  " + paint(f"? {'asked':<17}", "dim")
              + _cell(_one_line(answer or "(left to it)", 22), 24, "team", paint)
              + paint(_one_line(header, 44), "dim"), flush=True)

    def choose(q, options, multi, width) -> str:
        cursor, picked, height = 0, set[int](), 0
        while True:
            lines = draw(q, options, cursor, picked, multi, width)
            sys.stdout.write(("\033[%dA" % height if height else "")
                             + "".join("\033[2K" + ln + "\n" for ln in lines))
            sys.stdout.flush()
            height = len(lines)
            try:
                key = _read_key()
            except KeyboardInterrupt:
                key = "esc"     # the reflex for "stop asking me" is ctrl-C as
                                # often as esc, and it must not cost the turn
            if key in ("up", "down"):
                cursor = (cursor + (1 if key == "down" else -1)) % len(options)
            elif key.isdigit() and 1 <= int(key) <= len(options):
                cursor = int(key) - 1
                if not multi:
                    key = "enter"
            if key == "space" and multi:
                picked.symmetric_difference_update({cursor})
            elif key == "esc":
                erase(height)
                note(q["header"], "")
                return ""
            elif key == "enter":
                chosen = sorted(picked) if multi and picked else [cursor]
                erase(height)
                if chosen == [len(options) - 1] and not multi:      # the escape hatch
                    typed = input("  " + paint("in your own words: ", "dim")).strip()
                    sys.stdout.write("\033[1A\033[2K")              # take the prompt back
                    note(q["header"], typed)
                    return typed
                answer = ", ".join(options[i][0] for i in chosen)
                note(q["header"], answer)
                return answer

    def ask(q: dict) -> str:
        options = list(q["options"]) + ([] if q["allow_multiple"] else [_ESCAPE_HATCH])
        width = min(shutil.get_terminal_size((88, 24)).columns - 2, 96)
        try:
            return choose(q, options, q["allow_multiple"], width)
        except (ImportError, OSError, ValueError):
            # No raw terminal here (Windows, an odd pty). Fall back to the
            # plainest thing that works everywhere.
            print(f"\n  {q['header']}: {q['question']}")
            for i, (label, detail) in enumerate(options, 1):
                print(f"    {i}. {label}" + (f"   — {detail}" if detail else ""))
            typed = input("  number, your own answer, or blank to let it decide: ").strip()
            if typed.isdigit() and 1 <= int(typed) <= len(options):
                return "" if int(typed) == len(options) else options[int(typed) - 1][0]
            return typed

    return ask


# ---------------- REPL ----------------

def _main():
    import argparse
    import getpass
    p = argparse.ArgumentParser()
    p.add_argument("--allow-network", action="store_true")
    p.add_argument("--allow-spawn", action="store_true")
    # Anchored to the directory this file lives in, not to wherever you happen
    # to be standing. The agent IS its state file, so the two travel together:
    # move the folder, run it from anywhere, call it through a symlink or an
    # alias — it still finds itself. A path passed explicitly is yours and is
    # resolved against your shell's cwd, the way every other CLI behaves.
    p.add_argument("--workspace", default=os.path.join(_HERE, "agent_workspace"))
    p.add_argument("--state", default=os.path.join(_HERE, "agent_state.json"))
    p.add_argument("--provider", default="anthropic", help="anything llm.py supports")
    p.add_argument("--model", default=None, help="defaults to the provider's default_model")
    p.add_argument("--quiet", action="store_true", help="hide the live activity lines")
    p.add_argument("--no-questions", action="store_true",
                   help="never stop to ask you anything — it decides everything itself")
    p.add_argument("--picker", choices=("auto", "jev", "words", "off"), default="auto",
                   help="who picks the tools and skills for each task once there are many: "
                        "auto is jev if TYPESAFE_API_KEY is set, else words; off loads all")
    args = p.parse_args()
    typesafe_key = os.environ.get("TYPESAFE_API_KEY") or None
    if args.picker == "jev" and not typesafe_key:
        sys.exit("--picker jev needs TYPESAFE_API_KEY in .env")

    # One agent at a time. Two REPL processes each hold an in-memory copy of
    # the state and whoever saves last wins — the loser silently reverts the
    # winner's growth. Hold an exclusive lock on the state file for the life
    # of the session; a second instance exits instead of racing. The OS drops
    # the lock when a process dies, so a crashed session never locks anyone
    # out for good.
    lock_path = args.state + ".lock"
    lock_fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit(f"another agent instance is already running against {args.state} — "
                 f"wait for it to exit, then try again")

    agent = SelfBuildingAgent(workspace=args.workspace,
                                allow_network=args.allow_network, allow_spawn=args.allow_spawn,
                                provider=args.provider, model=args.model)
    if args.picker != "off":
        agent.picker = Picker(None if args.picker == "words" else typesafe_key)
    if not args.quiet:
        agent.on_event = _reporter()
    # Only offer the question lever when there is a person on the other end of
    # it. Piped in, or told not to, it is not in the schema at all.
    if not args.no_questions and sys.stdin.isatty():
        agent.ask_human = _asker()
    try:
        model = agent._client()      # fails fast on a missing key or bad provider
    except Exception as e:
        sys.exit(f"could not load provider '{args.provider}': {e}")
    # The state file is not optional any more: it holds the words, so without it
    # there is no agent to run. setup.sh writes it, which is why this can simply
    # say so rather than invent a stand-in.
    if not os.path.exists(args.state):
        sys.exit(f"no {args.state} — run {os.path.join(_HERE, 'setup.sh')} once, "
                 f"then `python3 agent.py`.")
    agent.load(args.state)
    missing = [k for k in REQUIRED_PROMPTS if not agent.prompts.get(k)]
    if missing:
        sys.exit(f"{args.state} is missing the {missing} prompt(s). Restore them in that "
                 f"file, or move it aside and re-run {os.path.join(_HERE, 'setup.sh')} "
                 f"for a fresh agent.")
    def count(n, thing):
        return f"{n} {thing}{'' if n == 1 else 's'}"
    print(f"[loaded: {count(len(agent.manifest), 'tool')}, "
          f"{count(len(agent.skills), 'skill')}, team of {len(agent.team)}, "
          f"identity {len(agent.identity)} chars]")
    chooser = ("off" if not agent.picker else "jev" if agent.picker.api_key else "word match")
    print(f"[{args.provider} · {model.model_name} · picker: {chooser}, "
          f"above {PICK_ABOVE} tools and skills]")
    print("[!secret NAME | !secrets | !fb <text> | review | new | tools | skills | skill <name> "
          "| team | identity | raw | history | cost | exit]\n")

    while True:
        try:
            task = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not task:
            continue
        low = task.lower()
        if low in ("exit", "quit"):
            break
        if low.startswith("!secret "):
            name = task.split(None, 1)[1].strip().upper().replace(" ", "_")
            agent.secret_store(name, getpass.getpass(f"value for {name} (hidden, local-only): "))
            print(f"[stored {name} — grown code reads it via self._secret('{name}')]")
            continue
        if low == "!secrets":
            print("stored:", ", ".join(agent.secret_names()) or "(none)")
            continue
        if low.startswith("!fb "):
            out = agent.feedback(task[4:].strip())["output"]
            if not agent.on_event:            # the narrator already said it
                print(out)
            agent.save(args.state)
            continue
        if low in ("new", "clear"):
            agent.messages = []
            agent.summary = ""
            agent._active_skills.clear()
            agent._hidden, agent._picked = set(), None
            agent.save(args.state)
            print("  [conversation cleared — tools, skills and memory kept]")
            continue
        if low == "review":
            print(agent.review()["output"])
            agent.save(args.state)
            continue
        if low == "history":
            print(agent._session_review(40))
            continue
        if low == "cost":
            print(f"  ${agent.cost_usd:.4f} this session")
            continue
        if low == "tools":
            agent._refresh()
            agent._hidden = set()
            agent._tools_schema()             # finds the files that will not load
            for n in sorted(agent.manifest):
                owner = next((sn for sn, s in agent.team.items() if n in s["tools"]), None)
                print(f"  - {n}" + (f"  [owned by {owner}]" if owner else "")
                      + ("  [file will not load]" if n in agent._broken_tools else ""))
            continue
        if low == "skills":
            agent._refresh()
            for n, s in agent.skills.items():
                owner = next((sn for sn, sp in agent.team.items()
                              if n in sp.get("skills", [])), None)
                print(f"  - {n}: {s['when']} ({len(s['body'])} chars, read {s.get('uses', 0)}x)"
                      + (f"  [owned by {owner}]" if owner else ""))
            if not agent.skills:
                print("  (no skills written yet)")
            continue
        if low.startswith("skill "):
            agent._refresh()
            print(agent.read_skill(task.split(None, 1)[1].strip()))
            continue
        if low == "team":
            for n, s in agent.team.items():
                print(f"  - {n}: {s['description']} ({len(s['tools'])} tools)")
            if not agent.team:
                print("  (no specialists yet)")
            continue
        if low == "identity":
            agent._refresh()
            print(agent._build_system())
            continue
        if low == "raw":
            print(agent._raw_read() or "(empty)")
            continue
        try:
            wall, calls, waiting = time.perf_counter(), agent.model_calls, agent.model_seconds
            answer = agent.run(task)["output"]
            # The meter, the way it rides in the window: one line of where
            # things stand, printed the moment the answer exists.
            if agent.on_event:
                # The narrator already said the answer, mid-turn. All that's
                # left is the footer: model time vs total time is the whole
                # diagnosis — if they're close, the turn is generation-bound.
                wall = time.perf_counter() - wall
                waiting = agent.model_seconds - waiting
                print(f"  · {agent.model_calls - calls} model calls · {waiting:.1f}s "
                      f"waiting on the model · {wall:.1f}s total")
            else:
                print(answer)
            print(agent.status())
        except Exception as e:
            # A provider error should cost you one turn, not the session.
            print(f"[call failed: {type(e).__name__}: {str(e)[:300]}]")
            if "not_found" in str(e) or "404" in str(e):
                print(f"[the model '{model.model_name}' is unknown to this provider — "
                      f"try --model <id>]")
        agent.save(args.state)

    agent.save(args.state)
    model.close()
    print(f"\n[saved to {args.state} · ${agent.cost_usd:.4f} spent]")


if __name__ == "__main__":
    _main()
