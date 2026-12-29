import json
import os
from pathlib import Path

import pytest

from agent import FAILED, SelfBuildingAgent


@pytest.fixture
def agent(tmp_path: Path) -> SelfBuildingAgent:
    return SelfBuildingAgent(client=object(), workspace=str(tmp_path / "workspace"))


@pytest.mark.parametrize(
    ("code", "name", "valid"),
    [
        ("def total(self, values: list) -> int:\n    return sum(values)", "total", True),
        ("def wrong(self) -> str:\n    return 'no'", "total", False),
        ("def total(values: list) -> int:\n    return sum(values)", "total", False),
        ("x = 1\ndef total(self) -> int:\n    return x", "total", True),
        ("def total(self):\n    pass\ndef second(self):\n    pass", "total", False),
    ],
)
def test_generated_tool_validation(
    agent: SelfBuildingAgent, code: str, name: str, valid: bool
) -> None:
    assert agent._validate(code, name) is valid


def test_source_files_must_stay_in_workspace(agent: SelfBuildingAgent, tmp_path: Path) -> None:
    inside = Path(agent.workspace) / "notes.txt"
    inside.write_text("hello")
    outside = tmp_path / "outside.txt"
    outside.write_text("secret")

    assert agent._source_text("notes.txt") == "hello"
    with pytest.raises(ValueError, match="inside the workspace"):
        agent._source_text(str(outside))
    assert agent.survey("read it", str(outside)).startswith(FAILED)


def test_specialist_name_is_a_slug(agent: SelfBuildingAgent) -> None:
    result = agent.create_specialist("../../escape", "helper", [], "bad name")

    assert result.startswith(FAILED)
    assert not (Path(agent.workspace).parent / "escape").exists()


def test_save_is_a_single_atomic_snapshot(agent: SelfBuildingAgent, tmp_path: Path) -> None:
    state = tmp_path / "agent_state.json"
    agent.prompts = {"identity": "current"}

    agent.save(str(state))

    assert json.loads(state.read_text())["prompts"]["identity"] == "current"
    assert not Path(f"{state}.tmp").exists()


def test_trace_redacts_secret_values(agent: SelfBuildingAgent) -> None:
    agent.secret_store("TOKEN", "top-secret")

    trace = agent._record(
        "use top-secret",
        [{"tool": "demo", "args": {"token": "top-secret"}, "result": "top-secret"}],
        "returned top-secret",
        True,
    )

    assert "top-secret" not in json.dumps(trace)
    assert "[REDACTED:TOKEN]" in json.dumps(trace)


def test_review_window_excludes_maintenance_before_limiting(agent: SelfBuildingAgent) -> None:
    agent.traces = [
        {"task": "first"},
        {"task": "[maintenance]"},
        {"task": "second"},
        {"task": "[maintenance]"},
        {"task": "third"},
    ]

    assert [trace["task"] for trace in agent._window(2)] == ["second", "third"]


def test_grown_tool_runs_from_the_object(agent: SelfBuildingAgent) -> None:
    agent.manifest["double"] = {
        "description": "Double an integer.",
        "code": "def double(self, value: int) -> int:\n    return value * 2",
    }

    assert agent._run_sandboxed("double", {"value": 4}) == "8"


def test_self_modified_components_round_trip(agent: SelfBuildingAgent, tmp_path: Path) -> None:
    state = tmp_path / "agent_state.json"
    agent.prompts = {"identity": "changed", "draft": "current draft"}
    agent.grow_skill("brief", "when writing", "Use fewer words.")
    agent._keep_tool("answer", {
        "description": "Return the answer.",
        "code": "def answer(self) -> int:\n    return 42",
    })
    agent.save(str(state))

    loaded = SelfBuildingAgent(client=object(), workspace=agent.workspace)
    loaded.load(str(state))

    assert loaded.prompts == agent.prompts
    assert loaded.skills == agent.skills
    assert loaded.manifest == agent.manifest


def test_defaults_are_a_complete_current_state() -> None:
    defaults = json.loads(Path("defaults.json").read_text())

    assert set(defaults) == {
        "prompts",
        "overrides",
        "skill_uses",
        "team",
        "since_review",
        "corrections_since_review",
        "traces",
    }
    assert {"identity", "draft", "survey", "merge", "carried", "compact", "review"} <= set(
        defaults["prompts"]
    )


def test_compact_with_default_prompts_keeps_the_summary(agent: SelfBuildingAgent) -> None:
    class FakeClient:
        def __init__(self) -> None:
            self.system = ""

        def complete(self, system: str, *args: object, **kwargs: object) -> dict:
            self.system = system
            return {"content": "The user is Ada.", "tool_calls": [],
                    "stop_reason": "end_turn", "cost_usd": 0}

    client = FakeClient()
    agent.client = client
    agent.load("defaults.json")
    agent.summary = "Earlier note."

    agent._compact([{"role": "user", "content": "My name is Ada."}])

    assert agent.summary == "The user is Ada."
    assert "Earlier note." in client.system


def test_bash_runs_in_the_workspace(agent: SelfBuildingAgent) -> None:
    assert agent.bash("echo hi").strip() == "hi"
    assert agent.bash("false").startswith(FAILED)          # non-zero exit is a failure
    assert agent.bash("exit 3", timeout=100).startswith(FAILED)


def test_bash_sees_secrets_and_redacts_them(agent: SelfBuildingAgent) -> None:
    agent.secret_store("TOKEN", "s3kr3t")

    out = agent.bash("echo $SECRET_TOKEN")

    assert "s3kr3t" not in out
    assert "[REDACTED:TOKEN]" in out


def test_assign_method_replaces_a_method_live(agent: SelfBuildingAgent) -> None:
    result = agent.assign_method("status", "def status(self) -> str:\n    return 'custom'")

    assert not result.startswith(FAILED)
    assert agent.status() == "custom"


