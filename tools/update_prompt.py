from __future__ import annotations

import re as _re

from settings import FAILED


def update_prompt(self, name: str, text: str) -> str:
    """Rewrite one of the harness prompts. This is the deepest lever you
    have: 'draft' decides how every future tool gets written, 'review'
    decides how you judge your own work. Sharpen them when the review
    shows they produced a bad tool or missed a real problem. Placeholders
    in the original must survive, or the prompt cannot be filled in."""
    if name not in self.prompts:
        return f"{FAILED}no prompt named '{name}'. You have: {list(self.prompts)}"
    # Measured against the version being replaced, not a stock copy — there
    # isn't one. Every write goes through here, so a placeholder present at
    # install is still present now, however many rewrites deep.
    missing = [ph for ph in _re.findall(r"\{(\w+)\}", self.prompts[name])
               if "{" + ph + "}" not in text]
    if missing:
        return (f"{FAILED}your version drops the placeholders {missing}, which the harness "
                f"fills in. Keep every one of them and try again.")
    self.prompts[name] = text
    return f"Rewrote the '{name}' prompt ({len(text)} chars). It takes effect immediately."
