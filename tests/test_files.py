"""Tools and skills live in files; everything the agent could do, it still does."""
import json
from pathlib import Path

import pytest

from agent import FAILED, SelfBuildingAgent

PROMPTS = json.loads(Path("defaults.json").read_text())["prompts"]
DOUBLE = 'def double(self, value: int) -> int:\n    """Double it."""\n    return value * 2'


class ScriptedClient:
    """Plays back replies and keeps what the model was shown each time."""

    def __init__(self, *replies: object) -> None:
        self.replies = list(replies)
        self.seen: list[dict] = []

    def complete(self, system: str, messages: list, tools: list | None = None,
                 **_: object) -> dict:
        self.seen.append({"system": system, "messages": json.loads(json.dumps(messages)),
                          "tools": [t["name"] for t in tools or []]})
        reply = self.replies.pop(0)
        if callable(reply):
            reply = reply()
        calls = [] if isinstance(reply, str) else [
            {"id": f"c{i}", "name": n, "arguments": a} for i, (n, a) in enumerate(reply)]
        return {"content": reply if isinstance(reply, str) else "", "tool_calls": calls,
                "stop_reason": "tool_use" if calls else "end_turn", "cost_usd": 0.0}


def draft(name: str, code: str, description: str = "A tool.") -> str:
    return json.dumps({"name": name, "description": description, "code": code})


def make(tmp_path: Path, *replies: object) -> SelfBuildingAgent:
    agent = SelfBuildingAgent(client=ScriptedClient(*replies), workspace=str(tmp_path / "ws"))
    agent.prompts = dict(PROMPTS)
    return agent


def reopen(tmp_path: Path, state: Path, *replies: object) -> SelfBuildingAgent:
    agent = make(tmp_path, *replies)
    agent.load(str(state))
    return agent


def test_growth_is_written_as_files_and_not_to_json(tmp_path: Path) -> None:
    agent = make(tmp_path, draft("double", DOUBLE, "Doubles."))
    agent.grow_tool("double a number")
    agent.grow_skill("brief", "when writing", "Use fewer words.")
    state = tmp_path / "agent_state.json"
    agent.save(str(state))

    assert "def double" in (tmp_path / "ws/tools/double.py").read_text()
    assert "Use fewer words." in (tmp_path / "ws/skills/brief/SKILL.md").read_text()
    assert not {"manifest", "skills"} & set(json.loads(state.read_text()))
    assert "Use fewer words." not in state.read_text()


def test_a_new_session_starts_with_prompt_skills_tools_and_history(tmp_path: Path) -> None:
    agent = make(tmp_path, draft("double", DOUBLE), "hello")
    agent.update_identity("You are Ada.")
    agent.grow_tool("double a number")
    agent.grow_skill("brief", "when writing", "Use fewer words.")
    agent.read_skill("brief")
    agent.run("say hello")
    state = tmp_path / "agent_state.json"
    agent.save(str(state))

    loaded = reopen(tmp_path, state, "ok")
    loaded.run("again")

    shown = loaded.client.seen[0]
    assert "You are Ada." in shown["system"]
    assert "- brief: when writing" in shown["system"]
    assert {"bash", "double"} <= set(shown["tools"])
    assert [t["task"] for t in loaded.traces] == ["say hello", "again"]
    assert loaded.skills["brief"]["uses"] == 1


def test_files_written_with_bash_are_live_on_the_next_step(tmp_path: Path) -> None:
    write = ("mkdir -p tools skills/tidy && printf 'def three(self) -> int:\\n    return 3\\n' "
             "> tools/three.py && printf -- '---\\nname: tidy\\ndescription: when messy\\n---\\n"
             "Sort it.' > skills/tidy/SKILL.md")
    agent = make(tmp_path, [("bash", {"command": write})], [("three", {})], "done")

    result = agent.run("make a tool")

    assert result["calls"][1]["result"] == "3"
    assert "- tidy: when messy" in agent.client.seen[1]["system"]


def test_hand_edit_is_used_without_a_restart(tmp_path: Path) -> None:
    agent = make(tmp_path, draft("double", DOUBLE), [("double", {"value": 4})], "done")
    agent.grow_tool("double a number")
    path = tmp_path / "ws/tools/double.py"
    path.write_text(path.read_text().replace("* 2", "* 100"))

    assert agent.run("double 4")["calls"][0]["result"] == "400"


def test_tool_files_may_use_imports_helpers_and_their_own_path(tmp_path: Path) -> None:
    agent = make(tmp_path, [("area", {"r": 1})], "done")
    tools = tmp_path / "ws/tools"
    tools.mkdir()
    (tools / "area.py").write_text(
        "import math\nfrom pathlib import Path\n\nSCALE = 2\n\ndef _twice(x):\n    return x * SCALE\n\n"
        "def area(self, r: int, places: int = SCALE) -> str:\n"
        "    return f'{round(_twice(math.pi * r), places)} {Path(__file__).name}'\n")

    assert agent.run("area")["calls"][0]["result"] == "6.28 area.py"


