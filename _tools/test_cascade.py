# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_cascade.py — proves cascade.py walks the tree level by level, skips inactive repos with everything
below them, flags a wrong "Reports to:" or default branch, and starts kit-update only with --dispatch.

Run from the repo root:  python -I _tools/test_cascade.py
Uses a fake GitHub in memory; no network, no repo touched.
"""
import contextlib
import importlib.util
import io
import sys
import tempfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("cascade", Path(__file__).with_name("cascade.py"))
cascade = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cascade)
results = []

H = "| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n"


def projects(up, *rows):
    return f"Reports to: {up}\n\n{H}" + "".join(f"| `{r}` | {w} | G1 | Me | yes | {s} |\n" for r, w, s in rows)


class FakeGitHub:
    def __init__(self, repos, branches=None, broken=()):
        self.repos, self.branches, self.broken, self.dispatched = repos, branches or {}, broken, []

    def text(self, repo, path, ref=None):
        if repo in self.broken:
            raise cascade.tree.Unreachable("no access (HTTP 403)")
        if path == "kit/manifest.txt":
            return "version: 5\n"
        return self.repos.get(repo, {}).get(path)

    def json(self, path):
        parts = path.split("/")
        repo = "/".join(parts[1:3])
        if repo in self.broken:
            raise cascade.tree.Unreachable("no access (HTTP 403)")
        if len(parts) == 3:
            return {"default_branch": self.branches.get(repo, "main")}
        return {"name": "main"} if repo in self.branches else None

    def api(self, path, *args):
        self.dispatched.append(path.split("/")[1] + "/" + path.split("/")[2])
        return ""


def lock(n):
    return f"# kit version {n} · from base-kit-os\n"


def run(root_text, gh, *args):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "_meta").mkdir()
        (root / "_meta" / "projects.md").write_text(root_text, encoding="utf-8")
        (root / ".kit-lock").write_text(lock(5), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cascade.main(["cascade.py", "--repo", "me/base", "--kit-version", "5", *args], gh=gh, root=root)
        return code, out.getvalue()


def case(name, good, detail=""):
    results.append(good)
    print(f"{'OK  ' if good else 'FAIL'} {name}" + ("" if good else f"\n     {detail}"))


ROOT = projects("none", ("me/blog", "Blog", "active"), ("acme/acme-os", "Client OS: Acme", "active"),
                ("me/old", "Old", "inactive"))
REPOS = {
    "me/blog": {".kit-lock": lock(4), "_meta/projects.md": projects("me/base")},
    "acme/acme-os": {".kit-lock": lock(5), "_meta/projects.md": projects("me/base", ("acme/ads", "Ads", "active"), ("acme/shop", "Shop", "inactive"))},
    "acme/ads": {".kit-lock": lock(5), "_meta/projects.md": projects("acme/acme-os")},
    "me/old": {".kit-lock": lock(1)},
}

code, out = run(ROOT, FakeGitHub(REPOS))
case("walks into the client OS's projects", "| `acme/ads` | acme/acme-os |" in out, out)
case("a repo behind is named with its versions", "behind (4 → 5)" in out, out)
case("an inactive repo is skipped and not read", "| `me/old` | me/base | inactive | - | skipped (inactive)" in out, out)
case("an inactive repo below a client OS is skipped too", "| `acme/shop` | acme/acme-os | inactive" in out, out)
case("a clean tree exits 0", code == 0, out)

gh = FakeGitHub(REPOS)
code, out = run(ROOT, gh)
case("without --dispatch nothing is started", gh.dispatched == [], gh.dispatched)
gh = FakeGitHub(REPOS)
code, out = run(ROOT, gh, "--dispatch")
case("--dispatch starts kit-update only where behind", gh.dispatched == ["me/blog"], gh.dispatched)

wrong = dict(REPOS, **{"acme/ads": {".kit-lock": lock(5), "_meta/projects.md": projects("me/base")}})
code, out = run(ROOT, FakeGitHub(wrong))
case("a project reporting to the wrong OS is flagged", 'says me/base, expected acme/acme-os' in out and code == 1, out)

code, out = run(ROOT, FakeGitHub(REPOS, branches={"me/blog": "feature-x"}))
case("a stray default branch is flagged", "default branch is feature-x" in out and code == 1, out)

code, out = run(ROOT, FakeGitHub(REPOS, broken=("acme/acme-os",)))
case("an unreachable repo is named, not hidden", "not reached: no access (HTTP 403)" in out and code == 1, out)
case("nothing below an unreachable OS is guessed", "acme/ads" not in out, out)

case("a name off the convention gets a note, not an error",
     "`ads-` repos report to `ads-os`" in run(ROOT, FakeGitHub(REPOS))[1] and run(ROOT, FakeGitHub(REPOS))[0] == 0)
NAMED = projects("none", ("me/me-blog", "Blog", "active"), ("acme/acme-os", "Client OS: Acme", "active"))
NAMED_REPOS = {
    "me/me-blog": {".kit-lock": lock(5), "_meta/projects.md": projects("me/me-os")},
    "acme/acme-os": {".kit-lock": lock(5), "_meta/projects.md": projects("me/me-os", ("acme/acme-shop", "Shop", "active"))},
    "acme/acme-shop": {".kit-lock": lock(5), "_meta/projects.md": projects("acme/acme-os")},
}
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp); (root / "_meta").mkdir()
    (root / "_meta" / "projects.md").write_text(NAMED, encoding="utf-8")
    (root / ".kit-lock").write_text(lock(5), encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cascade.main(["cascade.py", "--repo", "me/me-os", "--kit-version", "5"], gh=FakeGitHub(NAMED_REPOS), root=root)
    out = out.getvalue()
case("a tree that follows the naming convention gets no note", "name:" not in out and code == 0, out)
nn = cascade.tree.naming_note
case("an OS under another OS gets a note", nn("acme/acme-os", "me/x-os", "me/me-os") is not None)
case("the personal OS's own name is free for its OS rows", nn("acme/acme-os", "me/base", "me/base") is None)

tree, read_public = cascade.tree, cascade.tree.public_text
tree.public_text = lambda repo, path, ref=None: "version: 7\n"
case("the kit version comes from gh when gh reaches the kit", tree.current_kit(FakeGitHub({})) == 5)
no_access = FakeGitHub({}, broken=("base-kit-os/base-kit-os",))
case("without access to the kit repo, its version is read as a public file", tree.current_kit(no_access) == 7)
tree.public_text = read_public

print(f"\n{sum(results)}/{len(results)} correct")
sys.exit(0 if all(results) else 1)
