from __future__ import annotations

import inspect

from settings import FAILED


def read_method(self, name: str) -> str:
    """Read the source of one of your own methods — the current one,
    rewrite included. Read before assigning, the same as a tool."""
    if name.startswith("_") or not hasattr(type(self), name):
        return f"{FAILED}no method named '{name}'."
    source = self.overrides.get(name)
    if source is None:
        found = getattr(type(self), name)
        try:
            # A built-in tool is a whole file: its imports are part of it.
            module = inspect.getmodule(found)
            source = inspect.getsource(module if module and name in self._META_ROOT else found)
        except (OSError, TypeError):
            return f"{FAILED}cannot read the source of '{name}'."
    return f"self.{name} — current source:\n\n{source}"
