# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE)
"""kit.py — install or refresh base-kit-os in a project repo (lives in base-kit-os; not copied).

The kit is the set of files listed in `kit/manifest.txt`: METHOD.md, guardrails, tools,
memory/ and problems/ scaffolding, method skills, CI, LICENSE and NOTICE. This repo is the
only home of each file; projects get copies that `update` refreshes.

Run from the root of a base-kit-os clone:
  python -I _tools/kit.py install <project-folder> [--dry-run]
  python -I _tools/kit.py update  <project-folder> [--dry-run]
  python -I _tools/kit.py ask "<request>"      the workflow and first calls for a request (_tools/ask.py)
install and update do the same safe thing; update is the name to use once a repo has the kit.
  - owned files: written if missing; refreshed only if the project copy is unchanged since the
    last kit run (its hash matches .kit-lock). A copy edited in the project, or a file that
    existed before the kit, is NOT touched: it is reported as a conflict to merge by hand.
  - seed files: written only if missing; afterwards the project owns them. One exception,
    additive only: a kit skill missing from the project's skills/README.md index gets its row appended.
  - Nothing is ever deleted. Files dropped from the manifest are reported, not removed.
  - No git commands: review the changes with `git status` in the project and commit there.
Writes `.kit-lock` in the project: kit version and the hash of every owned file it wrote. It holds no
date, so running update twice with no kit change leaves the project unchanged.
Exit 0 = done with no conflicts; 1 = conflicts to review; 2 = bad usage.
Standard library only.
"""
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
MANIFEST = BASE / "kit" / "manifest.txt"
SEED = BASE / "kit" / "_templates"
LOCK = ".kit-lock"
SOURCE_NAME = "base-kit-os"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest():
    """(version, [(kind, project_path, source_path)]). Line: kind path [< source]."""
    version, entries = "?", []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("version:"):
            version = line.split(":", 1)[1].strip()
            continue
        left, _, src = line.partition("<")
        kind, path = left.split()
        src = src.strip() or path
        for p in (path, src):
            if ".." in Path(p).parts or Path(p).is_absolute():
                raise ValueError(f"bad manifest line: {line}")
        if kind not in ("owned", "seed"):
            raise ValueError(f"bad manifest line: {line}")
        entries.append((kind, path, src))
    return version, entries


def source(kind, src):
    return ((SEED if kind == "seed" else BASE) / src).read_bytes()


def read_lock(target):
    lock = target / LOCK
    if not lock.exists():
        return {}
    out = {}
    for line in lock.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            digest, path = line.split("  ", 1)
            out[path] = digest
    return out


def index_skills(target, entries, dry):
    """Add an index row to the project's skills/README.md for each kit skill it lacks.
    The project owns that file: rows are only appended after the last table row, never changed."""
    index = target / "skills" / "README.md"
    if not index.exists():
        return ""
    text = index.read_text(encoding="utf-8")
    kit_rows = {}
    for line in (SEED / "skills" / "README.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| `([^`]+\.md)` \|", line)
        if m:
            kit_rows[m.group(1)] = line
    missing = [Path(p).name for k, p, _ in entries if k == "owned" and p.startswith("skills/") and p.endswith(".md")
               and f"`{Path(p).name}`" not in text]
    if not missing:
        return ""
    rows = [kit_rows.get(name, f"| `{name}` | (from base-kit-os) |") for name in missing]
    if not dry:
        lines = text.splitlines()
        last = max((i for i, l in enumerate(lines) if l.startswith("| `")), default=len(lines) - 1)
        index.write_text("\n".join(lines[:last + 1] + rows + lines[last + 1:]) + "\n", encoding="utf-8")
    return f"index     skills/README.md (+ {', '.join(missing)})"


def run(target, dry=False):
    target = Path(target).resolve()
    if not target.is_dir():
        return 2, [f"not a folder: {target}"]
    if target == BASE:
        return 2, ["the target is base-kit-os itself; give a project folder"]
    version, entries = manifest()
    old_lock, new_lock, report, conflicts = read_lock(target), {}, [], 0
    for kind, path, src in entries:
        new = source(kind, src)
        dest = target / path
        if not dest.exists():
            report.append(f"add       {path}")
            if not dry:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(new)
            if kind != "seed":
                new_lock[path] = sha(new)
            continue
        if kind == "seed":
            report.append(f"keep      {path} (the project owns it)")
            if path == ".claude/settings.json" and "guard.py" not in dest.read_text(encoding="utf-8", errors="replace"):
                report.append("  note    .claude/settings.json has no guard.py hook: add it by hand (see _guardrails/README.md)")
            continue
        current = sha(dest.read_bytes())
        if current == sha(new):
            report.append(f"same      {path}")
            new_lock[path] = current
        elif old_lock.get(path) == current:
            report.append(f"update    {path}")
            if not dry:
                dest.write_bytes(new)
            new_lock[path] = sha(new)
        else:
            conflicts += 1
            why = "edited in the project" if path in old_lock else "existed before the kit"
            report.append(f"CONFLICT  {path} ({why}; not touched — merge by hand)")
            if path in old_lock:
                new_lock[path] = old_lock[path]
    index_note = index_skills(target, entries, dry)
    if index_note:
        report.append(index_note)
    listed = {p for _, p, _ in entries}
    for path in sorted(set(old_lock) - listed):
        report.append(f"dropped   {path} (no longer in the kit; left in place — remove by hand if unused)")
    if not dry:
        lines = [f"# kit version {version} · from {SOURCE_NAME} · written by _tools/kit.py",
                 "# Files below are refreshed from base-kit-os: do not edit them here."]
        lines += [f"{d}  {p}" for p, d in sorted(new_lock.items())]
        (target / LOCK).write_text("\n".join(lines) + "\n", encoding="utf-8")
    report.append(f"{'(dry run) ' if dry else ''}kit version {version}: {len(entries)} files, {conflicts} conflict(s)")
    return (1 if conflicts else 0), report


def main(argv):
    if argv[:1] == ["ask"]:
        spec = importlib.util.spec_from_file_location("ask", Path(__file__).with_name("ask.py"))
        ask = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ask)
        return ask.main(argv[1:], root=BASE)
    args = [a for a in argv if a != "--dry-run"]
    if len(args) != 2 or args[0] not in ("install", "update"):
        print(__doc__.strip().splitlines()[0])
        print('usage: python -I _tools/kit.py install|update <project-folder> [--dry-run]  |  ask "<request>"')
        return 2
    code, report = run(args[1], dry="--dry-run" in argv)
    print("\n".join(report))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
