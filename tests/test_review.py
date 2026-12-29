"""The self-review: it sees enough to judge, it knows its limit, and it finishes."""
from pathlib import Path

import settings
from test_files import make

LOOK = [("bash", {"command": "echo looking"})]


def asked(agent, turn: int = -1) -> str:
    return str(agent.client.seen[turn]["messages"])


def test_a_long_turn_is_told_how_many_steps_are_left(tmp_path: Path) -> None:
    agent = make(tmp_path, *[LOOK] * (settings.MAX_TOOL_ITERS - 1), "done")

    out = agent.run("dig")

    assert out["success"] and out["output"] == "done"
    assert "steps left" not in asked(agent, 1)
    assert "This is your last step" in asked(agent)


def test_a_review_is_told_to_stop_reading_and_save_halfway(tmp_path: Path) -> None:
    half = settings.MAX_TOOL_ITERS // 2
    save = [("grow_skill", {"name": "learned", "when_to_use": "when x", "body": "do y"})]
    agent = make(tmp_path, *[LOOK] * half, save, "saved it")

    agent.review()

    assert "Stop reading" not in asked(agent, half - 1)
    assert "Stop reading" in asked(agent, half)
    assert "learned" in agent.skills


def test_a_review_that_runs_out_is_recorded_as_failed(tmp_path: Path) -> None:
    agent = make(tmp_path, *[LOOK] * settings.MAX_TOOL_ITERS)

    agent.review()

    assert agent.traces[-1]["task"] == "[maintenance]"
    assert agent.traces[-1]["outcome"] is False


def test_an_automatic_review_that_runs_out_is_recorded_as_failed(tmp_path: Path) -> None:
    agent = make(tmp_path, "ok", *[LOOK] * settings.MAX_TOOL_ITERS)
    agent.tasks_since_maintenance = settings.REVIEW_EVERY

    agent.run("x")

    assert [t["outcome"] for t in agent.traces] == [True, False]


def test_a_review_reads_whole_answers_and_the_skills_it_used(tmp_path: Path) -> None:
    answer = "x" * 1500 + " Bracken raised prices"
    agent = make(tmp_path, [("read_skill", {"name": "brief"})], answer, "fine")
    agent.grow_skill("brief", "always", "Write short sentences.")
    agent.grow_skill("unused", "never", "Nobody opened this.")
    agent._raw_write('{"terms": "45 days"}')
    agent.run("report")

    agent.review()

    seen = asked(agent)
    assert "Bracken raised prices" in seen
    assert "Write short sentences." in seen and "Nobody opened this." not in seen
    assert "45 days" in seen


def test_a_review_reads_every_answer_whole(tmp_path: Path) -> None:
    agent = make(tmp_path, "fine")
    for i in range(settings.REVIEW_WINDOW):
        agent._record(f"task {i}", [], "z" * 5000 + f" end of {i}.", True)

    agent.review()

    assert all(f" end of {i}." in asked(agent) for i in range(settings.REVIEW_WINDOW))


def test_only_a_full_window_drops_the_oldest_exchanges(tmp_path: Path) -> None:
    agent = make(tmp_path, "fine")
    for i in range(10):
        agent._record(f"task {i}", [], "z" * (settings.WINDOW_CHARS // 5) + f" end of {i}.", True)

    agent.review()

    assert " end of 9." in asked(agent) and " end of 0." not in asked(agent)
    assert "older exchanges did not fit" in asked(agent)


def test_feedback_sees_the_whole_answer_it_corrects(tmp_path: Path) -> None:
    agent = make(tmp_path, "z" * 3000 + " the end", "fixed")
    agent.run("report")
    agent.messages = []

    agent.feedback("wrong")

    assert " the end" in agent.messages[0]["content"]


def test_history_never_holds_a_secret(tmp_path: Path) -> None:
    agent = make(tmp_path)
    agent.secret_store("TOKEN", "top-secret-value")

    trace = agent._record("t", [], "a" * 9000 + "top-secret-value", True)

    assert "top-s" not in trace["output"] and len(trace["output"]) > 9000
