# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""review_inputs.py — gathers what the weekly review reads (skills/weekly-review.md, step 1), the same way every week.

For this repo and each **active** repo directly below it in _meta/projects.md (tree.py), from GitHub:
  - kit version in `.kit-lock` against the kit's current version
  - this week's report: its open "Weekly report" pull request (or the file on the default branch),
    `status: draft` or `final`, comments on that pull request, and for a client OS whether its projects summary is written
  - lines waiting in inbox/inbox.md, open pull requests that change inbox/, and `inbox-YYYY-Www` branches with no pull request
  - a wrong "Reports to:" or a default branch that is not main
Plus this repo's `_candidates/` files and the inactive repos, named once. It prints one markdown page;
the agent and the owner do the routing and priorities from it. It never answers a report or changes a file.

Run from the repo root:  python -I _tools/review_inputs.py [--today YYYY-MM-DD] [--kit-version N] [--repo owner/name]
Needs the GitHub CLI (`gh`) signed in with read access to the repos below. Standard library only.
Exit 0 = every active repo read; 1 = a repo not reached (named in the page).
"""
import datetime as dt
import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("tree", Path(__file__).with_name("tree.py"))
tree = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tree)

INBOX_BRANCH = re.compile(r"(^|/)inbox-\d{4}-W\d{2}$")
SUMMARY_PENDING = "[[PENDING: projects summary"


def pages(gh, path, limit=5):
    out = []
    for n in range(1, limit + 1):
        batch = gh.json(f"{path}{'&' if '?' in path else '?'}per_page=100&page={n}") or []
        out += batch
        if len(batch) < 100:
            break
    return out


def inbox_waiting(text):
    dates = sorted(l[2:12] for l in (text or "").splitlines() if re.match(r"^- \d{4}-\d{2}-\d{2} ", l))
    return f"{len(dates)}, oldest {dates[0]}" if dates else "0"


def facts(gh, repo, week, kit, parent=None, client_os=False):
    """One dict of facts for one repo; raises tree.Unreachable when it cannot be read."""
    f = {"repo": repo, "notes": []}
    branch, stray = tree.default_branch(gh, repo)
    if stray:
        f["notes"].append(f"default branch is {branch}, not main: set main as default (scheduled workflows run there)")
    f["kit"] = tree.kit_version_text(gh.text(repo, ".kit-lock"))
    if f["kit"] != kit:
        f["notes"].append(f"kit {f['kit'] or 'missing'} → {kit}: start its kit-update")
    if parent:
        t = tree.parse(gh.text(repo, "_meta/projects.md") or "")
        if t["reports_to"] != parent:
            f["notes"].append(f'its "Reports to:" says {t["reports_to"] or "nothing"}, expected {parent}')
    pulls = pages(gh, f"repos/{repo}/pulls?state=open")
    report_pr = next((p for p in pulls if p["head"]["ref"].endswith(f"weekly-report/{week}")), None)
    ref = report_pr["head"]["ref"] if report_pr else None
    text = gh.text(repo, f"reports/{week}.md", ref)
    if text is None:
        f["report"] = "missing"
    else:
        status = "final" if "status: final" in text else "draft" if "status: draft" in text else "no status"
        f["report"] = status
        if report_pr:
            full = gh.json(f"repos/{repo}/pulls/{report_pr['number']}") or {}
            n = full.get("comments", 0) + full.get("review_comments", 0)
            f["report"] += f", [PR {report_pr['number']}]({report_pr['html_url']}), {n} comment{'s' * (n != 1)}"
        if client_os and SUMMARY_PENDING in text:
            f["notes"].append("projects summary not written yet (its own review writes it first)")
    f["inbox"] = inbox_waiting(gh.text(repo, "inbox/inbox.md"))
    inbox_prs = []
    for p in pulls:
        files = gh.json(f"repos/{repo}/pulls/{p['number']}/files?per_page=100") or []
        if any(x["filename"].startswith("inbox/") for x in files):
            inbox_prs.append(f"[{p['number']}]({p['html_url']})")
    f["inbox_prs"] = ", ".join(inbox_prs) or "-"
    heads = {p["head"]["ref"] for p in pulls}
    orphans = [b["name"] for b in pages(gh, f"repos/{repo}/branches") if INBOX_BRANCH.search(b["name"]) and b["name"] not in heads]
    f["orphans"] = ", ".join(f"`{b}`" for b in orphans) or "-"
    return f


def page(rows, unreached, inactive, candidates, kit, week):
    out = [f"# Weekly review inputs — {week}", "", f"Kit version on base-kit-os: {kit}", "",
           "| Repo | Kit | Report | Inbox waiting | Inbox pull requests | Inbox branches with no PR | To note |",
           "|---|---|---|---|---|---|---|"]
    for f in rows:
        out.append(f"| `{f['repo']}` | {f['kit'] or '-'} | {f['report']} | {f['inbox']} | {f['inbox_prs']} | {f['orphans']} | {'; '.join(f['notes']) or '-'} |")
    for repo, why in unreached:
        out.append(f"| `{repo}` | - | - | - | - | - | not reached: {why} |")
    out += ["", f"Inactive (skipped): {', '.join(f'`{r}`' for r in inactive) or 'none'}",
            f"Candidates in `_candidates/`: {', '.join(f'`{c}`' for c in candidates) or 'none'}"]
    return "\n".join(out)


def main(argv, gh=None, root=Path(".")):
    args = argv[1:]
    opt = lambda name: args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else None
    gh = gh or tree.GitHub()
    today = dt.date.fromisoformat(opt("--today")) if opt("--today") else dt.date.today()
    y, w, _ = today.isocalendar()
    week = f"{y}-W{w:02d}"
    try:
        kit = int(opt("--kit-version")) if opt("--kit-version") else tree.current_kit(gh)
    except tree.Unreachable as e:
        print(f"Could not read the kit version: {e}. Pass --kit-version N.")
        return 1
    me = opt("--repo") or tree.own_repo(root)
    t = tree.read(root) or {"rows": []}
    targets = ([(me, None, False)] if me else []) + [(r["repo"], me, r["client_os"]) for r in t["rows"] if r["active"]]
    rows, unreached = [], []
    for repo, parent, client in targets:
        try:
            rows.append(facts(gh, repo, week, kit, parent, client))
        except tree.Unreachable as e:
            unreached.append((repo, e))
    inactive = [r["repo"] for r in t["rows"] if not r["active"]]
    cand = sorted(p.name for p in (root / "_candidates").glob("*.md")) if (root / "_candidates").exists() else []
    print(page(rows, unreached, inactive, cand, kit, week))
    return 1 if unreached else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
