from __future__ import annotations

from settings import FAILED, FIND_LIMIT, PICK_THRESHOLD


def find_tools(self, query: str) -> str:
    """Search the tools and skills that are not listed for you now, and load
    the matches. Your lists show only what looked useful for this task; there
    are more. Say what you need to do, in plain words. Search before you build
    a new tool or do by hand what a tool may already do."""
    items = self._library_items(hidden=True)
    if not items:
        return f"{FAILED}nothing is hidden: every tool and skill you have is already listed."
    pick = self._score(query, "", items)
    # Asked for directly, so a weaker match is still worth showing.
    found = [k for k in sorted(items, key=lambda k: -pick.scores[k])
             if pick.scores[k] >= PICK_THRESHOLD / 2][:FIND_LIMIT]
    if not found:
        return f"No match among {len(items)} unlisted tools and skills. Try other words."
    self._hidden -= set(found)
    lines = "\n".join(f"- {k.replace(':', ' ', 1)}: {items[k]}" for k in found)
    return f"Loaded. Tools are callable and skills readable from your next step:\n{lines}"
