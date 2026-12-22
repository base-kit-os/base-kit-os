# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""tree.py — reads the reporting tree in _meta/projects.md one way, for every script and agent.

Reporting is a tree: project → its OS → the owner's personal OS (`reports/README.md`, "Levels").
Each repo's `_meta/projects.md` holds one "Reports to:" line and a table of the repos directly below it:
  | Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |
`Status` is `active` or `inactive`; a missing column or an empty cell counts as active. A row whose
"What it is" starts with "Client OS" stands for a client's OS.

Used as a library by checks.py (check TREE), report.py, cascade.py and review_inputs.py, and as a command:
  python -I _tools/tree.py [folder]     prints where this repo sits and the repos below it
It also holds the small GitHub reader (`gh api`) the cascade and the weekly review inputs share.
Standard library only. Read-only.
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
ROW = re.compile(r"^\|\s*`?([^`|\s]+/[^`|\s]+)`?\s*\|")
TOP_WORDS = ("none", "this repo")
STATUSES = ("active", "inactive")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse(text):
    """The tree as one dict:
    reports_to: owner/repo above, "none" at the top, "pending" while setup is pending, None if the line is missing;
    reports_to_lines, legacy (an old "Main repo:" line), header (column names, lower case),
    rows: [{repo, line, cells, status, active, client_os}]."""
    t = {"reports_to": None, "reports_to_lines": [], "legacy": False, "header": [], "rows": []}
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith(("Reports to:", "Main repo:")):
            t["legacy"] |= line.startswith("Main repo:")
            t["reports_to_lines"].append(n)
            value = line.split(":", 1)[1].strip()
            low = value.lower().strip("`* ")
            m = REPO.search(value.split("(")[0])
            if low.startswith("[[pending"):
                t["reports_to"] = "pending"
            elif not low or low.startswith(TOP_WORDS):
                t["reports_to"] = "none"
            else:
                t["reports_to"] = m.group(0) if m else value
            continue
        if not line.startswith("|"):
            continue
        row = cells(line)
        low = [c.lower() for c in row]
        if "repo" in low:
            t["header"] = low
            continue
        m = ROW.match(line)
        if not m:
            continue
        status = ""
        if "status" in t["header"]:
            i = t["header"].index("status")
            status = low[i] if i < len(low) else ""
        what = row[1] if len(row) > 1 else ""
        t["rows"].append({
            "repo": m.group(1), "line": n, "cells": row, "status": status or "active",
            "active": not status.startswith("inactive"), "client_os": what.lower().startswith("client os"),
        })
    return t


def read(root):
    """parse() of root/_meta/projects.md, or None when the repo has no such file."""
    p = Path(root) / "_meta" / "projects.md"
    return parse(p.read_text(encoding="utf-8")) if p.exists() else None


def active(t):
    return [r["repo"] for r in (t or {}).get("rows", []) if r["active"]]


def problems(t, own_owner=None):
    """Yield (line, message) for every way this table breaks the tree. own_owner: the GitHub account
    of this repo, if known; its other repos are never taken for a client's projects."""
    if not t["reports_to_lines"]:
        yield 0, 'missing the "Reports to:" line (owner/repo of the repo above, or "none" in the personal OS)'
        return
    if len(t["reports_to_lines"]) > 1:
        yield t["reports_to_lines"][1], 'more than one "Reports to:" line; keep one'
    if t["legacy"]:
        yield t["reports_to_lines"][0], 'old "Main repo:" line; rename it to "Reports to:" (same value)'
    if t["rows"] and not t["header"]:
        yield t["rows"][0]["line"], "table rows without a header row (| Repo | ... |)"
    seen, up = set(), t["reports_to"]
    for r in t["rows"]:
        if r["repo"] in seen:
            yield r["line"], f"{r['repo']} is listed twice"
        seen.add(r["repo"])
        if r["repo"] == up:
            yield r["line"], f"{r['repo']} is the repo this one reports to; it cannot also be below it"
        if t["header"] and len(r["cells"]) != len(t["header"]):
            yield r["line"], f"row has {len(r['cells'])} cells; the header has {len(t['header'])}"
        if "status" in t["header"] and r["status"] not in STATUSES:
            yield r["line"], f'status "{r["status"]}" must be "active" or "inactive"'
    clients = {r["repo"].split("/")[0] for r in t["rows"] if r["client_os"]} - {own_owner}
    if up == "none":
        for r in t["rows"]:
            if not r["client_os"] and r["repo"].split("/")[0] in clients:
                yield r["line"], (f"{r['repo']} looks like a client's project (same account as a Client OS row): "
                                  "list it in that client's OS, never in the personal OS")
    elif t["rows"]:
        for r in t["rows"]:
            if r["client_os"]:
                yield r["line"], f"{r['repo']} is a Client OS row, allowed only in the personal OS (Reports to: none)"