def test_one_broken_file_does_not_stop_the_others(tmp_path: Path) -> None:
    agent = make(tmp_path, [("double", {"value": 4}), ("bad", {})], "done")
    tools = tmp_path / "ws/tools"
    tools.mkdir()
    (tools / "double.py").write_text(DOUBLE)
    (tools / "bad.py").write_text("def bad(self:\n")

    calls = agent.run("go")["calls"]

    assert calls[0]["result"] == "8"
    assert not calls[1]["ok"]
    told = agent.client.seen[1]["messages"][-1]["content"][1]["content"]   # in full, not the log's cut
    assert told.startswith(FAILED) and "tools/bad.py" in told
    assert "bad" not in agent.client.seen[0]["tools"]


def test_skill_tools_arrive_with_read_skill(tmp_path: Path) -> None:
    agent = make(tmp_path, [("rate", {})], [("read_skill", {"name": "pricing"})],
                 [("rate", {})], "done")
    agent.grow_skill("pricing", "when pricing", "Check the rate.")
    folder = tmp_path / "ws/skills/pricing"
    (folder / "tools").mkdir()
    (folder / "table.md").write_text("7")
    (folder / "tools/rate.py").write_text(
        "from pathlib import Path\n\ndef rate(self) -> str:\n"
        "    return (Path(__file__).parents[1] / 'table.md').read_text()\n")

    calls = agent.run("price it")["calls"]

    assert calls[0]["result"].startswith(FAILED) and "read_skill" in calls[0]["result"]
    assert calls[2]["result"] == "7"
    assert [("rate" in s["tools"]) for s in agent.client.seen] == [False, False, True, True]
    loaded = agent.client.seen[2]["messages"][-1]["content"][0]["content"]
    assert "Check the rate." in loaded and "table.md" in loaded and str(folder) in loaded


def test_names_that_cannot_be_files_are_refused(tmp_path: Path) -> None:
    agent = make(tmp_path, draft("bash", "def bash(self) -> str:\n    return ''"))

    assert "built-in" in agent.grow_tool("replace bash")
    assert agent.grow_skill("../../escape", "x", "y").startswith(FAILED)
    assert not (tmp_path / "ws/tools/bash.py").exists()
    assert not (tmp_path / "escape").exists()


def test_forgetting_removes_the_files(tmp_path: Path) -> None:
    agent = make(tmp_path, draft("double", DOUBLE))
    agent.grow_tool("double a number")
    agent.grow_skill("brief", "when writing", "Use fewer words.")

    agent.forget_tool("double")
    agent.forget_skill("brief")

    assert not (tmp_path / "ws/tools/double.py").exists()
    assert not (tmp_path / "ws/skills/brief").exists()


def test_rewritten_builtin_tool_is_a_file_and_rewritten_method_stays_in_state(
    tmp_path: Path,
) -> None:
    agent = make(tmp_path)
    agent.assign_method("status", "def status(self) -> str:\n    return 'custom'")
    agent.assign_method("review", "def review(self) -> dict:\n    return {'output': 'mine'}")
    state = tmp_path / "agent_state.json"
    agent.save(str(state))

    assert list(json.loads(state.read_text())["overrides"]) == ["review"]
    assert (tmp_path / "ws/tools/builtin/status.py").exists()
    loaded = reopen(tmp_path, state)
    assert loaded.status() == "custom"
    assert loaded.review() == {"output": "mine"}


def test_builtin_source_can_be_read_edited_and_assigned_back(tmp_path: Path) -> None:
    agent = make(tmp_path)
    source = agent.read_method("forget_skill").split("\n\n", 1)[1]

    agent.assign_method("forget_skill", source.replace("no skill named", "never heard of"))

    assert agent.forget_skill("x") == f"{FAILED}never heard of 'x'."


# ---------------- specialists ----------------

def test_specialist_config_reaches_the_child_agent_after_a_restart(tmp_path: Path) -> None:
    agent = make(tmp_path, draft("double", DOUBLE))
    agent.grow_tool("double a number")
    agent.grow_skill("brief", "when writing", "Use fewer words.")
    agent.grow_skill("other", "never", "Not for George.")
    agent.create_specialist("george", "You are George.", ["double"], "does maths", ["brief"])
    state = tmp_path / "agent_state.json"
    agent.save(str(state))

    root = reopen(
        tmp_path, state,
        [("call_specialist", {"name": "george", "task": "double 4"})],
        [("double", {"value": 4}), ("read_skill", {"name": "brief"})],
        "It is 8.", "George says 8.")
    result = root.run("ask george")

    before, george, _, after = root.client.seen
    assert "double" not in before["tools"] and "- george: does maths" in before["system"]
    assert george["system"].startswith("You are George.")
    assert "double" in george["tools"] and "create_specialist" not in george["tools"]
    assert "- brief: when writing" in george["system"] and "other" not in george["system"]
    assert after["messages"][-1]["content"][0]["content"] == "It is 8."
    assert result["output"] == "George says 8."
    assert root.skills["brief"]["uses"] == 1


