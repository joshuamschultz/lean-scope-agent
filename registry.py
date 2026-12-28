"""Tools and skills as files. The only module that knows how they look on disk.

    tools/<name>.py          one tool: a module docstring (its description), then
                             Python that defines a function called <name>
    skills/<name>/SKILL.md   one skill: `name` and `description` between --- lines,
                             then the instructions
    skills/<name>/...        anything else the skill needs, including tools/*.py

Everything here takes a folder and returns plain dicts. What to load, and who
gets to see it, is agent.py's business.
"""

from __future__ import annotations

import ast
import json
import os
import re
import shutil
from pathlib import Path

SKILL_FILE = "SKILL.md"
SKILL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")


def _write(path: Path, text: str) -> None:
    """Whole file or nothing: an interrupted write never leaves half a tool."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


# ---------------- tools ----------------

def _split_tool(source: str) -> dict[str, str]:
    """A tool file as {description, code}. A file that will not parse comes
    back whole with no description, so it can be shown and repaired."""
    source = source.strip()
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return {"description": "", "code": source}
    description = ast.get_docstring(tree)
    if description is None:
        function = next((n for n in tree.body if isinstance(n, ast.FunctionDef)), None)
        doc = (ast.get_docstring(function) if function else None) or ""
        return {"description": " ".join(doc.split()), "code": source}
    code = "\n".join(source.split("\n")[tree.body[0].end_lineno:])
    return {"description": description, "code": code.strip()}


def read_tools(folder: str | Path) -> dict[str, dict[str, str]]:
    """Every tool file in a folder, by name. Names starting with _ are skipped."""
    return {path.stem: _split_tool(_read(path))
            for path in sorted(Path(folder).glob("*.py"))
            if not path.name.startswith("_") and path.is_file()}


def write_tool(folder: str | Path, name: str, entry: dict[str, str]) -> None:
    description = entry.get("description", "").strip()
    header = ""
    if description:
        text = description.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
        if text.endswith('"'):
            text = text[:-1] + '\\"'
        header = f'"""{text}"""\n\n'
    _write(Path(folder) / f"{name}.py", header + entry["code"].strip() + "\n")


def delete_tool(folder: str | Path, name: str) -> None:
    (Path(folder) / f"{name}.py").unlink(missing_ok=True)


# ---------------- skills ----------------

def _scalar(value: str) -> str:
    """One frontmatter value, in the quoting styles people really use."""
    if len(value) > 1 and value[0] == value[-1] == '"':
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value[1:-1]
    if len(value) > 1 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def _split_skill(text: str) -> dict[str, str]:
    lines = text.strip().split("\n")
    if lines[0].strip() != "---" or "---" not in [line.strip() for line in lines[1:]]:
        return {"when": "", "body": text.strip()}
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    fields: dict[str, str] = {}
    key = ""
    for line in lines[1:end]:
        if line[:1].isspace() and key:          # a long value, carried over
            fields[key] = f"{fields[key]} {line.strip()}".strip()
        elif ":" in line:
            key, value = (part.strip() for part in line.split(":", 1))
            fields[key] = "" if value in (">", ">-", "|", "|-") else value
    return {"when": _scalar(fields.get("description", "")),
            "body": "\n".join(lines[end + 1:]).strip()}


def read_skills(folder: str | Path) -> dict[str, dict[str, str]]:
    """Every skill folder, by folder name."""
    return {path.parent.name: _split_skill(_read(path))
            for path in sorted(Path(folder).glob(f"*/{SKILL_FILE}"))}


def write_skill(folder: str | Path, name: str, when: str, body: str) -> None:
    """Write SKILL.md. Anything else in the skill's folder is left alone."""
    description = json.dumps(when, ensure_ascii=False)
    _write(Path(folder) / name / SKILL_FILE,
           f"---\nname: {name}\ndescription: {description}\n---\n\n{body.strip()}\n")


def delete_skill(folder: str | Path, name: str) -> None:
    path = Path(folder) / name
    if path.is_symlink():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def skill_files(folder: str | Path, name: str) -> list[str]:
    """What sits in a skill's folder beside SKILL.md, as relative paths."""
    root = Path(folder) / name
    return sorted(str(path.relative_to(root)) for path in root.rglob("*")
                  if path.is_file() and path != root / SKILL_FILE
                  and "__pycache__" not in path.parts and path.name != ".DS_Store")
