from pathlib import Path

import pytest

import registry

ANSWER = 'def answer(self) -> int:\n    """Doc."""\n    return 42'


def test_tool_round_trips_through_a_python_file(tmp_path: Path) -> None:
    entry = {"description": 'Say "hi" \\ to """all""".', "code": ANSWER}

    registry.write_tool(tmp_path, "answer", entry)

    assert registry.read_tools(tmp_path) == {"answer": entry}
    compile((tmp_path / "answer.py").read_text(), "answer.py", "exec")


def test_hand_written_tool_uses_its_function_docstring(tmp_path: Path) -> None:
    (tmp_path / "answer.py").write_text("import math\n\n" + ANSWER + "\n")

    assert registry.read_tools(tmp_path)["answer"] == {
        "description": "Doc.", "code": "import math\n\n" + ANSWER}


def test_code_with_its_own_module_docstring_round_trips(tmp_path: Path) -> None:
    code = '"""Module words."""\n' + ANSWER

    registry.write_tool(tmp_path, "answer", {"description": "Mine.", "code": code})

    assert registry.read_tools(tmp_path)["answer"] == {"description": "Mine.", "code": code}


def test_broken_tool_file_is_kept_not_hidden(tmp_path: Path) -> None:
    (tmp_path / "bad.py").write_text("def bad(self:\n")

    assert registry.read_tools(tmp_path)["bad"]["code"] == "def bad(self:"


def test_underscore_files_and_missing_folder_are_ignored(tmp_path: Path) -> None:
    (tmp_path / "_draft.py").write_text(ANSWER)

    assert registry.read_tools(tmp_path) == {}
    assert registry.read_tools(tmp_path / "nowhere") == {}


@pytest.mark.parametrize("when", [
    "when writing", 'user asks "who is X": check — first', "two\nlines", "# not a comment", "a \\ b"])
def test_skill_round_trips_through_skill_md(tmp_path: Path, when: str) -> None:
    body = "# Steps\n\n---\n\nUse fewer words."

    registry.write_skill(tmp_path, "brief", when, body)

    assert registry.read_skills(tmp_path) == {"brief": {"when": when, "body": body}}


@pytest.mark.parametrize(("front", "when"), [
    ("description: Plain words: with a colon", "Plain words: with a colon"),
    ("description: >-\n  Folded over\n  two lines", "Folded over two lines"),
    ("description: 'It''s quoted'", "It's quoted"),
    ("license: MIT\ndescription: Last", "Last"),
])
def test_reads_frontmatter_from_skills_written_elsewhere(
    tmp_path: Path, front: str, when: str
) -> None:
    (tmp_path / "pdf").mkdir()
    (tmp_path / "pdf" / "SKILL.md").write_text(f"---\nname: pdf\n{front}\n---\n\nBody.\n")

    assert registry.read_skills(tmp_path) == {"pdf": {"when": when, "body": "Body."}}


def test_skill_without_frontmatter_still_loads(tmp_path: Path) -> None:
    (tmp_path / "loose").mkdir()
    (tmp_path / "loose" / "SKILL.md").write_text("Just prose.")
    (tmp_path / "empty_folder").mkdir()

    assert registry.read_skills(tmp_path) == {"loose": {"when": "", "body": "Just prose."}}


def test_rewriting_a_skill_keeps_its_other_files(tmp_path: Path) -> None:
    registry.write_skill(tmp_path, "brief", "x", "one")
    (tmp_path / "brief" / "notes.md").write_text("mine")

    registry.write_skill(tmp_path, "brief", "x", "two")

    assert registry.skill_files(tmp_path, "brief") == ["notes.md"]
    assert registry.read_skills(tmp_path)["brief"]["body"] == "two"


def test_deleting_a_linked_skill_leaves_the_original(tmp_path: Path) -> None:
    original = tmp_path / "elsewhere"
    original.mkdir()
    (original / "SKILL.md").write_text("Body")
    skills = tmp_path / "skills"
    skills.mkdir()
    (skills / "linked").symlink_to(original)

    registry.delete_skill(skills, "linked")

    assert registry.read_skills(skills) == {}
    assert (original / "SKILL.md").exists()
