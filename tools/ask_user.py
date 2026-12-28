from __future__ import annotations

from settings import FAILED, MAX_QUESTIONS_PER_TASK


def ask_user(self, question: str, options: list, header: str = "",
             allow_multiple: bool = False) -> str:
    """Put a choice to the person and wait — they pick in their terminal and
    their answer comes back to you as this tool's result.

    Ask when the choice is genuinely theirs AND the answers lead to
    different work: which of two readings of a vague request is meant, what
    shape their data should take, how strict a rule should be, what to build
    next. Ask BEFORE you build, not after — a question costs seconds, the
    wrong build costs the whole turn.

    Do not ask what you could look up, what has one sensible answer, or for
    permission to do the thing you were just asked to do. Two or three per
    task at most; past that, decide and say what you assumed.

    options: 2-4 entries, each {"label": "the choice, a few words",
    "description": "what it means or costs them"} — a plain string works
    too. Put the one you recommend first. An escape hatch is added for you,
    so never write one yourself. header: 2-4 words naming the decision.
    allow_multiple: true only when picking several really is coherent."""
    if self._fresh_turn:
        return (f"{FAILED}nobody is watching a review. Decide this one yourself "
                f"and fix what needs fixing.")
    if not self.ask_human:
        return (f"{FAILED}nobody is at the terminal. Take the option you would "
                f"have recommended, say which you took and why, and carry on.")
    choices = self._options(options)
    if len(choices) < 2:
        return (f"{FAILED}give at least two real options — a question with one "
                f"answer is a decision you have already made.")
    if self._asked[0] >= MAX_QUESTIONS_PER_TASK:
        return (f"{FAILED}{MAX_QUESTIONS_PER_TASK} questions have already been asked "
                f"on this task, which is the limit. Decide the rest yourself, state "
                f"the assumption you made, and let them correct you if it was wrong.")
    self._asked[0] += 1
    try:
        answer = self.ask_human({"question": question, "options": choices,
                                 "header": (header or "one decision").strip(),
                                 "allow_multiple": bool(allow_multiple)})
    except KeyboardInterrupt:
        answer = ""
    except Exception as e:
        return f"{FAILED}could not ask: {type(e).__name__}: {e}"
    if not answer:
        return ("They skipped the question. Decide it yourself, say which way you "
                "went, and keep going — do not ask this again.")
    return f"They chose: {answer}"
