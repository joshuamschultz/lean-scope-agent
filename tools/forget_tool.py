from __future__ import annotations

import registry
from settings import FAILED


def forget_tool(self, name: str) -> str:
    """Delete a tool that should not exist — a one-off you kept, or one
    superseded by something better under a different name. Prefer
    REPLACING it: grow_tool under the same name supersedes it and leaves
    every caller working. Delete only when nothing should own this job.

    If it owned records in the store, MOVE THEM FIRST. Deleting the only
    tool that reads a key does not delete the records — it makes them
    unreachable, which is worse than either keeping the tool or dropping
    the data."""
    if name not in self.manifest:
        return f"{FAILED}no tool named '{name}'. You have: {list(self.manifest)}"
    del self.manifest[name]
    self._hidden.discard(f"tool:{name}")
    registry.delete_tool(self.tools_dir, name)
    freed = self._unassign("tools", name)
    return (f"Forgot tool '{name}'.{freed} If it owned anything in the store, "
            f"survey memory now and move those records somewhere a tool can reach.")
