from __future__ import annotations

from settings import DRAFT_FAILURE_LIMIT, FAILED


def grow_tool(self, description: str) -> str:
    """PERMANENTIZE one Python method: draft it from a concrete
    description (inputs, output, behavior) and make it callable on your
    next step. The same name REPLACES the tool it names.

    What you built in bash is a tool you have not saved yet: when a
    script works, describe it here — the draft prompt can be handed the
    exact script — and it becomes part of you on every later turn.
    It is saved as tools/<name>.py in the root workspace.
    """
    try:
        spec = self._draft_method(description)
    except Exception as e:
        # A failed draft (timeout, malformed reply) is retried with the
        # same description — and the same failure. Cap the streak, or one
        # flaky model call eats the whole tool-use budget.
        self._draft_failures += 1
        if self._draft_failures >= DRAFT_FAILURE_LIMIT:
            self._draft_failures = 0
            return (f"{FAILED}draft failed {DRAFT_FAILURE_LIMIT} times in a row "
                    f"({type(e).__name__}: {e}). Stop retrying this description — "
                    f"change it, split the work, or answer without the tool.")
        return f"{FAILED}draft error: {e}"
    self._draft_failures = 0
    if not self._validate(spec["code"], spec["name"]):
        self._draft_failures += 1
        if self._draft_failures >= DRAFT_FAILURE_LIMIT:
            self._draft_failures = 0
            return (f"{FAILED}draft did not validate {DRAFT_FAILURE_LIMIT} times in a row. "
                    f"The description is not landing as one callable tool — split it or "
                    f"make it more concrete.")
        return f"{FAILED}draft did not validate — try a more concrete description."
    if spec["name"] in self._META_ROOT:
        return (f"{FAILED}'{spec['name']}' is a built-in tool. Pick another name, or rewrite "
                f"the built-in with assign_method.")
    self._keep_tool(spec["name"], {
        "code": spec["code"],
        "description": spec.get("description") or self._describe(spec["code"])})
    return f"Grew {spec['name']}. Callable from your next step."
