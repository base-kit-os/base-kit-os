# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""setup.py — fill the setup files from the owner's answers in `_meta/setup.md`, by code instead of by the model.

`skills/project-setup.md` asks the owner its questions once and writes the answers in `_meta/setup.md`
(one `key: value` per line). This script checks them and replaces the matching `[[PENDING` placeholders in
`AGENTS.md`, `_claude-project/INSTRUCTIONS.md` and the "Reports to:" line of `_meta/projects.md`.
It never changes text that is already written, so running it twice changes nothing. An empty answer
leaves its placeholder as it is. When `AGENTS.md` has no `[[PENDING` left, its "First session" line goes.
Placing the repo above (its row in the OS it reports to), the repo map and `inbox/categories.md` stay
steps of the skill.

Run from the repo root:  python -I _tools/setup.py [--check] [--dry-run]
  --check    only check the answers
  --dry-run  say what would change, write nothing
Exit 0 = answers valid (and files filled); 1 = an answer is invalid or `_meta/setup.md` is missing.
Standard library only.
"""
import re
import sys
from pathlib import Path

ANSWERS = Path("_meta/setup.md")
KEYS = ("level", "reports_to", "owner", "project_name", "what", "serves", "files_language", "chat_language",
        "repo", "claude_project", "one_way_doors", "folder", "rule")
REPEAT = ("folder", "rule")
LEVELS = ("personal-os", "client-os", "project", "client-project")
REPO = re.compile(r"^[\w.-]+/[\w.-]+$")

# (file, exact placeholder text in the kit's starting file, answer key). Order matters only within a file.
PLACES = [
    ("AGENTS.md", "# AGENTS.md — [Project name]", "project_name"),
    ("AGENTS.md", "[[PENDING: name, role and city of the owner]]", "owner"),
    ("AGENTS.md", "[[PENDING: English or Spanish]]", "files_language"),
    ("AGENTS.md", "[[PENDING: one or two sentences]]", "what"),
    ("AGENTS.md", "[[PENDING: the owner's goal this project serves (a G of their TELOS, if they keep one)]]", "serves"),
    ("AGENTS.md", "| [[PENDING: this project's own folders, e.g. `src/`, `stages/`]] | | |", "folder"),
    ("AGENTS.md", "[[PENDING: e.g. deploy to production, run a migration, send to a client]]", "one_way_doors"),
    ("AGENTS.md", "- [[PENDING: rules specific to this project]]", "rule"),
    ("_claude-project/INSTRUCTIONS.md", "[[PENDING: Claude Project name]]", "claude_project"),
    ("_claude-project/INSTRUCTIONS.md", "[[PENDING: owner/repo]]", "repo"),
    ("_claude-project/INSTRUCTIONS.md", "[[PENDING: chat language]]", "chat_language"),
    ("_claude-project/INSTRUCTIONS.md", "[[PENDING: English or Spanish]]", "files_language"),
    ("_claude-project/INSTRUCTIONS.md", "[[PENDING: e.g. deploy,\n   migration, sending to a client]]", "one_way_doors"),
]
REPORTS_TO = re.compile(r"^Reports to: \[\[PENDING[^\n]*$", re.M)
FIRST_SESSION = re.compile(r"^> \*\*First session:\*\*[^\n]*\n", re.M)


def parse(text):
    """{key: value} (lists for repeated keys) and a list of errors. Only `key: value` lines count."""
    answers, errors = {k: [] for k in REPEAT}, []
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^([a-z_]+):(.*)$", line)
        if not m:
            continue
        key, value = m.group(1), m.group(2).strip()
        if key not in KEYS:
            errors.append(f"line {n}: unknown key `{key}` (keys: {', '.join(KEYS)})")
        elif key in REPEAT:
            if value:
                answers[key].append(value)
        elif value:
            if key in answers:
                errors.append(f"line {n}: `{key}` answered twice")
            answers[key] = value
    return answers, errors


def check(answers):
    errors = []
    level, up = answers.get("level"), answers.get("reports_to")
    if level and level not in LEVELS:
        errors.append(f"level `{level}`: use one of {', '.join(LEVELS)}")
    if up and up != "none" and not REPO.match(up):
        errors.append(f"reports_to `{up}`: use `none` or owner/repo")
    if level == "personal-os" and up and up != "none":
        errors.append("a personal OS reports to none")
    if level in LEVELS[1:] and up == "none":
        errors.append(f"a {level} reports to the OS above it (owner/repo), not none")
    if answers.get("repo") and not REPO.match(answers["repo"]):
        errors.append(f"repo `{answers['repo']}`: use owner/repo")
    if up and answers.get("repo") and up == answers["repo"]:
        errors.append("reports_to cannot be this repo")
    for f in answers["folder"]:
        cells = [c.strip() for c in f.split("|")]
        if len(cells) != 3 or not all(cells) or not re.match(r"^`[^`]+`$", cells[0]):
            errors.append(f"folder `{f}`: use `` `path/` | what it holds | when to read it ``")
    return errors


def value_for(key, answers, placeholder):
    if key == "project_name":
        return f"# AGENTS.md — {answers[key]}" if answers.get(key) else None
    if key == "folder":
        return "\n".join(f"| {' | '.join(c.strip() for c in f.split('|'))} |" for f in answers["folder"]) or None
    if key == "rule":
        return "\n".join(f"- {r}" for r in answers["rule"]) or None
    return answers.get(key) or None


def fill(root, answers):
    """{relative path: new text} for every file that changes, and the list of what was filled."""
    texts, filled = {}, []
    for rel, placeholder, key in PLACES:
        path = root / rel
        if not path.exists():
            continue
        text = texts.get(rel, path.read_text(encoding="utf-8"))
        new = value_for(key, answers, placeholder)
        if new is not None and placeholder in text:
            text = text.replace(placeholder, new)
            filled.append(f"{rel}: {key}")
        texts[rel] = text
    projects = root / "_meta" / "projects.md"
    if answers.get("reports_to") and projects.exists():
        text = projects.read_text(encoding="utf-8")
        if REPORTS_TO.search(text):
            texts["_meta/projects.md"] = REPORTS_TO.sub(f"Reports to: {answers['reports_to']}", text, count=1)
            filled.append("_meta/projects.md: reports_to")
    if "AGENTS.md" in texts and "[[PENDING" not in FIRST_SESSION.sub("", texts["AGENTS.md"]) \
            and FIRST_SESSION.search(texts["AGENTS.md"]):
        texts["AGENTS.md"] = FIRST_SESSION.sub("", texts["AGENTS.md"])
        filled.append("AGENTS.md: first-session line removed (nothing pending)")
    changed = {rel: t for rel, t in texts.items()
               if t != (root / rel).read_text(encoding="utf-8")}
    return changed, filled


def main(argv, root=Path(".")):
    path = root / ANSWERS
    if not path.exists():
        print(f"{ANSWERS} is missing: update the kit (it adds the file), then write the answers there.")
        return 1
    answers, errors = parse(path.read_text(encoding="utf-8"))
    errors += check(answers)
    if errors:
        print("Invalid answers in _meta/setup.md:\n" + "\n".join(f"- {e}" for e in errors))
        return 1
    if "--check" in argv:
        print("answers valid")
        return 0
    changed, filled = fill(root, answers)
    dry = "--dry-run" in argv
    if not dry:
        for rel, text in changed.items():
            (root / rel).write_text(text, encoding="utf-8")
    print(("(dry run) " if dry else "") + (f"filled: {', '.join(filled)}" if filled else "nothing to fill"))
    left = sum(t.count("[[PENDING") for t in [(changed.get(r) or ((root / r).read_text(encoding="utf-8") if (root / r).exists() else ""))
                                               for r in ("AGENTS.md",)])
    print(f"AGENTS.md: {left} [[PENDING marker(s) left" + (" (answer them in _meta/setup.md and run this again, unless a project rule only mentions the marker)" if left else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
