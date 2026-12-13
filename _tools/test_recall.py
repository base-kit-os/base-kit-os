# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_recall.py — proves recall.py finds fragments, not whole files, and respects its rules.

Run from the repo root:  python -I _tools/test_recall.py
Builds a throwaway folder in a temp directory; the repo is not touched.
"""
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True  # keep the repo clean of __pycache__
sys.path.insert(0, str(Path(__file__).parent))
from recall import recall  # noqa: E402

FILES = {
    "memory/decisions.md": "# Decisions\n\nFormat: one line\n\n" + "filler line\n" * 40 + "- 2026-12-11 [base] Adopt recall decision\n" + "filler line\n" * 40,
    "skills/pricing.md": "# Pricing\n\nHow the shop sets prices for mugs.\n",
    "shop/_archive/old.md": "# Old\n\nrecall decision archived\n",
}

CASES = []


def case(fn):
    CASES.append(fn)
    return fn


@case
def finds_fragment_with_head(root):
    out = recall(root, "recall decision")
    assert "[memory/decisions.md:" in out, out
    assert "# Decisions" in out, "file head missing"
    assert out.count("filler line") < 15, "returned too much of the file"


@case
def accents_are_folded(root):
    assert "Adopt recall" in recall(root, "decisión"), "accent folding failed"


@case
def archive_skipped_by_default(root):
    assert "_archive" not in recall(root, "archived"), "archive searched without --all"
    assert "_archive" in recall(root, "archived", archive=True), "--all did not search archive"


@case
def short_words_and_misses(root):
    assert recall(root, "a of") == "", "short words should be ignored"
    assert recall(root, "zzzqqq") == "", "a miss should return nothing"


def main():
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        for rel, text in FILES.items():
            p = Path(tmp) / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        for fn in CASES:
            try:
                fn(tmp)
                print(f"ok    {fn.__name__}")
            except AssertionError as e:
                failures += 1
                print(f"FAIL  {fn.__name__}: {e}")
    print(f"{len(CASES)} cases, {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
