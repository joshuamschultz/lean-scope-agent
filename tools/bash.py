from __future__ import annotations

import os
import subprocess

from settings import CODE_OUTPUT_CHARS, FAILED, SANDBOX_TIMEOUT


def bash(self, command: str, timeout: int = SANDBOX_TIMEOUT) -> str:
    """Run a shell command — the agent's hands. One bash, in the agent
    workspace, with the timeout you set. Inspect, compute, write files,
    install, curl, git: build whatever the task needs, right here.

    Secrets ride as SECRET_<NAME> environment variables, never in the
    command text. Whatever comes back — stdout, stderr, a non-zero exit —
    is redacted, and past the clip limit it is saved to a file and
    offered back as a path rather than dumped into the window.

    What you do here is scratch until you save it: a script that works
    is a tool you have not grown yet. grow_tool it and it is part of
    you on every later turn."""
    try:
        proc = subprocess.run(["bash", "-lc", str(command)], capture_output=True,
                              text=True, timeout=max(1, int(timeout)),
                              cwd=self.workspace,
                              env={"PATH": os.environ.get("PATH", ""),
                                   "HOME": self.workspace,
                                   **{f"SECRET_{k}": v
                                      for k, v in self._secrets().items()}})
    except subprocess.TimeoutExpired:
        return f"{FAILED}exceeded {timeout}s timeout"
    except (TypeError, ValueError) as e:
        return f"{FAILED}bad command or timeout: {e}"
    text = proc.stdout or ""
    if proc.stderr:
        text += f"\n[stderr]\n{proc.stderr}" if text else proc.stderr
    if proc.returncode != 0:
        text = f"{FAILED}exit {proc.returncode}" + (("\n" + text.strip()) if text.strip() else "")
    text = self._redact((text or "").strip()) or "(no output — print what you want back)"
    return self._clip(text, CODE_OUTPUT_CHARS, "output")
