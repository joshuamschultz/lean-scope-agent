"""Choosing which tools and skills the model sees for one task."""
import json
from pathlib import Path

import pytest
from test_files import DOUBLE, make, reopen

import settings
from agent import FAILED, SelfBuildingAgent
from picker import MODEL, Picker, match_words

ITEMS = {"tool:invoice_total": "Add up the lines of an invoice.",
         "tool:weather_report": "Look up the weather in a city.",
         "skill:pricing": "when preparing a customer price"}


class FakeJev:
    """Stands in for the network: records requests, answers from a rule."""

    def __init__(self, wanted: set[str], problem: Exception | None = None,
                 later: set[str] = frozenset()) -> None:
        self.wanted, self.problem, self.later, self.sent = wanted, problem, later, []

    def __call__(self, body: dict) -> dict:
        self.sent.append(body)
        if self.problem:
            raise self.problem
        def says_yes(q: str) -> bool:
            return q.split(":", 1)[1] in (self.later if q.startswith("later ") else self.wanted)

        return {"answers": {q: {"type": "noul", "noul": 0.9 if says_yes(q) else 0.02}
                            for q in body["questions"]},
                "usage": {"input_tokens": 1000, "output_tokens": 5}}


# ---------------- the picker ----------------

def test_jev_is_asked_one_yes_no_question_per_item() -> None:
    jev = FakeJev({"pricing"})

    pick = Picker("key", send=jev).score("quote Acme", "USER: hi", ITEMS)

    body = jev.sent[0]
    assert body["model"] == MODEL
    assert body["state"] == {"request": "quote Acme", "earlier_conversation": "USER: hi"}
    assert set(body["questions"]) == set(ITEMS)
    assert {q["type"] for q in body["questions"].values()} == {"noul"}
    assert ITEMS["skill:pricing"] in body["questions"]["skill:pricing"]["instructions"]
    assert pick.by == "jev" and pick.scores["skill:pricing"] == 0.9
    assert pick.tokens == 1000 and pick.cost_usd == pytest.approx(0.000042)


def test_a_large_library_is_split_across_requests() -> None:
    jev = FakeJev({"t7"})

    pick = Picker("key", send=jev).score("x", "", {f"tool:t{i}": "d" for i in range(250)})

    assert [len(b["questions"]) for b in sorted(jev.sent, key=lambda b: -len(b["questions"]))] \
        == [100, 100, 50]
    assert len(pick.scores) == 250 and pick.scores["tool:t7"] == 0.9 and pick.tokens == 3000


@pytest.mark.parametrize("jev", [
    FakeJev(set(), TimeoutError("too slow")),
    lambda body: {"answers": {}},
    lambda body: {"unexpected": 1},
])
def test_when_jev_fails_words_decide_and_the_reason_is_kept(jev) -> None:
    pick = Picker("key", send=jev).score("total this invoice", "", ITEMS)

    assert pick.by == "words" and pick.problem
    assert max(pick.scores, key=lambda k: pick.scores[k]) == "tool:invoice_total"


def test_without_a_key_nothing_is_sent() -> None:
    jev = FakeJev(set())

    assert Picker(None, send=jev).score("invoice", "", ITEMS).by == "words"
    assert jev.sent == []


def test_word_match_uses_rare_words_and_ignores_filler() -> None:
    scores = match_words("What is the weather in the city?", ITEMS)

    assert scores["tool:weather_report"] == 1.0
    assert scores["skill:pricing"] == 0.0
    assert set(match_words("zzz", ITEMS).values()) == {0.0}


# ---------------- inside the agent ----------------

