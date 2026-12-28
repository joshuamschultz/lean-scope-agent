from __future__ import annotations

from settings import FAILED


def read_prompt(self, name: str) -> str:
    """Read one of the harness prompts that drives you: 'identity' (your
    system prompt), 'draft' (how new tools get written), 'review' (how you
    review your own work), 'compact' (how the conversation is boiled down
    when it outgrows the window), 'carried' (how what is left of it is put
    back in front of you). Read before rewriting."""
    if name not in self.prompts:
        return f"{FAILED}no prompt named '{name}'. You have: {list(self.prompts)}"
    return self.prompts[name]