def test_what_a_specialist_grows_becomes_files_and_joins_its_roster(tmp_path: Path) -> None:
    agent = make(
        tmp_path,
        [("grow_tool", {"description": "double a number"}),
         ("grow_skill", {"name": "brief", "when_to_use": "always", "body": "Short."})],
        draft("double", DOUBLE), [("double", {"value": 4})], "done")
    agent.create_specialist("george", "You are George.", [], "does maths")

    agent.call_specialist("george", "learn")

    assert (tmp_path / "ws/tools/double.py").exists()
    assert (tmp_path / "ws/skills/brief/SKILL.md").exists()
    assert not (tmp_path / "ws/team/george/tools").exists()
    assert agent.team["george"]["tools"] == ["double"]
    assert agent.team["george"]["skills"] == ["brief"]


def test_specialist_does_not_undo_an_edit_made_while_it_worked(tmp_path: Path) -> None:
    path = tmp_path / "ws/skills/brief/SKILL.md"

    def edited_meanwhile() -> str:
        path.write_text(path.read_text().replace("Old.", "New."))
        return "done"

    agent = make(tmp_path, edited_meanwhile)
    agent.grow_skill("brief", "always", "Old.")
    agent.create_specialist("george", "You are George.", [], "writes", ["brief"])

    agent.call_specialist("george", "write")

    assert "New." in path.read_text()
    assert agent.skills["brief"]["body"] == "New."


# ---------------- feedback and review ----------------

@pytest.mark.parametrize("how", ["feedback", "review"])
def test_feedback_and_review_can_change_everything(tmp_path: Path, how: str) -> None:
    agent = make(
        tmp_path, draft("double", DOUBLE), "4",
        [("grow_tool", {"description": "triple instead"}),
         ("grow_skill", {"name": "brief", "when_to_use": "always", "body": "Better."}),
         ("update_identity", {"new_identity": "You are careful."}),
         ("create_specialist", {"name": "george", "identity": "G", "tools": ["double"],
                                "description": "maths", "skills": ["brief"]})],
        draft("double", DOUBLE.replace("* 2", "* 3")), "fixed")
    agent.grow_tool("double a number")
    agent.grow_skill("brief", "always", "Worse.")
    agent.run("double 2")

    result = agent.feedback("wrong") if how == "feedback" else agent.review()

    assert all(c["ok"] for c in result["calls"])
    asked = agent.client.seen[2]["messages"][-1]["content"]
    assert "double 2" in asked                                  # the history it reflects on
    if how == "review":
        assert "- double [NEVER CALLED]" in asked and "- brief [NEVER READ HERE" in asked
    assert "* 3" in (tmp_path / "ws/tools/double.py").read_text()
    assert "Better." in (tmp_path / "ws/skills/brief/SKILL.md").read_text()
    assert agent.identity == "You are careful."
    assert agent.team["george"]["tools"] == ["double"]


# ---------------- old state files ----------------

def test_old_state_is_moved_into_files_once_and_backed_up(tmp_path: Path) -> None:
    state = tmp_path / "agent_state.json"
    old = {
        "manifest": {"double": {"code": DOUBLE, "description": "Doubles."}},
        "skills": {"House style": {"when": "when writing", "body": "Short.", "uses": 3}},
        "prompts": PROMPTS,
        "overrides": {"status": "def status(self) -> str:\n    return 'custom'"},
        "team": {"george": {"identity": "G", "tools": ["double"], "skills": ["House style"],
                            "description": "d"}},
        "traces": [{"task": "earlier"}],
    }
    state.write_text(json.dumps(old))

    agent = reopen(tmp_path, state)

    assert agent.manifest == old["manifest"]
    assert agent.skills == {"House-style": {"when": "when writing", "body": "Short.", "uses": 3}}
    assert agent.team["george"]["skills"] == ["House-style"]
    assert agent.status() == "custom"
    assert agent.traces == [{"task": "earlier"}]
    assert not {"manifest", "skills"} & set(json.loads(state.read_text()))
    assert json.loads(Path(f"{state}.before-files.bak").read_text()) == old
    assert reopen(tmp_path, state).skills == agent.skills


def test_moving_an_old_state_never_overwrites_a_file(tmp_path: Path) -> None:
    tools = tmp_path / "ws/tools"
    tools.mkdir(parents=True)
    (tools / "double.py").write_text("# mine\n" + DOUBLE)
    state = tmp_path / "agent_state.json"
    state.write_text(json.dumps({"manifest": {"double": {"code": "def double(self):\n    pass"}},
                                 "prompts": PROMPTS}))

    reopen(tmp_path, state)

    assert (tools / "double.py").read_text().startswith("# mine")
