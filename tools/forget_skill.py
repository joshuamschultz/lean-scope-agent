from __future__ import annotations

from settings import FAILED


def forget_skill(self, name: str) -> str:
    """Delete a skill that is wrong, stale, or superseded. Prefer
    rewriting with grow_skill; delete only when it should not exist."""
    if name not in self.skills:
        return f"{FAILED}no skill named '{name}'."
    del self.skills[name]
    return f"Forgot skill '{name}'.{self._unassign('skills', name)}"
