# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_review_inputs.py — proves review_inputs.py reads each active repo below (and only those), finds the
week's report in its open pull request, inbox pull requests and orphan inbox branches, and names what it cannot reach.

Run from the repo root:  python -I _tools/test_review_inputs.py
Uses a fake GitHub in memory; no network, no repo touched.
"""
import contextlib
import importlib.util
import io
import sys
import tempfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("review_inputs", Path(__file__).with_name("review_inputs.py"))
ri = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ri)
results = []

H = "| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n"
LOCK = "# kit version 5 · from base-kit-os\n"


class FakeGitHub:
    def __init__(self, files, pulls=None, branches=None, broken=()):
        self.files, self.pulls, self.branches, self.broken = files, pulls or {}, branches or {}, broken
        self.read = set()

    def text(self, repo, path, ref=None):
        if repo in self.broken:
            raise ri.tree.Unreachable("no access (HTTP 403)")
        self.read.add(repo)
        return self.files.get((repo, path, ref)) or (self.files.get((repo, path, None)) if ref is None else None)

    def json(self, path):
        base, _, query = path.partition("?")
        parts = base.split("/")
        repo = "/".join(parts[1:3])
        if repo in self.broken:
            raise ri.tree.Unreachable("no access (HTTP 403)")
        if len(parts) == 3:
            return {"default_branch": "main"}
        if parts[3] == "pulls" and len(parts) == 4:
            return self.pulls.get(repo, []) if "page=1" in query else []
        if parts[3] == "pulls" and len(parts) == 5:
            return {"comments": 2, "review_comments": 0}
        if parts[3] == "pulls" and parts[5] == "files":
            return [{"filename": f} for f in next(p["_files"] for p in self.pulls[repo] if str(p["number"]) == parts[4])]
        if parts[3] == "branches":
            return [{"name": b} for b in self.branches.get(repo, [])] if "page=1" in query else []
        return None


def pr(n, ref, files):
    return {"number": n, "html_url": f"https://x/pull/{n}", "head": {"ref": ref}, "_files": files}


def run(gh):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "_meta").mkdir()
        (root / "_meta" / "projects.md").write_text(
            "Reports to: none\n\n" + H + "| `me/blog` | Blog | G1 | Me | yes | active |\n"
            "| `acme/os` | Client OS: Acme | G2 | Me | no | active |\n| `me/old` | Old | G1 | Me | yes | inactive |\n", encoding="utf-8")
        (root / "_candidates").mkdir()
        (root / "_candidates" / "blog.md").write_text("x", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ri.main(["review_inputs.py", "--repo", "me/base", "--kit-version", "5", "--today", "2026-12-18"], gh=gh, root=root)
        return code, out.getvalue()


def case(name, good, detail=""):
    results.append(good)
    print(f"{'OK  ' if good else 'FAIL'} {name}" + ("" if good else f"\n     {detail}"))


FILES = {
    ("me/base", ".kit-lock", None): LOCK,
    ("me/blog", ".kit-lock", None): "# kit version 4\n",
    ("me/blog", "_meta/projects.md", None): "Reports to: me/base\n",
    ("me/blog", "reports/2026-W51.md", "claude/weekly-report/2026-W51"): "# Report\n\nstatus: draft\n",
    ("me/blog", "inbox/inbox.md", None): "# Inbox\n\n- 2026-12-10 [x] (task) A\n- 2026-12-12 [x] (idea) B\n",
    ("acme/os", ".kit-lock", None): LOCK,
    ("acme/os", "_meta/projects.md", None): "Reports to: me/base\n\n" + H + "| `acme/ads` | Ads | G2 | Me | yes | active |\n",
    ("acme/os", "reports/2026-W51.md", None): "status: draft\n## Projects summary\n- [[PENDING: projects summary, written by this repo's weekly review]]\n",
}
PULLS = {"me/blog": [pr(7, "claude/weekly-report/2026-W51", ["reports/2026-W51.md"]), pr(8, "feat", ["inbox/inbox.md", "a.md"])]}
BRANCHES = {"me/blog": ["main", "feat", "claude/inbox-2026-W50", "inbox-notes"]}

gh = FakeGitHub(FILES, PULLS, BRANCHES)
code, out = run(gh)
case("reads the report from its open pull request", "| `me/blog` | 4 | draft, [PR 7](https://x/pull/7), 2 comments |" in out, out)
case("counts inbox lines and the oldest date", "2, oldest 2026-12-10" in out, out)
case("finds pull requests that change inbox/", "[8](https://x/pull/8)" in out, out)
case("finds inbox-YYYY-Www branches with no pull request, only those", "`claude/inbox-2026-W50`" in out and "inbox-notes" not in out, out)
case("names a repo behind the kit", "kit 4 → 5" in out, out)
case("a client OS with its summary still pending is noted", "projects summary not written yet" in out, out)
case("a missing report says so", "| `me/base` | 5 | missing |" in out, out)
case("inactive repos are named once and never read", "Inactive (skipped): `me/old`" in out and "me/old" not in gh.read, out)
case("a client OS's projects are not read", "acme/ads" not in gh.read and "`acme/ads` |" not in out, out)
case("lists the candidates files", "`blog.md`" in out, out)
case("all reached exits 0", code == 0, out)

code, out = run(FakeGitHub(FILES, PULLS, BRANCHES, broken=("acme/os",)))
case("an unreachable repo is named and exits 1", "| `acme/os` | - | - | - | - | - | not reached: no access (HTTP 403) |" in out and code == 1, out)

print(f"\n{sum(results)}/{len(results)} correct")
sys.exit(0 if all(results) else 1)