def stock(tmp_path: Path, tools: int = 300) -> None:
    """A library far bigger than one task needs."""
    folder = tmp_path / "ws/tools"
    folder.mkdir(parents=True, exist_ok=True)
    for i in range(tools):
        (folder / f"filler_{i}.py").write_text(
            f'"""Filler number {i}, for a job nobody asked about, described at some length."""\n\n'
            f"def filler_{i}(self) -> int:\n    return {i}\n")
    (folder / "double.py").write_text(DOUBLE)
    for name, when in (("pricing", "when preparing a price"), ("gardening", "when planting")):
        (tmp_path / "ws/skills" / name).mkdir(parents=True, exist_ok=True)
        (tmp_path / "ws/skills" / name / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: {when}\n---\n\nBody of {name}.")


def picking(tmp_path: Path, wanted: set[str], *replies: object, **kw) -> SelfBuildingAgent:
    stock(tmp_path, **kw)
    agent = make(tmp_path, *replies)
    agent.picker = Picker("key", send=FakeJev(wanted))
    return agent


def test_only_picked_tools_and_skills_reach_the_model(tmp_path: Path) -> None:
    agent = picking(tmp_path, {"double", "pricing"}, [("double", {"value": 4})], "8")

    result = agent.run("double 4")

    shown = agent.client.seen[0]
    assert "double" in shown["tools"] and "bash" in shown["tools"]
    assert not [t for t in shown["tools"] if t.startswith("filler")]
    asked = str(shown["messages"][-1]["content"])
    assert "- pricing:" in asked and "gardening" not in asked + shown["system"]
    assert "find_tools" in shown["system"] and "find_tools" in shown["tools"]
    assert result["calls"][0]["result"] == "8"


def test_the_window_stays_small_with_hundreds_of_tools(tmp_path: Path) -> None:
    agent = picking(tmp_path, {"double"}, "ok")
    agent._refresh()
    everything = len(json.dumps(agent._tools_schema()))

    agent.run("double 4")

    assert len(json.dumps(agent._tools_schema())) < everything / 3


def test_a_small_library_is_loaded_whole_without_asking(tmp_path: Path) -> None:
    agent = picking(tmp_path, set(), "ok", tools=5)

    agent.run("anything")

    assert {"double", "filler_0"} <= set(agent.client.seen[0]["tools"])
    assert "find_tools" not in agent.client.seen[0]["tools"]
    assert agent.picker.send.sent == []


def test_no_picker_loads_everything(tmp_path: Path) -> None:
    stock(tmp_path, tools=40)
    agent = make(tmp_path, "ok")

    agent.run("anything")

    assert "filler_39" in agent.client.seen[0]["tools"]


def test_every_yes_from_jev_is_loaded_but_word_matches_are_capped(tmp_path: Path) -> None:
    agent = picking(tmp_path, {f"filler_{i}" for i in range(50)}, "ok", "ok")

    agent.run("filler job")
    agent.picker = Picker(None)
    agent.messages.clear()
    agent.run("filler job")

    by_jev, by_words = ([t for t in s["tools"] if t.startswith("filler")]
                        for s in agent.client.seen)
    assert len(by_jev) == 50
    assert len(by_words) == settings.WORDS_TOOLS


def test_find_tools_loads_what_the_picker_missed(tmp_path: Path) -> None:
    agent = picking(tmp_path, set(), [("find_tools", {"query": "double an integer"})],
                    [("double", {"value": 4})], "8")
    first = agent.picker.send

    def send(body: dict) -> dict:
        first.wanted = {"double"} if "double an" in body["state"]["request"] else set()
        return first(body)

    agent.picker = Picker("key", send=send)
    result = agent.run("do my sums")

    assert "double" not in agent.client.seen[0]["tools"]
    assert "double" in agent.client.seen[1]["tools"]
    assert [c["result"] for c in result["calls"]][1] == "8"


def test_a_hidden_tool_or_skill_still_works_by_name(tmp_path: Path) -> None:
    agent = picking(tmp_path, set(), [("double", {"value": 4}),
                                      ("read_skill", {"name": "pricing"})], "ok", "ok")

    result = agent.run("go")
    agent.run("again")

    assert [c["ok"] for c in result["calls"]] == [True, True]
    assert "double" in agent.client.seen[1]["tools"]
    assert "double" in agent.client.seen[2]["tools"]           # and it stays


def test_growth_during_a_task_is_visible_at_once(tmp_path: Path) -> None:
    write = "printf 'def three(self) -> int:\\n    return 3\\n' > tools/three.py"
    agent = picking(tmp_path, set(), [("bash", {"command": write})], [("three", {})], "ok")

    result = agent.run("make a tool")

    assert "three" in agent.client.seen[1]["tools"]
    assert result["calls"][1]["result"] == "3"


def test_the_lists_stay_the_same_for_the_whole_session(tmp_path: Path) -> None:
    agent = picking(tmp_path, {"double", "pricing"},
                    [("read_skill", {"name": "pricing"})], "ok", "ok")
    agent.run("price double")
    agent.picker.send.wanted = {"gardening"}

    agent.run("now plant something")

    first, _, last = agent.client.seen
    assert first["system"] == last["system"] and first["tools"] == last["tools"]
    assert "- gardening:" in str(last["messages"][-1]["content"])


def test_a_tool_needed_later_is_added_and_none_is_taken_away(tmp_path: Path) -> None:
    agent = picking(tmp_path, {"double"}, "ok", "ok")
    agent.run("double 4")
    agent.picker.send.wanted = {"filler_7"}

    agent.run("fill")

    assert set(agent.client.seen[1]["tools"]) - set(agent.client.seen[0]["tools"]) == {"filler_7"}
    assert "double" in agent.client.seen[1]["tools"]


def test_the_first_pick_also_loads_what_the_session_may_need_later(tmp_path: Path) -> None:
    agent = picking(tmp_path, {"double"}, "ok", "ok")
    agent.picker.send.later = {"filler_3", "pricing"}

    agent.run("double 4")
    asked = len(agent.picker.send.sent)
    agent.run("and again")

    assert {"double", "filler_3"} <= set(agent.client.seen[0]["tools"])
    assert "- pricing:" in str(agent.client.seen[0]["messages"][-1]["content"])
    assert agent.traces[0]["loaded"]["later"] == ["filler_3", "pricing"]
    later = [q for b in agent.picker.send.sent[asked:] for q in b["questions"]
             if q.startswith("later ")]
    assert later == []                                         # only the first pick looks ahead


def test_the_picker_sees_every_earlier_request_of_the_session(tmp_path: Path) -> None:
    agent = picking(tmp_path, {"pricing"}, *["ok"] * 8)
    agent.tasks_since_maintenance = -100                       # no review in between
    for i in range(8):
        agent.run(f"request number {i}")

    state = agent.picker.send.sent[-1]["state"]
    assert "request number 0" in state["earlier_requests_this_session"]
    assert "- pricing:" not in str(state)                      # our own notes are not evidence


def test_a_new_conversation_picks_afresh(tmp_path: Path) -> None:
    agent = picking(tmp_path, {"double"}, "ok", "ok")
    agent.run("double 4")
    agent.messages.clear()
    agent.picker.send.wanted = set()

    agent.run("something else")

    assert "double" not in agent.client.seen[1]["tools"]


def test_the_picker_sees_the_conversation_but_no_secrets(tmp_path: Path) -> None:
    agent = picking(tmp_path, set(), "Acme owes 5.", "ok")
    agent.secret_store("TOKEN", "s3kr3t")
    agent.run("what does Acme owe?")

    agent.run("double that with s3kr3t")

    state = agent.picker.send.sent[-1]["state"]
    assert "Acme owes 5." in state["earlier_conversation"]
    assert state["request"] == "double that with [REDACTED:TOKEN]"


def test_a_specialist_picks_from_its_own_tools(tmp_path: Path) -> None:
    agent = picking(tmp_path, {"filler_3"}, "done")
    agent._refresh()
    agent.create_specialist("sam", "You are Sam.", [f"filler_{i}" for i in range(30)], "fills")

    agent.call_specialist("sam", "fill three")

    shown = [t for t in agent.client.seen[0]["tools"] if t.startswith("filler")]
    assert shown == ["filler_3"]
    assert len(agent.team["sam"]["tools"]) == 30


def test_picks_are_kept_in_history_and_shown_to_feedback(tmp_path: Path) -> None:
    agent = picking(tmp_path, {"double"}, "ok", "fixed")
    agent.run("double 4")
    state = tmp_path / "state.json"
    agent.save(str(state))

    loaded = reopen(tmp_path, state).traces[0]["loaded"]
    agent.feedback("wrong tool")

    assert loaded["tools"] == ["double"] and loaded["by"] == "jev" and loaded["of"] == 303
    assert "loaded by jev: double" in agent.client.seen[1]["messages"][-1]["content"]


def test_a_first_review_does_not_load_the_whole_library(tmp_path: Path) -> None:
    agent = picking(tmp_path, set(), "nothing to fix")

    agent.review()

    assert not [t for t in agent.client.seen[0]["tools"] if t.startswith("filler")]
    assert agent.picker.send.sent == []


def test_pick_cost_counts_towards_the_session(tmp_path: Path) -> None:
    agent = picking(tmp_path, set(), "ok")

    agent.run("x")

    assert agent.cost_usd == pytest.approx(7 * 0.000042)       # 303 items, asked twice


def test_a_tool_runs_from_a_library_too_big_for_a_command_line(tmp_path: Path) -> None:
    agent = make(tmp_path)
    folder = tmp_path / "ws/tools"
    folder.mkdir()
    for i in range(100):
        (folder / f"big_{i}.py").write_text(
            f"def big_{i}(self) -> int:\n    return {i}\n" + "# padding\n" * 3000)
    (folder / "double.py").write_text(DOUBLE)
    (folder / "quad.py").write_text(
        "def quad(self, value: int) -> int:\n    return self.double(self.double(value))\n")
    agent._refresh()

    assert agent._run_sandboxed("quad", {"value": 4}) == "16"
    assert agent.find_tools("x").startswith(FAILED)            # nothing is hidden


def test_every_built_in_tool_is_always_there_and_never_put_to_the_picker(tmp_path: Path) -> None:
    agent = picking(tmp_path, set(), "ok", "ok")
    agent.allow_spawn = agent.ask_human = True

    agent.run("one")
    agent.run("two")

    built_in = {"grow_tool", "grow_skill", "read_skill", "find_tools", "assign_method",
                "update_prompt", "update_identity", "create_specialist", "forget_tool"}
    assert built_in <= set(agent._META_ROOT)
    for seen in agent.client.seen:
        assert set(agent._meta_names()) <= set(seen["tools"])
        assert built_in <= set(seen["tools"])
    asked = {q.split(":", 1)[1] for b in agent.picker.send.sent for q in b["questions"]}
    assert not asked & set(agent._META_ROOT)


def test_the_self_review_still_runs_every_few_tasks_with_every_lever(tmp_path: Path) -> None:
    grow = ("grow_skill", {"name": "learned", "when_to_use": "when x", "body": "do y"})
    agent = picking(tmp_path, set(), *["ok"] * settings.REVIEW_EVERY, [grow], "improved")

    for i in range(settings.REVIEW_EVERY):
        agent.run(f"task {i}")

    review = agent.client.seen[settings.REVIEW_EVERY]
    assert {"grow_tool", "grow_skill", "assign_method"} <= set(review["tools"])
    assert "task 0" in str(review["messages"])
    assert "learned" in agent.skills and agent.traces[-1]["task"] == "[maintenance]"
