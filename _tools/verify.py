# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""verify.py — run every check and test of this repo in one command (cycle step 5: done means proven).

The same command an agent runs before saying "done" and that CI runs on every pull request
(`.github/workflows/base-checks.yml`), so both get the same answer.

Runs, when present: _tools/checks.py, _tools/links.py, every _tools/test_*.py, and
_guardrails/test_guard.py. Prints one line per script and the tail of any failure.
Run from the repo root:  python -I _tools/verify.py      (Windows: py -I _tools/verify.py)
Exit 0 = all pass; 1 = at least one failed. Standard library only. Read-only.
"""
import subprocess
import sys
from pathlib import Path


def plan(root):
    tools, steps = root / "_tools", []
    for name in ("checks.py", "links.py"):
        if (tools / name).exists():
            steps.append([f"_tools/{name}"])
    steps += [[f"_tools/{p.name}"] for p in sorted(tools.glob("test_*.py"))]
    if (root / "_guardrails" / "test_guard.py").exists():
        steps.append(["_guardrails/test_guard.py", "."])
    return steps


def main():
    root = Path(".").resolve()
    failed = 0
    for step in plan(root):
        r = subprocess.run([sys.executable, "-I", *step], cwd=root, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().splitlines()
        last = out[-1] if out else ""
        ok = r.returncode == 0
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {' '.join(step):<34} {last}")
        if not ok:
            print("      " + "\n      ".join(out[-15:]))
    print(f"\n{'all passed' if not failed else f'{failed} failed'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
