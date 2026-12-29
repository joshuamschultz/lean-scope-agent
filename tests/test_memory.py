"""memory.md: a plain file the agent edits with bash, shown when a conversation starts."""
from pathlib import Path

from test_files import make, reopen

FACT = "Bracken Steel raised prices 19% in March 2026."
SAVE = [("bash", {"command": f"echo '- {FACT}' >> memory.md"})]


def test_a_fact_written_with_bash_is_shown_in_the_next_session(tmp_path: Path) -> None:
    agent = make(tmp_path, SAVE, "saved")
    agent.run("why is steel up")
    state = tmp_path / "agent_state.json"
    agent.save(str(state))

    loaded = reopen(tmp_path, state, "ok")
    loaded.run("write the report")

    assert FACT in loaded.client.seen[0]["system"]


def test_an_empty_memory_still_says_where_to_write(tmp_path: Path) -> None:
    agent = make(tmp_path, "ok")
    agent.run("hello")

    shown = agent.client.seen[0]["system"]
    assert str(tmp_path / "ws/memory.md") in shown and "no file yet" in shown


def test_the_system_prompt_does_not_change_inside_a_session(tmp_path: Path) -> None:
    agent = make(tmp_path, SAVE, "saved", "ok", "new")
    agent.run("one")
    agent.run("two")
    assert len({s["system"] for s in agent.client.seen}) == 1

    agent.messages = []
    agent.run("three")
    assert FACT in agent.client.seen[-1]["system"]


def test_a_secret_in_the_file_is_not_shown(tmp_path: Path) -> None:
    agent = make(tmp_path, "ok")
    agent.secret_store("TOKEN", "top-secret-value")
    (tmp_path / "ws/memory.md").write_text("the token is top-secret-value")

    agent.run("hello")

    assert "top-secret-value" not in agent.client.seen[0]["system"]


def test_a_review_sees_what_is_in_the_file_now(tmp_path: Path) -> None:
    agent = make(tmp_path, SAVE, "saved", "fine")
    agent.run("why is steel up")

    agent.review()

    assert FACT in agent.client.seen[-1]["messages"][0]["content"].split("YOUR MEMORY")[-1]
