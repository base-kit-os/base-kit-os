# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""cascade.py — "update the kit in all my projects", walked by code instead of by hand (skills/kit-update.md).

From this repo's _meta/projects.md it walks the reporting tree level by level (tree.py): every active repo
below, and through each OS below, that OS's own active repos. For each repo it reads the kit version in its
`.kit-lock` and its "Reports to:" line on GitHub, and prints one table: repo, the OS it is under, status,
kit version, what to do. An inactive repo is skipped with everything below it. A repo whose name breaks the
naming convention (`<prefix>-*` under `<prefix>-os`, every `-os` under the personal OS) gets a note, not an error.
With --dispatch it starts the `kit-update` workflow of every active repo behind the kit (Actions › kit-update),
which opens that repo's own pull request; nothing is merged. Without it, it only reads.

Run from the repo root:  python -I _tools/cascade.py [--dispatch] [--kit-version N] [--repo owner/name]
  --kit-version  the current kit version (default: `version:` in base-kit-os's kit/manifest.txt on GitHub;
                 BASE_KIT_REPO and BASE_KIT_REF change where it is read)
  --repo         this repo's owner/name (default: the origin remote)
Needs the GitHub CLI (`gh`) signed in with read access to every repo in the tree.
Exit 0 = every active repo reached and in its right place; 1 = a repo not reached, or a tree mismatch.
Standard library only.
"""
import importlib.util
import sys
from pathlib import Path


def load_tree():
    spec = importlib.util.spec_from_file_location("tree", Path(__file__).with_name("tree.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tree = load_tree()


def walk(gh, root_repo, root_tree, root_kit, kit, dispatch=False):
    """Rows of the table, in walking order: dicts with repo, under, status, kit, action, ok."""
    out = [{"repo": root_repo or "(this repo)", "under": "-", "status": "active", "kit": root_kit,
            "action": action(root_kit, kit, "update it here (skills/kit-update.md)"), "ok": True}]
    seen = {root_repo}
    level = [(root_repo, root_tree)]
    while level:
        nxt = []
        for parent, t in level:
            for r in (t or {}).get("rows", []):
                row = {"repo": r["repo"], "under": parent or "(this repo)", "status": r["status"], "kit": None, "ok": True}
                out.append(row)
                if r["repo"] in seen:
                    row.update(action="listed twice in the tree: fix _meta/projects.md", ok=False)
                    continue
                seen.add(r["repo"])
                if not r["active"]:
                    row["action"] = "skipped (inactive), with everything below it"
                    continue
                try:
                    branch, stray = tree.default_branch(gh, r["repo"])
                    lock = gh.text(r["repo"], ".kit-lock")
                    child = gh.text(r["repo"], "_meta/projects.md")
                except tree.Unreachable as e:
                    row.update(action=f"not reached: {e}", ok=False)
                    continue
                if stray:  # scheduled workflows (kit-update, weekly-report) run on the default branch
                    row.update(action=f"default branch is {branch}, not main: set main as default in Settings › General", ok=False)
                    continue
                row["kit"] = tree.kit_version_text(lock)
                child_tree = tree.parse(child) if child else None
                up = child_tree["reports_to"] if child_tree else None
                if parent and up != parent:
                    row.update(action=f'its "Reports to:" says {up or "nothing"}, expected {parent}: fix it in that repo', ok=False)
                    continue
                row["action"] = action(row["kit"], kit, "dispatch kit-update")
                note = tree.naming_note(r["repo"], parent, root_repo)
                if note:
                    row["action"] += f"; {note} (rename, or keep it as an exception)"
                if dispatch and row["kit"] != kit:
                    try:
                        gh.api(f"repos/{r['repo']}/actions/workflows/kit-update.yml/dispatches",
                               "-X", "POST", "-f", f"ref={branch}")
                        row["action"] = "kit-update started: its pull request opens in a few minutes"
                    except tree.Unreachable as e:
                        row.update(action=f"could not start kit-update: {e}", ok=False)
                if child_tree and child_tree["rows"]:
                    nxt.append((r["repo"], child_tree))
        level = nxt
    return out


def action(have, kit, todo):
    if have is None:
        return "no kit (.kit-lock missing): install it from base-kit-os"
    if have == kit:
        return "current"
    return f"behind ({have} → {kit}): {todo}"


def table(rows, kit):
    lines = [f"Kit version on base-kit-os: {kit}", "",
             "| Repo | Under | Status | Kit | Action |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| `{r['repo']}` | {r['under']} | {r['status']} | {r['kit'] if r['kit'] is not None else '-'} | {r['action']} |")
    return "\n".join(lines)


def main(argv, gh=None, root=Path(".")):
    args = argv[1:]
    dispatch = "--dispatch" in args
    opt = lambda name: args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else None
    gh = gh or tree.GitHub()
    try:
        kit = int(opt("--kit-version")) if opt("--kit-version") else tree.current_kit(gh)
    except tree.Unreachable as e:
        print(f"Could not read the kit version: {e}. Pass --kit-version N.")
        return 1
    lock = root / ".kit-lock"
    root_kit = tree.kit_version_text(lock.read_text(encoding="utf-8")) if lock.exists() else None
    rows = walk(gh, opt("--repo") or tree.own_repo(root), tree.read(root), root_kit, kit, dispatch)
    print(table(rows, kit))
    bad = [r for r in rows if not r["ok"]]
    print(f"\n{len(rows)} repos, {sum(r['status'] == 'active' for r in rows)} active, {len(bad)} to fix")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
