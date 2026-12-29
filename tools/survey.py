from __future__ import annotations

from settings import FAILED, SURVEY_CHUNK


def survey(self, question: str, source: str = "memory") -> str:
    """Answer one question about something FAR too long to read at once.
    Hands each part of the source to its own reader — a fresh agent with a
    clean window that sees nothing but that part and your question — then
    combines what they found. Nothing large ever enters your own context.
    source is "memory" for the entire raw store, "state" for everything you
    have built, or a file path. A tool shows you only its own namespace;
    this shows you all of it, including records left under keys no current
    tool owns.

    This is the expensive read: a whole agent per part. Use it when finding
    the answer takes judgment — what is here, what is odd, what is missing.
    When a filter, a count or a lookup by key would settle it, bash
    reads the same sources for one call and no reading at all."""
    try:
        text = self._source_text(source)
    except (OSError, ValueError) as e:
        return f"{FAILED}cannot read '{source}': {e}"
    if not text.strip():
        return f"'{source}' is empty."

    parts = [text[i:i + SURVEY_CHUNK] for i in range(0, len(text), SURVEY_CHUNK)]
    found = []
    for i, part in enumerate(parts, 1):
        said = self._read_part(
            self.prompts["survey"].format(part=i, parts=len(parts), question=question),
            part)
        if said and said.lower().rstrip(".") != "nothing here":
            found.append(said)
    if not found:
        return (f"Read all {len(text):,} characters of {source}, in "
                f"{len(parts)} part(s). Nothing in it answers that.")
    if len(parts) == 1:
        return found[0]

    merged = "\n\n".join(found)
    # Combining is one more read, so it obeys the same limit. Folding the
    # findings again would silently drop records, and a quiet wrong answer
    # is worse than a loud refusal — say so and let the caller narrow it.
    if len(merged) > SURVEY_CHUNK:
        return (f"{FAILED}{len(parts)} readers came back with {len(merged):,} "
                f"characters of findings, more than one reader can hold. Ask "
                f"something narrower, or survey a smaller source.")
    reply = self._complete(
        self.prompts["merge"].format(question=question, part=1, parts=1),
        [{"role": "user", "content": merged}])
    return (reply["content"] or merged).strip()