def test_assign_method_rejects_unknown_names_and_shape(agent: SelfBuildingAgent) -> None:
    assert agent.assign_method("nope", "def nope(self) -> str:\n    return ''").startswith(FAILED)
    assert agent.assign_method("status", "def other(self) -> str:\n    return ''").startswith(FAILED)


def test_method_override_round_trips(agent: SelfBuildingAgent, tmp_path: Path) -> None:
    state = tmp_path / "agent_state.json"
    agent.assign_method("status", "def status(self) -> str:\n    return 'custom'")

    agent.save(str(state))

    loaded = SelfBuildingAgent(client=object(), workspace=agent.workspace)
    loaded.load(str(state))

    assert loaded.status() == "custom"


def test_specialist_tools_accept_string_and_json_forms(agent: SelfBuildingAgent) -> None:
    agent.manifest["manage_vendor_info"] = {"code": "def manage_vendor_info(self):\n    return ''"}
    agent.manifest["read_data_file"] = {"code": "def read_data_file(self):\n    return ''"}
    # comma-separated string — was iterated into characters before
    result = agent.create_specialist(
        "george", "vendor specialist", "manage_vendor_info,read_data_file", "vendors")
    assert not result.startswith(FAILED)
    assert agent.team["george"]["tools"] == ["manage_vendor_info", "read_data_file"]
    # JSON text form
    agent.dissolve_specialist("george")
    result = agent.create_specialist(
        "pete", "customer specialist", '["manage_vendor_info"]', "customers")
    assert not result.startswith(FAILED)
    # a real list still works
    agent.dissolve_specialist("pete")
    result = agent.create_specialist(
        "quinn", "misc", ["manage_vendor_info"], "misc")
    assert not result.startswith(FAILED)


def test_broken_tool_is_tracked_not_ghosted(agent: SelfBuildingAgent) -> None:
    # A manifest entry that compiles to nothing usable: excluded from the
    # schema, but tracked as broken so a call to it can say what is wrong
    # instead of the model looping on "no such tool".
    agent.manifest["ghost"] = {"code": "def other(self):\n    return ''"}
    agent.manifest["ghost2"] = {"code": "x = 1"}       # compiles, defines no function
    names = {t["name"] for t in agent._tools_schema()}
    assert {"ghost", "ghost2"} & names == set()
    assert {"ghost", "ghost2"} <= agent._broken_tools


def test_grow_tool_caps_consecutive_draft_failures(agent: SelfBuildingAgent) -> None:
    def boom(description: str) -> dict:
        raise TimeoutError("send-time")
    agent._draft_method = boom  # type: ignore[method-assign]
    first = agent.grow_tool("anything")
    second = agent.grow_tool("anything")   # DRAFT_FAILURE_LIMIT reached
    assert first.startswith(FAILED) and "draft error" in first
    assert second.startswith(FAILED) and "Stop retrying" in second
    third = agent.grow_tool("anything")    # streak reset: one plain failure again
    assert third.startswith(FAILED) and "draft error" in third
    # a success resets the streak
    agent._draft_method = lambda d: {"name": "ok_tool", "code": "def ok_tool(self):\n    return ''"}
    assert agent.grow_tool("fine").startswith("Grew")
    agent._draft_method = boom  # type: ignore[method-assign]
    assert "draft error" in agent.grow_tool("anything")  # streak restarted


def test_state_lock_excludes_a_second_instance(tmp_path: Path) -> None:
    import fcntl
    lock_path = str(tmp_path / "agent_state.json.lock")
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)   # simulate a running session
    try:
        fd2 = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        with pytest.raises(OSError):
            fcntl.flock(fd2, fcntl.LOCK_EX | fcntl.LOCK_NB)
    finally:
        os.close(fd)
        os.close(fd2)
    # once the holder is gone, the lock is free again
    fd3 = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    fcntl.flock(fd3, fcntl.LOCK_EX | fcntl.LOCK_NB)
    os.close(fd3)


def test_save_after_external_edit_keeps_their_version(agent: SelfBuildingAgent, tmp_path: Path) -> None:
    state = tmp_path / "agent_state.json"
    agent.prompts["identity"] = "MY IDENTITY"
    agent.save(str(state))
    agent.load(str(state))
    # an external writer (second instance, human, script) edits the file
    data = json.loads(state.read_text())
    data["prompts"]["identity"] = "THEIR IDENTITY"
    state.write_text(json.dumps(data, indent=2))
    # this session saves over it — but not silently
    agent.save(str(state))
    conflicts = sorted(p.name for p in tmp_path.glob("agent_state.json.conflict-*"))
    assert len(conflicts) == 1
    kept = json.loads((tmp_path / conflicts[0]).read_text())
    assert kept["prompts"]["identity"] == "THEIR IDENTITY"
    # and the session's own state is what lands in the live file
    assert json.loads(state.read_text())["prompts"]["identity"] != "THEIR IDENTITY"
    # a second save with no further external change is silent and clean
    agent.save(str(state))
    assert len(sorted(tmp_path.glob("agent_state.json.conflict-*"))) == 1


def test_broken_method_override_does_not_bring_up_load(agent: SelfBuildingAgent, tmp_path: Path) -> None:
    state = tmp_path / "agent_state.json"
    agent.prompts = {"identity": "x"}
    agent.save(str(state))
    data = json.loads(state.read_text())
    data["overrides"] = {"status": "def status(self:\n    broken"}
    state.write_text(json.dumps(data))

    loaded = SelfBuildingAgent(client=object(), workspace=str(tmp_path / "loaded"))
    loaded.load(str(state))

    assert "session:" in loaded.status()   # stock method stands