def own_repo(root="."):
    """owner/repo of this checkout, from the origin remote; None if unknown."""
    try:
        url = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r"[:/]([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$", url)
    return m.group(1) if m else None


def kit_version_text(text):
    m = re.search(r"kit version (\d+)", text or "")
    return int(m.group(1)) if m else None


def name_of(repo):
    return (repo or "").split("/")[-1].lower()


def naming_note(repo, parent, root):
    """The naming convention (reports/README.md, "Names"), or None when the repo follows it.
    `<prefix>-os` is an OS and reports to the personal OS (the root); `<prefix>-<anything>` reports to `<prefix>-os`.
    The personal OS's own name is free. A note, never an error: renaming a repo is the owner's call."""
    name, up = name_of(repo), name_of(parent)
    if name.endswith("-os"):
        return None if parent == root else f"an OS (`-os`) reports to the personal OS, not to {up}"
    prefix = name.split("-", 1)[0] if "-" in name else name
    want = f"{prefix}-os"
    if up == want or (parent == root and name_of(root) == want):
        return None
    return f"name: `{prefix}-` repos report to `{want}` (it reports to {up or 'this repo'})"


class Unreachable(Exception):
    pass


def public_text(repo, path, ref=None):
    """A file of a public repo, read without signing in."""
    from urllib.request import urlopen
    try:
        with urlopen(f"https://raw.githubusercontent.com/{repo}/{ref or 'main'}/{path}", timeout=30) as r:
            return r.read().decode("utf-8")
    except OSError as e:
        raise Unreachable(f"{repo}: {e}")


def current_kit(gh):
    """The kit version on base-kit-os (BASE_KIT_REPO, BASE_KIT_REF), from `version:` in kit/manifest.txt."""
    import os
    repo = os.environ.get("BASE_KIT_REPO", "base-kit-os/base-kit-os")
    ref = os.environ.get("BASE_KIT_REF") or None
    try:
        text = gh.text(repo, "kit/manifest.txt", ref)
    except Unreachable:  # signed in, but only to the owner's own repos: the kit is public, so read it without an account
        text = public_text(repo, "kit/manifest.txt", ref)
    m = re.search(r"^version:\s*(\d+)", text or "", re.M)
    if not m:
        raise Unreachable(f"no version in {repo} kit/manifest.txt")
    return int(m.group(1))


def default_branch(gh, repo):
    """(default branch, True when it is not main although a main branch exists: scheduled workflows run there)."""
    branch = (gh.json(f"repos/{repo}") or {}).get("default_branch", "main")
    return branch, branch != "main" and gh.json(f"repos/{repo}/branches/main") is not None


class GitHub:
    """Reads repos through `gh api` (the GitHub CLI, signed in). text() returns None for a missing file."""

    def api(self, path, *args):
        r = subprocess.run(["gh", "api", *args, path], capture_output=True, text=True, timeout=60)
        if r.returncode:
            if "Not Found" in r.stdout + r.stderr or "404" in r.stderr:
                return None
            msg = (r.stderr or r.stdout).strip()
            code = re.search(r"HTTP \d{3}", msg)
            first = re.split(r"(?<=[.!?])\s", msg.splitlines()[0] if msg else "gh failed")[0][:90]
            raise Unreachable(first + (f" ({code.group(0)})" if code and code.group(0) not in first else ""))
        return r.stdout

    def text(self, repo, path, ref=None):
        q = f"?ref={ref}" if ref else ""
        return self.api(f"repos/{repo}/contents/{path}{q}", "-H", "Accept: application/vnd.github.raw")

    def json(self, path):
        import json
        out = self.api(path)
        return None if out is None else json.loads(out)


def main(argv):
    root = Path(argv[1]) if len(argv) > 1 else Path(".")
    t = read(root)
    if t is None:
        print("no _meta/projects.md: this repo lists no repos below it")
        return 0
    print(f"Reports to: {t['reports_to']}")
    for r in t["rows"]:
        kind = "client OS" if r["client_os"] else "project"
        print(f"  {r['repo']:<40} {kind:<10} {r['status']}")
    print(f"{len(active(t))} active, {len(t['rows']) - len(active(t))} inactive")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
