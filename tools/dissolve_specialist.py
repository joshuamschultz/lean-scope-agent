from __future__ import annotations

from settings import FAILED


def dissolve_specialist(self, name: str) -> str:
    """Remove a stale specialist from the roster. Its tools stay in the
    central registry and return to your own schema; its memory file is
    kept on disk in case it's re-created later."""
    if name not in self.team:
        return f"{FAILED}no specialist named '{name}'."
    del self.team[name]
    return (f"Dissolved '{name}'. Its tools and skills are back in your context; "
            f"its memory remains on disk.")
