from __future__ import annotations

from settings import FAILED


def read_skill(self, name: str) -> str:
    """Load one skill's full text into this turn. Read a skill BEFORE
    doing the work it covers, not after."""
    # Reading a skill is also how it earns its place: the count rides in
    # the review inventory, and a skill never read is a candidate for
    # rewriting or forgetting.
    skill = self.skills.get(name)
    if not skill:
        return f"{FAILED}no skill named '{name}'. Index: {list(self.skills.keys())}"
    skill["uses"] = skill.get("uses", 0) + 1
    return f"SKILL {name} — {skill['when']}\n\n{skill['body']}"
