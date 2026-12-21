# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_kit.py — proves kit.py installs the kit, refreshes it safely, and leaves a project that passes its own checks.

Run from the repo root:  python -I _tools/test_kit.py
Works in throwaway project folders in a temp directory; this repo is not touched.
"""
import hashlib
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("kit", Path(__file__).with_name("kit.py"))
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)

results = []


def case(name, good, detail=""):
    results.append(good)
    print(f"{'OK  ' if good else 'FAIL'} {name}" + ("" if good else f"\n     {detail}"))


def tool(project, script, *args):
    r = subprocess.run([sys.executable, "-I", f"_tools/{script}", *args], cwd=project, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


version, triples = kit.manifest()
entries = [(k, p) for k, p, _ in triples]

# Authorship travels: LICENSE and NOTICE are in the kit, and every kit script except the
# unchanged third-party links.py and the guardrails (agents must not edit them) has an SPDX header.
paths = {p for _, p in entries}
missing = [p for p in sorted(paths) if (p.endswith(".py") or p.endswith(".yml")) and not p.startswith("_guardrails/")
           and p != "_tools/links.py" and "SPDX-License-Identifier" not in (kit.BASE / dict((pp, ss) for _, pp, ss in triples)[p]).read_text(encoding="utf-8")]
case("kit carries LICENSE and NOTICE", {"_kit/LICENSE", "_kit/NOTICE"} <= paths)
case("kit scripts carry a license header", not missing, ", ".join(missing))
with tempfile.TemporaryDirectory() as tmp:
    project = Path(tmp, "acme-app")
    project.mkdir()
    (project / "src").mkdir()
    (project / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")
    (project / ".gitignore").write_text("node_modules/\n", encoding="utf-8")

    code, report = kit.run(project, dry=True)
    case("dry run writes nothing", code == 0 and not (project / "METHOD.md").exists() and not (project / ".kit-lock").exists(), report)

    code, report = kit.run(project)
    case("install succeeds", code == 0, "\n".join(report))
    case("every manifest file exists", all((project / p).exists() for _, p in entries))
    case("code untouched", (project / "src" / "app.py").read_text() == "print('hi')\n")
    case("existing seed kept", (project / ".gitignore").read_text() == "node_modules/\n")
    method = (project / "METHOD.md").read_text(encoding="utf-8")
    case("METHOD.md carries the safety rules and the cycle", "## Safety rules" in method and "## How to work" in method)
    case("METHOD.md leaves out base-only sections", "## Folder map" not in method and "## Who I am" not in method)
    case("base-only files not copied", not (project / "_tools" / "kit.py").exists() and not (project / "_tools" / "checks_local.py").exists() and not (project / "telos").exists())
    lock = (project / ".kit-lock").read_text(encoding="utf-8")
    case("inbox installed: method owned, lists seeded", "inbox/README.md" in (project / ".kit-lock").read_text(encoding="utf-8") and (project / "inbox" / "categories.md").exists() and "`weekly-review.md`" in (project / "skills" / "README.md").read_text(encoding="utf-8"))
    case("linked-projects list seeded", (project / "_meta" / "projects.md").exists() and "_meta/projects.md" not in (project / ".kit-lock").read_text(encoding="utf-8"))
    case("kit-update skill travels, indexed, and METHOD.md names its trigger", "skills/kit-update.md" in lock and "`kit-update.md`" in (project / "skills" / "README.md").read_text(encoding="utf-8") and "update the kit" in method)
    case("extract-practices skill travels and is indexed", "skills/extract-practices.md" in lock and "`extract-practices.md`" in (project / "skills" / "README.md").read_text(encoding="utf-8"))
    case("task-menu skill travels, indexed, METHOD.md names its trigger, tasks list seeded", "skills/task-menu.md" in lock and "`task-menu.md`" in (project / "skills" / "README.md").read_text(encoding="utf-8") and "skills/task-menu.md" in method and (project / "_meta" / "tasks.md").exists() and "_meta/tasks.md" not in lock)
    case("lock lists owned files, not seeds", "_tools/checks.py" in lock and "memory/decisions.md" not in lock)

    for script, args in (("checks.py", ()), ("links.py", ()), ("test_checks.py", ()), ("test_brief.py", ()), ("test_recall.py", ()), ("brief.py", (".",))):
        code, out = tool(project, script, *args)
        case(f"installed repo: {script} passes", code == 0, out[-600:])
    code, out = tool(project, "verify.py")
    case("installed repo: verify.py runs everything and passes", code == 0 and "_guardrails/test_guard.py" in out and "all passed" in out, out[-800:])
    case("installed repo: CI workflow present", "_tools/verify.py" in (project / ".github" / "workflows" / "base-checks.yml").read_text(encoding="utf-8"))
    bad = project / "notes with space.md"
    bad.write_text("x", encoding="utf-8")
    code, out = tool(project, "verify.py")
    case("verify.py fails when a check fails", code == 1 and "FAIL  _tools/checks.py" in out, out[-600:])
    bad.unlink()
    code, out = tool(project, "brief.py", ".")
    case("installed repo: brief tags it with the repo name", "acme-app" in out, out)
    case("fresh install: brief says setup pending", "Setup pending" in out and "project-setup.md" in out, out)
    case("fresh install: Project instructions and repo map present", (project / "_claude-project" / "INSTRUCTIONS.md").exists() and (project / "INSTRUCTIONS.md").exists() and (project / "_meta" / "project.md").exists() and "```mermaid" in (project / "_meta" / "repo-map.md").read_text(encoding="utf-8"))

    # Refresh: an untouched owned file that is out of date gets updated
    target = project / "skills" / "walk-test.md"
    target.write_text("old kit text\n", encoding="utf-8")
    lines = [l for l in lock.splitlines() if not l.endswith("  skills/walk-test.md")]
    lines.append(hashlib.sha256(b"old kit text\n").hexdigest() + "  skills/walk-test.md")
    (project / ".kit-lock").write_text("\n".join(lines) + "\n", encoding="utf-8")
    code, report = kit.run(project)
    case("update refreshes an unchanged out-of-date file", target.read_bytes() == (kit.BASE / "skills" / "walk-test.md").read_bytes() and code == 0, "\n".join(report))

    # Conflict: a kit file edited in the project is left alone
    edited = project / "_tools" / "recall.py"
    edited.write_text("# local edit\n", encoding="utf-8")
    code, report = kit.run(project)
    case("edited kit file is not overwritten", edited.read_text() == "# local edit\n" and code == 1 and any("CONFLICT  _tools/recall.py" in r for r in report), "\n".join(report))
    code, report = kit.run(project)
    case("conflict persists on the next update", edited.read_text() == "# local edit\n" and code == 1)

    # A kit skill missing from the project's index gets its row appended, other rows untouched
    idx = project / "skills" / "README.md"
    original = idx.read_text(encoding="utf-8")
    lines = [l for l in original.splitlines() if "`project-setup.md`" not in l]
    lines.insert(next(i for i, l in enumerate(lines) if "`walk-test.md`" in l) + 1, "| `my-own.md` | ours |")
    idx.write_text("\n".join(lines) + "\n", encoding="utf-8")
    code, report = kit.run(project)
    after = idx.read_text(encoding="utf-8")
    case("missing kit skill is added to the index", "`project-setup.md`" in after and "| `my-own.md` | ours |" in after and any(r.startswith("index") for r in report), "\n".join(report))
    kit.run(project)
    case("index row added only once", idx.read_text(encoding="utf-8").count("`project-setup.md`") == 1)

    # Seeds the project changed are never touched
    agents = project / "AGENTS.md"
    agents.write_text("# AGENTS.md — Acme App\n", encoding="utf-8")
    kit.run(project)
    case("project-owned seed kept on update", agents.read_text() == "# AGENTS.md — Acme App\n")

    # A file that existed before the kit is a conflict, not overwritten
    other = Path(tmp, "other")
    (other / "_tools").mkdir(parents=True)
    (other / "_tools" / "checks.py").write_text("# theirs\n", encoding="utf-8")
    code, report = kit.run(other)
    case("pre-existing file is a conflict", code == 1 and (other / "_tools" / "checks.py").read_text() == "# theirs\n", "\n".join(report))

    # Idempotent: in a git repo, a second update with no kit change leaves nothing to commit
    # (kit-update.yml relies on this to open a pull request only when something changed).
    repo = Path(tmp, "gitproj")
    repo.mkdir()
    git = lambda *a: subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True)
    git("init", "-q")
    kit.run(repo)
    git("add", "-A")
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "kit")
    kit.run(repo)
    case("second update leaves nothing to commit", git("status", "--porcelain").stdout.strip() == "", git("status", "--porcelain").stdout)
    wf = (repo / ".github" / "workflows" / "kit-update.yml").read_text(encoding="utf-8")
    case("kit-update workflow travels and skips base-kit-os itself", "github.repository != 'base-kit-os/base-kit-os'" in wf and "kit.py\" update ." in wf)

    code, report = kit.run(kit.BASE)
    case("refuses to install into base-kit-os itself", code == 2)

print(f"\n{sum(results)}/{len(results)} correct")
sys.exit(0 if all(results) else 1)
