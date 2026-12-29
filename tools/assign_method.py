from __future__ import annotations

import ast
import os

import registry
from settings import FAILED


def assign_method(self, name: str, code: str) -> str:
    """Rewrite one of your own methods and put it to work at once —
    agent.run = run, the way any object takes a new function.

    The name must already be yours (this replaces behavior, it never
    invents a lever), and the code must define exactly one function of
    that name. Saved with your state and rebound on load, so the rewrite
    outlives the session — including the loop itself: act is a method
    like any other."""
    if name.startswith("_") or not hasattr(type(self), name):
        return (f"{FAILED}no method named '{name}' on you. The core ones: "
                f"run, act, review, feedback, save, load.")
    try:
        tree = ast.parse(code, "<assign>", "exec")
        fns = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
        if len(fns) != 1 or fns[0].name != name:
            return f"{FAILED}code must define exactly one function named '{name}'."
        ns: dict = {}
        exec(compile(tree, "<assign>", "exec"), ns)
        fn = ns[name]
    except (SyntaxError, ValueError) as e:
        return f"{FAILED}does not compile: {e}"
    self._bind(name, fn)
    self.overrides[name] = code
    if name in self._META_ROOT:       # a built-in tool, so its rewrite is a file too
        registry.write_tool(os.path.join(self.tools_dir, "builtin"), name, {"code": code})
    return (f"Assigned self.{name} — live now, saved with your state, "
            f"rebound on load. Its schema and docstring update with it.")
