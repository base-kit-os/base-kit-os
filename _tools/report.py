# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""report.py — the weekly report a repo sends to the repo it reports to (see reports/README.md).

Writes reports/YYYY-Www.md from facts already in the repo, for the last 7 days:
work merged into the current branch (git log, first parent), problems opened, still open and closed,
new decisions and learnings in memory/, what waits in the inbox and the kit version.
It ends with 2 to 4 questions for the person responsible, built from those facts, so they answer
instead of writing from scratch. It starts as "status: draft": the owner reviews it with the answers and
sets "status: final" (check REPORT in checks.py fails until then). The weekly review of the repo above (skills/weekly-review.md) reads them.
A repo that reports up and has linked projects of its own (a client OS, see _meta/projects.md) gets a "Projects summary"
section: its own weekly review fills it, so the repo above reads one summary instead of every project.

Run from the repo root:  python -I _tools/report.py [--today YYYY-MM-DD] [--print]
  --today  the day the week ends (default: today); the week is the ISO week of that day
  --print  print the report instead of writing it
Never overwrites a report that exists (its answers may be in it). Standard library only.
Exit 0 (written, printed or already there), 2 if this is not a git repo.
"""
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

ENTRY = re.compile(r"^- (\d{4}-\d{2}-\d{2}) \[([^\]]+)\] (.+)$")
MERGE = re.compile(r"^Merge pull request #(\d+) from \S+")
DATED = re.compile(r"^(\d{4}-\d{2}-\d{2})_")
WIDTH = 140


def cut(text):
    text = " ".join(text.split())
    return text if len(text) <= WIDTH else text[:WIDTH - 3] + "..."


def git(root, *args):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def merged(root, since):
    """Work that reached the current branch since `since`: one line per pull request or direct commit."""
    out = git(root, "log", "--first-parent", f"--since={since.isoformat()} 00:00", "--format=%H%x1f%s%x1f%b%x1e") or ""
    lines = []
    for rec in out.split("\x1e"):
        if not rec.strip():
            continue
        sha, subject, body = (rec.strip().split("\x1f", 2) + ["", ""])[:3]
        m = MERGE.match(subject)
        if m:
            # The pull request title is the merge body; if it is empty, use the branch's last commit.
            title = next((l.strip() for l in body.splitlines() if l.strip()), "") or (git(root, "log", "-1", "--format=%s", f"{sha}^2") or subject).strip()
            lines.append(f"#{m.group(1)} {cut(title)}")
        else:
            lines.append(cut(subject))
    return lines


def problems(root, since, today):
    folder = root / "problems"
    changed = git(root, "log", f"--since={since.isoformat()} 00:00", "--no-renames", "--name-only", "--format=", "--", "problems") or ""
    changed = {Path(l).name for l in changed.splitlines() if l.endswith(".md")}
    opened, still, closed = [], [], set()
    for p in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        if p.name == "README.md":
            continue
        text = p.read_text(encoding="utf-8").splitlines() or [""]
        if next((l.split(":", 1)[1].strip() for l in text if l.startswith("status:")), "open") != "open":
            if p.name in changed:
                closed.add(p.name)
            continue
        m = DATED.match(p.name)
        born = dt.date.fromisoformat(m.group(1)) if m else None
        title = text[0].lstrip("# ").strip()
        if born and born >= since:
            opened.append(f"{p.name} — {cut(title)}")
        else:
            age = f"{(today - born).days} days" if born else "age unknown"
            still.append((born or today, f"{p.name} — {cut(title)} ({age})"))
    archived = git(root, "log", f"--since={since.isoformat()} 00:00", "--no-renames", "--diff-filter=A", "--name-only", "--format=", "--", "problems/_archive") or ""
    closed |= {Path(l).name for l in archived.splitlines() if l.endswith(".md")}
    return opened, [s for _, s in sorted(still)], sorted(closed)


def new_entries(path, since):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = ENTRY.match(line)
        if m and dt.date.fromisoformat(m.group(1)) >= since:
            out.append(cut(f"[{m.group(2)}] {m.group(3)}"))
    return out


def inbox(root):
    p = root / "inbox" / "inbox.md"
    if not p.exists():
        return "no inbox"
    dates = sorted(l[2:12] for l in p.read_text(encoding="utf-8").splitlines() if re.match(r"^- \d{4}-\d{2}-\d{2} ", l))
    return f"{len(dates)} waiting, oldest {dates[0]}" if dates else "empty"


def kit_version(root):
    p = root / ".kit-lock"
    m = re.search(r"kit version (\d+)", p.read_text(encoding="utf-8")) if p.exists() else None
    return m.group(1) if m else "unknown"


SUMMARY_PENDING = "[[PENDING: projects summary, written by this repo's weekly review]]"
ROW = re.compile(r"^\|\s*`?([^`|\s]+/[^`|\s]+)`?\s*\|")


def linked(root):
    """From _meta/projects.md: (the repo this one reports to, or None at the top; the active linked repos below it)."""
    p = root / "_meta" / "projects.md"
    if not p.exists():
        return None, []
    up, rows, status = None, [], None
    for line in p.read_text(encoding="utf-8").splitlines():
        cells = [c.strip().lower() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and "repo" in cells:  # header row: find the Status column, if any
            status = cells.index("status") if "status" in cells else None
        if line.startswith(("Reports to:", "Main repo:")):
            value = line.split(":", 1)[1].strip()
            top = not value or value.lower().startswith(("none", "this repo", "[[pending"))
            up = None if top else value
        m = ROW.match(line)
        if m and not (status is not None and len(cells) > status and cells[status].startswith("inactive")):
            rows.append(m.group(1))  # inactive repos are skipped
    return up, rows


REPEATED = "Which piece of work did you do the same way as before this week?"


def questions(work, opened, still):
    qs = []
    if still:
        qs.append(f"`{still[0].split(' — ')[0]}` is still open ({still[0].rsplit('(', 1)[1].rstrip(')')}): what would unblock it, or should it be dropped?")
    elif opened:
        qs.append(f"`{opened[0].split(' — ')[0]}` was opened this week: what does it need from the OS?")
    if not work:
        qs.append("Nothing was merged this week: what got in the way?")
    qs.append("What did you learn this week that the OS should know? One line each.")
    qs.append("What do you need from the OS next week: a decision, a priority, help?")
    if work:  # repeated work shows only in a week with work
        qs.append("Which piece of work did you do the same way as before this week? Name it: done twice, it can become a skill or a script.")
    return qs[:4]


def build(root, today):
    since = today - dt.timedelta(days=6)
    year, week, _ = today.isocalendar()
    label = f"{year}-W{week:02d}"
    work = merged(root, since)
    opened, still, closed = problems(root, since, today)
    decisions = new_entries(root / "memory" / "decisions.md", since)
    learnings = new_entries(root / "memory" / "learnings.md", since)

    def section(title, items, empty="none"):
        return [f"## {title}", *([f"- {i}" for i in items] or [f"- {empty}"]), ""]

    lines = [f"# Weekly report {label} — {root.name}", "",
             f"Week {since.isoformat()} to {today.isoformat()}. Written by `_tools/report.py` from git and the repo's files; "
             "the answers at the end are the responsible person's. Read by the weekly review of the OS this repo reports to.", "",
             "status: draft", "",
             "_Draft until the owner reviews it with the answers and changes the line above to `status: final`; "
             "until then the `REPORT` check fails and the pull request shows ✗._", ""]
    lines += section("Merged", work, "nothing merged")
    lines += section("Problems opened", opened)
    lines += section("Problems still open (blockers)", still)
    lines += section("Problems closed", closed)
    lines += section("Decisions", decisions)
    lines += section("Learnings", learnings)
    lines += ["## State", f"- Inbox: {inbox(root)}", f"- Kit version: {kit_version(root)}", ""]
    up, below = linked(root)
    if up and below:  # a client OS: the repo above reads one summary, never each project's detail
        lines += ["## Projects summary",
                  f"Covers {len(below)} linked project{'' if len(below) == 1 else 's'}. 3 to 5 lines in all, not one per project: what moved, what is blocked, "
                  "what this OS needs from the one above.", "", f"- {SUMMARY_PENDING}", ""]
    lines += ["## Questions for the responsible person",
              "Answer under each question (edit this file in the pull request, or reply in a comment). A short line is enough.", ""]
    for i, q in enumerate(questions(work, opened, still), 1):
        lines += [f"{i}. {q}"]
        if q.startswith(REPEATED):  # an agent that can search the project's past chats fills this line; the answer stays the person's
            lines += ["   Suggested from the project's chats: "]
        lines += ["   Answer: ", ""]
    return label, "\n".join(lines).rstrip() + "\n"


def main(argv):
    root = Path(".").resolve()
    if git(root, "rev-parse", "--git-dir") is None:
        print("not a git repo: run from the repo root")
        return 2
    today = dt.date.today()
    if "--today" in argv:
        today = dt.date.fromisoformat(argv[argv.index("--today") + 1])
    label, text = build(root, today)
    if "--print" in argv:
        print(text, end="")
        return 0
    out = root / "reports" / f"{label}.md"
    if out.exists():
        print(f"{out.relative_to(root).as_posix()} already exists; not overwritten")
        return 0
    out.parent.mkdir(exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(out.relative_to(root).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
