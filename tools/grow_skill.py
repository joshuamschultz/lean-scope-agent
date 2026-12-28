from __future__ import annotations


def grow_skill(self, name: str, when_to_use: str, body: str) -> str:
    """Write or rewrite a SKILL: durable instructions for yourself, in
    prose, for work that judgment does rather than code. Procedures, house
    style, domain rules, checklists, hard-won gotchas. Only the name and
    when_to_use sit in your prompt; the body loads on demand via
    read_skill, so a large library stays cheap. Rewrite a skill whenever
    you learn something that would have made it better."""
    existing = self.skills.get(name, {})
    self.skills[name] = {"when": when_to_use, "body": body, "uses": existing.get("uses", 0)}
    verb = "Rewrote" if existing else "Wrote"
    return f"{verb} skill '{name}' ({len(body)} chars). It is in your index; read_skill loads it."
