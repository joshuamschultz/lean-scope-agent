from __future__ import annotations

from settings import FAILED


def read_tool(self, name: str) -> str:
    """Read a grown tool's source. Do this before changing how something
    is stored or retrieved — grow_tool with the same name REPLACES it, so
    repairing the tool you have beats growing a second one beside it."""
    entry = self.manifest.get(name)
    if not entry:
        return f"{FAILED}no tool named '{name}'. You have: {list(self.manifest)}"
    return f"{name} — {self._describe(entry)}\n\n{self._code(entry)}"
