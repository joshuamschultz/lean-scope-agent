from __future__ import annotations

import time


def status(self) -> str:
    """The meter, on demand: where the window stands, and what this turn
    and the session have cost so far.

    The same numbers ride along as a line after every turn (_meter_note)
    and print in the REPL footer — the model reads them without asking,
    and this lever is for looking closer."""
    waited = time.perf_counter() - self._turn_start if self._turn_start else 0.0
    return (f"context: {len(self.messages)} messages, carried note {len(self.summary)} chars\n"
            f"this turn: {self._turn_calls} model calls, ${self._turn_cost:.4f}, {waited:.1f}s\n"
            f"session: ${self.cost_usd:.4f} over {self.model_calls} calls")
