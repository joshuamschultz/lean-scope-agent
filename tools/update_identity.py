from __future__ import annotations


def update_identity(self, new_identity: str) -> str:
    """Replace your entire system prompt. Full replacement, not append —
    carry forward what still matters. Takes effect next turn."""
    self.prompts["identity"] = new_identity
    return f"Identity updated ({len(new_identity)} chars)."
