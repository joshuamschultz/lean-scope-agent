from __future__ import annotations

import os

import registry
from settings import FAILED


def read_skill(self, name: str) -> str:
    """Load one skill's full text into this turn. Read a skill BEFORE
    doing the work it covers, not after. If the skill's folder holds tools,
    they are callable from your next step."""
    # Reading a skill is also how it earns its place: the count rides in
    # the review inventory, and a skill never read is a candidate for
    # rewriting or forgetting.
    skill = self.skills.get(name)
    if not skill:
        return f"{FAILED}no skill named '{name}'. Index: {list(self.skills.keys())}"
    skill["uses"] = skill.get("uses", 0) + 1
    self._active_skills.add(name)
    self._hidden.discard(f"skill:{name}")
    text = f"SKILL {name} — {skill['when']}\n\n{skill['body']}"
    files = registry.skill_files(self.skills_dir, name)
    if files:
        text += f"\n\nFolder: {os.path.join(self.skills_dir, name)}\nFiles: {', '.join(files)}"
    tools = self._skill_tools(name)
    if tools:
        text += f"\nTools callable from your next step: {', '.join(tools)}"
    return text
