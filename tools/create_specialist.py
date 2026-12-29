from __future__ import annotations

import os
import re as _re

from settings import FAILED


def create_specialist(self, name: str, identity: str, tools: list, description: str,
                      skills: list | None = None) -> str:
    """Promote a tool-and-skill family into a standing specialist: its own
    system prompt, the named tool subset and skill subset (both moved out
    of your context), a one-line description for your roster, and its own
    persistent memory that accumulates across every call to it."""
    if not _re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,47}", str(name).strip()):
        return f"{FAILED}specialist name must be a short lowercase slug."
    name = str(name).strip()
    # Names arrive as lists, JSON texts, or bare comma-separated lines —
    # never iterate a raw string into characters.
    tools = self._name_list(tools)
    skills = self._name_list(skills)
    missing = [t for t in tools if t not in self.manifest]
    if missing:
        return f"{FAILED}unknown tools {missing} — grow them before promoting them."
    unknown = [s for s in skills if s not in self.skills]
    if unknown:
        return f"{FAILED}unknown skills {unknown} — write them with grow_skill first."
    self.team[name] = {"identity": identity, "tools": tools, "skills": skills,
                       "description": description}
    os.makedirs(os.path.join(self.workspace, "team", name), exist_ok=True)
    return (f"Specialist '{name}' registered with {len(tools)} tools and {len(skills)} skills. "
            f"Route matching tasks to it with call_specialist.")
