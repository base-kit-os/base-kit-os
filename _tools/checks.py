# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""checks.py — deterministic checks born from corrections (rule 5: turn corrections into checks).

Every time the owner corrects an agent, the fix is a new check here, not only a note in
memory/learnings.md. A check fails the same way every time, whatever model runs it.

Run from the repo root:  python -I _tools/checks.py      (Windows: py -I _tools/checks.py)
Exit 0 = all pass. Exit 1 = at least one failure (printed as  CHECK-ID  path:line  message).
Standard library only. Read-only: it never changes a file.

Generic checks live here and travel with base-kit-os (`kit/manifest.txt`) to every project repo.
Checks of one repo only go in `_tools/checks_local.py` (loaded if present) or, when a regex is
enough, in `_meta/checks.txt` at the root (check REPO-RULE).

Adding a check: write a function that yields (path, line, message), register it in CHECKS
with a short id, add a failing and a passing case to test_checks.py, and point the
learnings.md entry at the id.
"""
import importlib.util
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
SKIP_DIRS = {".git", "_archive", "node_modules", "__pycache__"}


def files(pattern="*"):
    for p in sorted(ROOT.rglob(pattern)):
        if p.is_file() and not SKIP_DIRS.intersection(p.relative_to(ROOT).parts):
            yield p


def rel(p):
    return p.relative_to(ROOT).as_posix()


def prose_lines(text):
    """Yield (line_no, line) outside fenced code blocks, with inline code removed."""
    fenced = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            yield n, re.sub(r"`[^`]*`", "", line)


# --- Checks ---------------------------------------------------------------

def pending_marker():
    """The missing-data marker is [[PENDING]] since 2026-12-05."""
    for p in files("*.md"):
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if "[[PENDIENTE" in line:
                yield p, n, "old marker [[PENDIENTE]]; use [[PENDING: ...]]"


def file_names():
    """No spaces, accents or ñ in file or folder names."""
    for p in files():
        name = rel(p)
        if " " in name or unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode() != name:
            yield p, 0, "file name has a space, an accent or ñ"


OUTPUT_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9-]+_[a-z0-9-]+_v\d+\.[a-z0-9]+$")


def output_names():
    """Files in output/ follow YYYY-MM-DD_topic_type_vN.ext (check.md and .gitkeep are exempt)."""
    for p in files():
        if p.parent.name == "output" and p.name not in ("check.md", ".gitkeep"):
            if not OUTPUT_NAME.match(p.name):
                yield p, 0, "output name must be YYYY-MM-DD_topic_type_vN.ext"


CHECK_HEAD = re.compile(r"^(pass|fail: .+)$")
CHECK_WHO = re.compile(r"built by:\s*(?P<b>[^·]+?)\s*·\s*checked by:\s*(?P<c>.+?)\s*$", re.I)


def check_files():
    """check.md: line 1 is "pass" or "fail: ..."; line 2 names who built and who checked, and they differ."""
    for p in files("check.md"):
        lines = p.read_text(encoding="utf-8").splitlines() + ["", ""]
        if not CHECK_HEAD.match(lines[0].strip()):
            yield p, 1, 'first line must be exactly "pass" or "fail: <criterion and why>"'
        who = CHECK_WHO.search(lines[1])
        if not who:
            yield p, 2, 'second line must end with "built by: X · checked by: Y"'
        elif who["b"].strip().lower() == who["c"].strip().lower():
            yield p, 2, "the builder graded itself; the checker must be a different session or person"


SKILL_MAX_LINES = 80


def skills_lean():
    """Each skill in skills/ is at most 80 lines and listed in the skills/README.md index (keep context lean)."""
    readme = ROOT / "skills" / "README.md"
    index = readme.read_text(encoding="utf-8") if readme.exists() else ""
    for p in sorted((ROOT / "skills").glob("*.md")):
        if p.name == "README.md":
            continue
        n = len(p.read_text(encoding="utf-8").splitlines())
        if n > SKILL_MAX_LINES:
            yield p, 0, f"skill has {n} lines; keep it at {SKILL_MAX_LINES} or fewer, or split it"
        if f"`{p.name}`" not in index:
            yield p, 0, "skill is not listed in the skills/README.md index"


PROBLEM_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9-]+_[a-z0-9-]+\.md$")


def problems():
    """problems/*.md: named YYYY-MM-DD_workspace_topic.md, first line "# <problem>", with Asked, Tried and Blocks headings."""
    for p in sorted((ROOT / "problems").glob("*.md")):
        if p.name == "README.md":
            continue
        if not PROBLEM_NAME.match(p.name):
            yield p, 0, "problem name must be YYYY-MM-DD_workspace_topic.md"
        lines = p.read_text(encoding="utf-8").splitlines() or [""]
        if not lines[0].startswith("# "):
            yield p, 1, 'first line must be "# <the problem in one line>"'
        for h in ("Asked", "Tried", "Blocks"):
            if f"## {h}" not in lines:
                yield p, 0, f'missing heading "## {h}"'


INBOX_ENTRY = re.compile(r"^- \d{4}-\d{2}-\d{2} \[([a-z0-9?-]+)\] \((task|idea|follow-up)\) \S")
INBOX_AREA = re.compile(r"^\|\s*`([a-z0-9-]+)`\s*\|")


def inbox():
    """inbox/inbox.md and inbox/someday.md: each "- " line is "- YYYY-MM-DD [area] (task|idea|follow-up) text",
    with an area listed in inbox/categories.md, or "?" until the weekly review (see inbox/README.md)."""
    folder = ROOT / "inbox"
    cats = folder / "categories.md"
    areas = {"?"}
    if cats.exists():
        areas |= {m.group(1) for l in cats.read_text(encoding="utf-8").splitlines() if (m := INBOX_AREA.match(l))}
    for name in ("inbox.md", "someday.md"):
        p = folder / name
        if not p.exists():
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if not line.startswith("- "):
                continue
            m = INBOX_ENTRY.match(line)
            if not m:
                yield p, n, "inbox line must be: - YYYY-MM-DD [area] (task|idea|follow-up) text"
            elif m.group(1) not in areas:
                yield p, n, f'area "{m.group(1)}" is not in inbox/categories.md'


PURPOSE_FROM = re.compile(r"^Purpose required from: (\d{4}-\d{2}-\d{2})\s*$", re.M)
PURPOSE = re.compile(r" → (\?|[A-Z]\d*)(?= — |$)")
TELOS_ID = re.compile(r"^(?:- |\| )?`?([MV]|[GOS]\d+)\b`?(?= [|(—])", re.M)


def purpose():
    """Only when _meta/project.md says "Purpose required from: YYYY-MM-DD": each inbox.md line from that date on
    has "→ <id>" (or "→ ?"), and the id exists in this repo's TELOS.md, if it has one (inbox/README.md, "Purpose")."""
    conf, p, telos = ROOT / "_meta" / "project.md", ROOT / "inbox" / "inbox.md", ROOT / "TELOS.md"
    if not (conf.exists() and p.exists()):
        return
    since = PURPOSE_FROM.search(conf.read_text(encoding="utf-8"))
    if not since:
        return
    ids = set(TELOS_ID.findall(telos.read_text(encoding="utf-8"))) if telos.exists() else None
    for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not line.startswith("- ") or line[2:12] < since.group(1):
            continue
        found = PURPOSE.findall(line)
        if not found:
            yield p, n, 'inbox line has no purpose: add "→ <id of the goals file>" before the source, or "→ ?"'
        elif ids is not None and found[-1] != "?" and found[-1] not in ids:
            yield p, n, f'purpose "{found[-1]}" is not in TELOS.md'


REPORT_NAME = re.compile(r"^\d{4}-W\d{2}\.md$")


def reports():
    """reports/YYYY-Www.md: a weekly report is final only after the owner reviewed it. While it says
    "status: draft" this check fails, so its pull request shows ✗ until the owner approves it (reports/README.md).
    A client OS report must not go final while its projects summary is still the placeholder."""
    for p in sorted((ROOT / "reports").glob("*.md")):
        if p.name == "README.md":
            continue
        if not REPORT_NAME.match(p.name):
            yield p, 0, "report name must be YYYY-Www.md (ISO week)"
            continue
        lines = p.read_text(encoding="utf-8").splitlines()
        for n, line in enumerate(lines, 1):
            if line.strip() == "status: draft":
                yield p, n, "draft report: the owner reviews it, then it becomes \"status: final\" (see reports/README.md)"
        if "status: final" in (l.strip() for l in lines):
            for n, line in enumerate(lines, 1):
                if "[[PENDING: projects summary" in line:
                    yield p, n, "projects summary still pending: this repo's weekly review writes it before the report is final"


MEMORY_MAX_LINES = 300
MEMORY_ENTRY = re.compile(r"^- \d{4}-\d{2}-\d{2} \[[a-z0-9-]+\] \S")


def memory_files():
    """memory/*.md: every entry is one line "- YYYY-MM-DD [workspace] ...", and a file stays at 300 lines
    or fewer (summarize old entries in _summary-YYYY.md). Keeps the session-start brief cheap and parseable."""
    for p in sorted((ROOT / "memory").glob("*.md")):
        if p.name == "README.md" or p.name.startswith("_summary-"):
            continue
        lines = p.read_text(encoding="utf-8").splitlines()
        if len(lines) > MEMORY_MAX_LINES:
            yield p, 0, f"{len(lines)} lines; summarize old entries in _summary-YYYY.md and keep it at {MEMORY_MAX_LINES} or fewer"
        for n, line in enumerate(lines, 1):
            if line.startswith("- ") and not MEMORY_ENTRY.match(line):
                yield p, n, 'entry must be one line "- YYYY-MM-DD [workspace] text"'


def tree():
    """_meta/projects.md keeps the reporting tree whole (tree.py): one "Reports to:" line, a well-formed table,
    no repo twice, status "active" or "inactive", Client OS rows only in the personal OS and no client's
    project listed in the personal OS."""
    p = ROOT / "_meta" / "projects.md"
    if not p.exists():
        return
    spec = importlib.util.spec_from_file_location("tree", Path(__file__).with_name("tree.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    own = module.own_repo(ROOT)
    for n, msg in module.problems(module.read(ROOT), own.split("/")[0] if own else None):
        yield p, n, msg


REPO_RULES = "_meta/checks.txt"


def repo_rules():
    """Corrections specific to this repo, without code: _meta/checks.txt at the root, one rule per line:
    ID | regex that must NOT appear in any .md | message.  input/ folders and _meta/ are skipped
    (sources are read as they came)."""
    rules_file = ROOT / REPO_RULES
    if not rules_file.exists():
        return
    rules = []
    for line in rules_file.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            cid, rx, msg = (x.strip() for x in line.split("|", 2))
            rules.append((cid, re.compile(rx), msg))
    for p in files("*.md"):
        if {"input", "_meta"}.intersection(p.relative_to(ROOT).parts):
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for cid, rx, msg in rules:
                if rx.search(line):
                    yield p, n, f"[{cid}] {msg}"


def local_checks():
    """Checks of this repo only, from checks_local.py next to this file (optional)."""
    path = Path(__file__).with_name("checks_local.py")
    if not path.exists():
        return {}
    spec = importlib.util.spec_from_file_location("checks_local", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.register(sys.modules[__name__])


CHECKS = {
    "PENDING": pending_marker,
    "FILENAME": file_names,
    "OUTPUT-NAME": output_names,
    "CHECK-MD": check_files,
    "SKILL": skills_lean,
    "PROBLEM": problems,
    "INBOX": inbox,
    "PURPOSE": purpose,
    "REPORT": reports,
    "MEMORY": memory_files,
    "TREE": tree,
    "REPO-RULE": repo_rules,
}


def main():
    CHECKS.update(local_checks())
    failures = 0
    for cid, fn in CHECKS.items():
        for p, line, msg in fn():
            failures += 1
            where = f"{rel(p)}:{line}" if line else rel(p)
            print(f"{cid:<16} {where}  {msg}")
    print(f"{len(CHECKS)} checks run, {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
