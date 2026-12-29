from __future__ import annotations

from settings import FAILED


def compact(self, exchanges: int = 1, note: str = "") -> str:
    """Manage your own context. Drop the oldest exchange(s) out of the
    conversation; `note` is anything that must survive the drop — a
    fact, a decision, a correction, an identifier — and it rides in the
    system prompt from then on.

    The window edge still folds whatever falls off on its own; this is
    the lever that gets there first, on your schedule, in your words."""
    if self._spawn_depth:
        return f"{FAILED}only the root session has a conversation to compact."
    wanted = max(1, int(exchanges))
    dropped = 0
    while dropped < wanted and self.messages:
        # Whole exchanges leave together — cutting mid-exchange would
        # orphan a tool call from its result.
        self.messages.pop(0)
        while self.messages and self.messages[0]["role"] != "user":
            self.messages.pop(0)
        dropped += 1
    if note.strip():
        self.summary = (self.summary + "\n\n" + note.strip()).strip()
    self._pruned += dropped
    return (f"Dropped {dropped} exchange(s); note {'updated' if note.strip() else 'unchanged'} "
            f"({len(self.summary)} chars). Conversation: {len(self.messages)} messages.")
