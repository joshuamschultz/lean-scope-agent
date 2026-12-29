from __future__ import annotations

import registry
from settings import FAILED


def forget_skill(self, name: str) -> str:
    """Delete a skill that is wrong, stale, or superseded. Prefer
    rewriting with grow_skill; delete only when it should not exist.
    The whole folder goes, with every file in it."""
    if name not in self.skills:
        return f"{FAILED}no skill named '{name}'."
    del self.skills[name]
    self._hidden.discard(f"skill:{name}")
    self._active_skills.discard(name)
    registry.delete_skill(self.skills_dir, name)
    return f"Forgot skill '{name}'.{self._unassign('skills', name)}"
