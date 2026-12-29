"""Which tools and skills does this task need? One decision, before the work starts.

Jev, a decision model from TypeSafe, is asked one yes/no question per tool and
skill, all at once, and answers each with a probability. If it cannot be
reached, or there is no key, plain word matching decides instead: worse, but
free, local, and never the reason a task fails.

This is the only module that knows about Jev. It takes text and returns scores.
What to do with them is agent.py's business.
"""

from __future__ import annotations

import math
import re
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

URL = "https://api.typesafe.ai/v1/systemone"
MODEL = "jev-1.16.0"             # pinned: another version may score differently
USD_PER_TOKEN = 0.042 / 1e6      # input only; output is free
TIMEOUT = 5                      # seconds. Slower than this and words decide
QUESTIONS_PER_REQUEST = 100      # keeps a request well inside Jev's 64k tokens

QUESTIONS = {
    "tool": 'Would this tool be useful for doing what `request` asks? Tool "{name}": {text}',
    "skill": 'Do these instructions apply to what `request` asks? "{name}", for use: {text}',
}
# Asked as well at the start of a session, because the tool list then stays put.
# The wording matters: "likely to be needed later" is read too literally and finds
# far less.
LATER = ('After `request` is answered, is this one of the things the same person might '
         'reasonably ask for next? "{name}": {text}')
_FILLER = set("a about all an and any are as at be by can do does for from get has have how i if in "
              "is it its me my of on or our please so that the their them then there this to up use "
              "used was we what when where which who will with you your".split())


@dataclass
class Pick:
    scores: dict[str, float]     # item -> how likely it is needed, 0 to 1
    by: str                      # "jev" or "words"
    problem: str = ""            # why Jev did not decide, if it was meant to
    tokens: int = 0
    seconds: float = 0.0
    later: dict[str, float] = field(default_factory=dict)   # the same, for the rest of
                                                            # the session, if asked
    @property
    def cost_usd(self) -> float:
        return self.tokens * USD_PER_TOKEN


class Picker:
    def __init__(self, api_key: str | None, send: Callable[[dict], dict] | None = None):
        self.api_key = api_key
        self.send = send or self._post

    def _post(self, body: dict) -> dict:
        import httpx             # comes with arcllm
        reply = httpx.post(URL, json=body, timeout=TIMEOUT,
                           headers={"Authorization": f"Bearer {self.api_key}"})
        if reply.status_code != 200:
            raise RuntimeError(f"HTTP {reply.status_code}")
        return reply.json()

    def score(self, request: str, recent: str, items: dict[str, str],
              earlier: str = "", look_ahead: bool = False) -> Pick:
        """Score every item. Keys look like "tool:<name>" or "skill:<name>",
        values are descriptions. `earlier` is what was asked before in this
        session; look_ahead also scores what the session may need later."""
        state = {"request": request, "earlier_conversation": recent}
        if earlier:
            state["earlier_requests_this_session"] = earlier
        started = time.perf_counter()
        if self.api_key:
            try:
                scores, later, tokens = self._ask_jev(state, items, look_ahead)
                return Pick(scores, "jev", "", tokens, time.perf_counter() - started, later)
            except Exception as e:
                problem = f"Jev failed: {type(e).__name__}: {e}"[:200]
        else:
            problem = "no TYPESAFE_API_KEY"
        return Pick(match_words(request, items), "words", problem,
                    0, time.perf_counter() - started)

    def _ask_jev(self, state: dict[str, str], items: dict[str, str], look_ahead: bool,
                 ) -> tuple[dict[str, float], dict[str, float], int]:
        questions = {}
        for key, text in items.items():
            kind, name = key.split(":", 1)
            wordings = {key: QUESTIONS[kind]}
            if look_ahead:
                wordings["later " + key] = LATER
            for question, wording in wordings.items():
                questions[question] = {"type": "noul",
                                       "instructions": wording.format(name=name, text=text)}
        keys = list(questions)
        bodies = [{"model": MODEL, "state": state,
                   "questions": {k: questions[k] for k in keys[i:i + QUESTIONS_PER_REQUEST]}}
                  for i in range(0, len(keys), QUESTIONS_PER_REQUEST)]
        with ThreadPoolExecutor(max_workers=8) as pool:
            replies = list(pool.map(self.send, bodies))
        answers = {k: a for reply in replies for k, a in reply["answers"].items()}
        scores = {k: float(answers[k]["noul"]) for k in keys}
        return ({k: scores[k] for k in items},
                {k: scores["later " + k] for k in items if look_ahead},
                sum(reply.get("usage", {}).get("input_tokens", 0) for reply in replies))


def _words(text: str) -> set[str]:
    found = re.findall(r"[a-z0-9]+", text.lower().replace("_", " "))
    return {w.rstrip("s") or w for w in found if w not in _FILLER and len(w) > 1}


def match_words(request: str, items: dict[str, str]) -> dict[str, float]:
    """Shared words, rare ones counting for more. The best match scores 1."""
    wanted = _words(request)
    texts = {k: _words(k.split(":", 1)[1]) | _words(text) for k, text in items.items()}
    spread = {w: sum(w in words for words in texts.values()) for w in wanted}
    raw = {k: sum(math.log(1 + len(items) / spread[w]) for w in wanted & words)
           for k, words in texts.items()}
    best = max(raw.values(), default=0.0)
    return {k: value / best if best else 0.0 for k, value in raw.items()}
