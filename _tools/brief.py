# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""brief.py — the one-screen index an agent reads when it starts work in a workspace.

Prints, for one workspace: a setup warning in a kit repo whose AGENTS.md still has [[PENDING]], its open problems, its recent decisions (and the last method decisions, tagged [base]), its
learnings, the status of each stage read from disk (latest output, check.md verdict) and how many inbox items wait.
Nothing is stored twice: every line comes from files that already exist, so the brief can
never drift from the repo. Read the details only where the brief points.

Run from the repo root:  python -I _tools/brief.py <workspace>     (Windows: py -I _tools/brief.py <workspace>)
<workspace> is a folder: shop, consulting, consulting/clients/acme. Its first part is the
tag used in memory/ entries ("[shop]"); "[base]" entries are always included. In a project repo
without workspaces use "." — the tag is then the repo folder name.
Options:  --decisions N  (the workspace's recent decisions shown, default 8; the last 3 [base] decisions always follow)
Standard library only. Read-only. Exit 0, or 2 if the workspace folder does not exist.

Idea borrowed from claude-mem (Alex Newman, Apache-2.0): an index first, details on demand.
None of its code is used; this is a plain read of the repo's own files.
"""
import re
import sys
from pathlib import Path

WIDTH = 160  # max chars per printed line, so the brief stays one screen
BASE_DECISIONS = 3  # base-wide decisions shown under the workspace's own
SKIP = {"_archive", ".git", "node_modules", "__pycache__", ".venv", "venv"}
ENTRY = re.compile(r"^- (\d{4}-\d{2}-\d{2}) \[([^\]]+)\] (.+)$")


def cut(text):
    text = " ".join(text.split())
    return text if len(text) <= WIDTH else text[:WIDTH - 3] + "..."


def entries(path, tags):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = ENTRY.match(line)
        if m and m.group(2) in tags:
            out.append(f"{m.group(1)} [{m.group(2)}] {m.group(3)}")
    return out


def open_problems(root, tag):
    out = []
    for p in sorted((root / "problems").glob("*.md")):
        parts = p.stem.split("_")
        if p.name == "README.md" or len(parts) < 3 or parts[1] not in (tag, "base"):
            continue
        lines = p.read_text(encoding="utf-8").splitlines() or [""]
        status = next((l.split(":", 1)[1].strip() for l in lines if l.startswith("status:")), "open")
        if status == "open":
            out.append(f"{p.name} — {lines[0].lstrip('# ').strip()}")
    return out


def stages(ws):
    out = []
    for stage in sorted(ws.rglob("stages/*")):
        if not stage.is_dir() or SKIP.intersection(stage.relative_to(ws).parts):
            continue
        output = stage / "output"
        done = sorted(f.name for f in output.glob("*") if f.is_file() and f.name not in (".gitkeep", "check.md")) if output.is_dir() else []
        check = output / "check.md"
        verdict = check.read_text(encoding="utf-8").splitlines()[0].strip() if check.exists() and check.stat().st_size else "no check.md"
        name = stage.relative_to(ws).as_posix()
        out.append(f"{name}: {len(done)} output(s), latest {done[-1]} · {verdict}" if done else f"{name}: empty")
    return out


def inbox_status(root):
    """One line: how many items wait in inbox/inbox.md and the oldest date; [] if there is no inbox."""
    p = root / "inbox" / "inbox.md"
    if not p.exists():
        return []
    dates = [l[2:12] for l in p.read_text(encoding="utf-8").splitlines() if re.match(r"^- \d{4}-\d{2}-\d{2} ", l)]
    if not dates:
        return []
    return [f"{len(dates)} item(s) waiting, oldest {min(dates)} · review with skills/weekly-review.md"]


def brief(root, workspace, n_decisions=8):
    root, ws = Path(root), Path(root) / workspace
    parts = Path(workspace).parts
    tag = parts[0] if parts else ws.resolve().name.lower()  # "." in a project repo: the repo folder name
    tags = {tag, "base"}
    sections = [
        ("Open problems", open_problems(root, tag), "none"),
        (f"Decisions [{tag}] (last {n_decisions})", entries(root / "memory" / "decisions.md", {tag})[-n_decisions:], "none"),
        (f"Decisions [base] (last {BASE_DECISIONS})", entries(root / "memory" / "decisions.md", {"base"})[-BASE_DECISIONS:], "none"),
        ("Learnings", entries(root / "memory" / "learnings.md", tags), "none"),
        ("Stages (status from disk)", stages(ws), "no stages yet"),
        ("Inbox", inbox_status(root), "empty"),
    ]
    out = [f"# Brief: {workspace}  (tags {', '.join(sorted(tags))})"]
    agents = root / "AGENTS.md"  # setup is per repo: only the root AGENTS.md counts
    if (root / ".kit-lock").exists() and agents.exists():
        text = re.sub(r"`[^`]*`", "", agents.read_text(encoding="utf-8"))  # a rule that names the marker is not a gap
        pending = text.count("[[PENDING:")
        if pending:
            out.append(f"\nSetup pending: AGENTS.md has {pending} [[PENDING]] line(s). Run skills/project-setup.md first.")
    for title, lines, empty in sections:
        out.append(f"\n## {title}")
        out.extend(f"- {cut(l)}" for l in lines) if lines else out.append(f"- {empty}")
    out.append(f"\nMore: open {workspace}/AGENTS.md; search with python -I _tools/recall.py <words>.")
    return "\n".join(out)


def main(argv):
    n, words = 8, []
    it = iter(argv)
    for a in it:
        if a == "--decisions":
            n = int(next(it, "8"))
        else:
            words.append(a)
    if len(words) != 1:
        print(__doc__.strip().splitlines()[0])
        print("usage: python -I _tools/brief.py [--decisions N] <workspace>")
        return 2
    workspace = words[0].rstrip("/") or "."
    if not Path(workspace).is_dir():
        print(f"no such workspace folder: {workspace}")
        return 2
    print(brief(".", workspace, n))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
