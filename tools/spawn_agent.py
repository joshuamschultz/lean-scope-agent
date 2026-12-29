from __future__ import annotations

import os
import uuid

from settings import FAILED, MAX_SPAWN_DEPTH


def spawn_agent(self, identity: str, task: str, tools: list | None = None,
                seed_memory: str = "") -> str:
    """One-off sub-agent: injected prompt, optional tool subset (all yours
    if unspecified), optional seed memory. Runs one task and is wound
    down — but anything it had to build to finish gets kept, the same as
    if you had built it."""
    if self._spawn_depth >= MAX_SPAWN_DEPTH:
        return f"{FAILED}max recursion depth reached."
    names = self._name_list(tools) if tools else list(self.manifest.keys())
    child = self._child(identity,
                        os.path.join(self.workspace, f"adhoc_{uuid.uuid4().hex[:6]}"),
                        names)
    if seed_memory:
        child._raw_write(seed_memory)
    grown = [n for n in child.manifest if n not in names]
    output = self._run_child(child, task)
    return output + (f" [it also built, and you kept: {', '.join(grown)}]" if grown else "")
