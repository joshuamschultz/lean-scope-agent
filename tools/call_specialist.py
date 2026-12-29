from __future__ import annotations

import os

from settings import FAILED


def call_specialist(self, name: str, task: str) -> str:
    """Run one task on a registered specialist. Same machinery as a one-off
    sub-agent, with its saved state injected: its own identity, its own
    tool and skill subset, its own memory that has been accumulating since
    the day it was created. What it grows joins the central registry and
    its own roster entry, so it is sharper on the next call."""
    spec = self.team.get(name)
    if not spec:
        return f"{FAILED}no specialist named '{name}'. Roster: {list(self.team.keys())}"
    child = self._child(spec["identity"],
                        os.path.join(self.workspace, "team", name),
                        spec["tools"], spec.get("skills", []))
    output = self._run_child(child, task)
    # _absorb already put its growth in the central registry. All that is
    # left is which of it this specialist now owns, and who it has become.
    spec["tools"] = list(child.manifest)
    spec["skills"] = list(child.skills)
    spec["identity"] = child.identity
    return output
