# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_report.py — proves report.py reads the week from git and the repo's files, asks questions and never overwrites.

Run from the repo root:  python -I _tools/test_report.py
Builds a throwaway git repo in a temp directory; this repo is not touched. Needs git.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("report.py").resolve()
results = []


def case(name, good, detail=""):
    results.append(good)
    print(f"{'OK  ' if good else 'FAIL'} {name}" + ("" if good else f"\n     {detail}"))


def write(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def git(root, day, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.com", GIT_AUTHOR_DATE=f"{day}T12:00:00", GIT_COMMITTER_DATE=f"{day}T12:00:00")
    subprocess.run(["git", *args], cwd=root, env=env, check=True, capture_output=True)


def report(root, *args):
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=root, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


if shutil.which("git") is None:
    print("git not found: skipped")
    sys.exit(0)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp, "shop-os")
    root.mkdir()
    code, out = report(root, "--print")
    case("outside git: exit 2", code == 2, out)

    git(root, "2026-12-01", "init", "-q", "-b", "main")
    write(root, ".kit-lock", "# kit version 6 · from base-kit-os\n")
    write(root, "memory/decisions.md", "# Decisions\n\n- 2026-12-01 [shop] Old rule\n")
    write(root, "problems/2026-12-01_shop_old-block.md", "# Supplier never answers\n\nstatus: open\n## Asked\n## Tried\n## Blocks\n")
    write(root, "problems/2026-12-02_shop_fixed.md", "# Fixed later\n\nstatus: open\n## Asked\n## Tried\n## Blocks\n")
    git(root, "2026-12-01", "add", "-A")
    git(root, "2026-12-01", "commit", "-q", "-m", "Old work before the week")

    git(root, "2026-12-14", "checkout", "-q", "-b", "feature")
    write(root, "memory/decisions.md", "# Decisions\n\n- 2026-12-01 [shop] Old rule\n- 2026-12-14 [shop] Sell gift cards\n")
    write(root, "memory/learnings.md", "# Learnings\n\n- 2026-12-14 [shop] Photos need 2000 px → check: IMG\n")
    write(root, "problems/2026-12-14_shop_new-block.md", "# Courier API down\n\nstatus: open\n## Asked\n## Tried\n## Blocks\n")
    write(root, "problems/2026-12-02_shop_fixed.md", "# Fixed later\n\nstatus: solved\n## Asked\n## Tried\n## Blocks\n")
    git(root, "2026-12-14", "add", "-A")
    git(root, "2026-12-14", "commit", "-q", "-m", "Gift cards")
    git(root, "2026-12-15", "checkout", "-q", "main")
    git(root, "2026-12-15", "merge", "-q", "--no-ff", "feature", "-m", "Merge pull request #7 from acme/feature\n\nAdd gift cards")
    git(root, "2026-12-15", "checkout", "-q", "-b", "fix")
    write(root, "notes.md", "fix\n")
    git(root, "2026-12-15", "add", "-A")
    git(root, "2026-12-15", "commit", "-q", "-m", "Fix the price note")
    git(root, "2026-12-15", "checkout", "-q", "main")
    git(root, "2026-12-15", "merge", "-q", "--no-ff", "fix", "-m", "Merge pull request #8 from acme/fix")
    write(root, "inbox/inbox.md", "# Inbox\n\n- 2026-12-10 [shop] (task) Call the supplier\n")
    git(root, "2026-12-16", "add", "-A")
    git(root, "2026-12-16", "commit", "-q", "-m", "Capture an inbox line")

    code, text = report(root, "--today", "2026-12-18", "--print")
    old_block = text.split("## Problems still open")[1].split("##")[0]
    checks = [
        ("title names week and repo", "# Weekly report 2026-W51 — shop-os" in text),
        ("starts as a draft", "\nstatus: draft\n" in text),
        ("merged pull request by number and title", "- #7 Add gift cards" in text),
        ("merge with no title uses the branch's last commit", "- #8 Fix the price note" in text),
        ("direct commit listed", "- Capture an inbox line" in text),
        ("work before the week left out", "Old work before the week" not in text),
        ("problem opened this week", "2026-12-14_shop_new-block.md — Courier API down" in text.split("## Problems opened")[1].split("##")[0]),
        ("old problem shown as blocker with its age", "2026-12-01_shop_old-block.md — Supplier never answers (17 days)" in old_block),
        ("solved problem shown as closed", "2026-12-02_shop_fixed.md" in text.split("## Problems closed")[1].split("##")[0]),
        ("only this week's decisions", "Sell gift cards" in text and "Old rule" not in text),
        ("learnings read", "Photos need 2000 px" in text),
        ("inbox and kit version", "Inbox: 1 waiting, oldest 2026-12-10" in text and "Kit version: 6" in text),
        ("first question is about the oldest blocker", "1. `2026-12-01_shop_old-block.md` is still open (17 days)" in text),
        ("four questions with answer lines", text.count("   Answer:") == 4),
        ("repeated work asked last, with an empty line for suggestions from the project's chats",
         "4. Which piece of work did you do the same way as before this week?" in text
         and text.count("   Suggested from the project's chats: \n   Answer:") == 1),
    ]
    for name, good in checks:
        case(name, code == 0 and good, text)

    code, out = report(root, "--today", "2026-12-18")
    path = root / "reports" / "2026-W51.md"
    case("writes reports/YYYY-Www.md", code == 0 and path.exists() and out.strip() == "reports/2026-W51.md", out)
    path.write_text(path.read_text(encoding="utf-8").replace("   Answer: ", "   Answer: done", 1), encoding="utf-8")
    code, out = report(root, "--today", "2026-12-18")
    case("never overwrites an existing report", code == 0 and "Answer: done" in path.read_text(encoding="utf-8") and "not overwritten" in out, out)

    code, text = report(root, "--today", "2027-01-20", "--print")
    case("quiet week asks what got in the way", "nothing merged" in text and "Nothing was merged this week" in text, text)
    case("quiet week does not ask about repeated work", "the same way as before" not in text, text)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp, "shop-os")
    root.mkdir()
    git(root, "2026-12-15", "init", "-q", "-b", "main")
    write(root, "notes.md", "listing\n")
    git(root, "2026-12-15", "add", "-A")
    git(root, "2026-12-15", "commit", "-q", "-m", "Write a listing")
    code, text = report(root, "--today", "2026-12-18", "--print")
    case("a week with work and no problems asks last which work was repeated",
         code == 0 and "3. Which piece of work did you do the same way as before this week?" in text and text.count("   Answer:") == 3, text)

    import importlib.util
    import re
    mods = {}
    for name in ("report", "report_view"):
        spec = importlib.util.spec_from_file_location(name, SCRIPT.with_name(f"{name}.py"))
        mods[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mods[name])
    asked = (mods["report"].questions(["w"], [], []) + mods["report"].questions([], ["2026-12-14_a.md — A"], [])
             + mods["report"].questions(["w"], [], ["2026-12-01_b.md — B (17 days)"]))
    patterns = [a for a, _ in mods["report_view"].STRINGS["es"]["questionsMap"]]
    missing = [q for q in asked if not any(re.search(a, q) for a in patterns)]
    case("every question report.py asks has its Spanish text in report_view.py", not missing, str(missing))
    busiest = mods["report"].questions(["w"], ["2026-12-14_a.md — A"], ["2026-12-01_b.md — B (17 days)"])
    table = "| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here |\n|---|---|---|---|---|\n| `acme/shop-web` | Store site | G1 | Ana | yes |\n| `acme/shop-ads` | Ads | G1 | Ana | yes |\n"
    write(root, "_meta/projects.md", "# Linked projects\n\nReports to: none\n\n" + table)
    code, text = report(root, "--today", "2026-12-18", "--print")
    case("the personal OS (reports to none) gets no projects summary", code == 0 and "## Projects summary" not in text, text)
    write(root, "_meta/projects.md", "# Linked projects\n\nReports to: `owner/personal-os`\n\n" + table)
    code, text = report(root, "--today", "2026-12-18", "--print")
    case("a client OS gets one projects summary to fill, not one section per project",
         code == 0 and text.count("## Projects summary") == 1 and "Covers 2 linked projects." in text
         and mods["report"].SUMMARY_PENDING in text and "acme/shop-web" not in text, text)
    status_table = ("| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n"
                    "| `acme/shop-web` | Store site | G1 | Ana | yes | active |\n| `acme/shop-ads` | Ads | G1 | Ana | yes | inactive |\n")
    write(root, "_meta/projects.md", "# Linked projects\n\nReports to: `owner/personal-os`\n\n" + status_table)
    code, text = report(root, "--today", "2026-12-18", "--print")
    case("an inactive linked project is left out of the projects summary", code == 0 and "Covers 1 linked project." in text, text)
    write(root, "_meta/projects.md", "# Linked projects\n\nReports to: `owner/personal-os`\n\n" + status_table.replace("| active |", "| inactive |"))
    code, text = report(root, "--today", "2026-12-18", "--print")
    case("a client OS whose projects are all inactive gets no projects summary", code == 0 and "## Projects summary" not in text, text)
    write(root, "_meta/projects.md", "# Linked projects\n\nMain repo: `owner/personal-os`\n\n| Repo | What it is |\n|---|---|\n")
    code, text = report(root, "--today", "2026-12-18", "--print")
    case("a project (empty table, old Main repo line) gets no projects summary", code == 0 and "## Projects summary" not in text, text)
    case("at most four questions, repeated work among them", len(busiest) == 4 and busiest[-1].startswith(mods["report"].REPEATED), str(busiest))

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
