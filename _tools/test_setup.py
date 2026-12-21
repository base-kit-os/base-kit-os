# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_setup.py — proves setup.py fills the kit's starting files from `_meta/setup.md`, keeps unanswered items
pending, never touches written text, runs twice with no change and rejects invalid answers.

Run from the repo root:  python -I _tools/test_setup.py
Works on copies in a temp directory: the kit's starting files in base-kit-os, or this repo's own files in a project.
"""
import contextlib
import importlib.util
import io
import shutil
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("setup", HERE / "setup.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)
results = []


def case(name, good, detail=""):
    good = bool(good)
    results.append(good)
    print(f"{'OK  ' if good else 'FAIL'} {name}" + ("" if good else f"\n     {detail}"))


def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = setup.main(list(args), root)
    return code, buf.getvalue()


ROOT = HERE.parent
SRC = ROOT / "kit" / "_templates"
FILES = ("AGENTS.md", "_claude-project/INSTRUCTIONS.md", "_meta/project.md", "_meta/projects.md", "_meta/setup.md")
ANSWERS = """level: client-project
reports_to: acme/acme-os
owner: Ana Pérez, founder, Lima
project_name: Acme shop
what: The online shop of Acme.
serves: G1
files_language: English
chat_language: Spanish
repo: acme/acme-shop
claude_project: Acme shop
prioritize_with: none
one_way_doors: publish products, send campaigns
folder: `stages/` | Listing pipeline | New product
folder: `input/` | Source notes | When a stage names one
rule: Prices only from the store.
"""

if not SRC.exists():
    print("SKIP the kit's starting files are only in base-kit-os")
    raise SystemExit(0)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for rel in FILES:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(SRC / rel, root / rel)
    template = (root / "_meta/setup.md").read_text(encoding="utf-8")
    answers, errors = setup.parse(template)
    case("the empty answers file parses with no errors", not errors and not setup.check(answers), str(errors))
    every = {k for _, _, k in setup.PLACES}
    case("every placeholder key has a line in the answers file", all(f"\n{k}:" in template for k in every | {"level", "reports_to"}))
    for rel, placeholder, key in setup.PLACES:
        if placeholder not in (root / rel).read_text(encoding="utf-8"):
            case(f"placeholder for {key} is in {rel}", False, placeholder)
    case("Reports to placeholder is in _meta/projects.md", setup.REPORTS_TO.search((root / "_meta/projects.md").read_text(encoding="utf-8")))

    code, out = run(root, "--dry-run")
    case("empty answers fill nothing", code == 0 and "nothing to fill" in out, out)

    (root / "_meta/setup.md").write_text(template + "\n" + ANSWERS.replace("chat_language: Spanish\n", ""), encoding="utf-8")
    # the template's own empty key lines and the appended ones: empty values do not count twice
    code, out = run(root, "--dry-run")
    agents_before = (root / "AGENTS.md").read_text(encoding="utf-8")
    case("--dry-run writes nothing", code == 0 and "(dry run)" in out and "[Project name]" in agents_before, out)
    code, out = run(root)
    agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    instr = (root / "_claude-project/INSTRUCTIONS.md").read_text(encoding="utf-8")
    projects = (root / "_meta/projects.md").read_text(encoding="utf-8")
    case("fills AGENTS.md", code == 0 and "# AGENTS.md — Acme shop" in agents and "Ana Pérez, founder, Lima" in agents
         and "| `stages/` | Listing pipeline | New product |" in agents and "- Prices only from the store." in agents, out)
    case("AGENTS.md has nothing pending and loses the first-session line",
         "[[PENDING" not in agents and "First session" not in agents, agents[:400])
    particulars = (root / "_meta/project.md").read_text(encoding="utf-8")
    case("fills the Project instructions with the repo, and nothing else is in them",
         "acme/acme-shop" in instr and "Acme shop" in instr and "[[PENDING" not in instr and "publish products" not in instr, instr[:600])
    case("fills _meta/project.md, keeps the unanswered chat language pending",
         "## Prioritize with\nnone" in particulars and "[[PENDING: chat language]]" in particulars, particulars)
    case("writes Reports to in _meta/projects.md", "Reports to: acme/acme-os" in projects)
    case("a second run changes nothing", run(root)[1].startswith("nothing to fill")
         and (root / "AGENTS.md").read_text(encoding="utf-8") == agents)

    (root / "_meta/setup.md").write_text(ANSWERS.replace("owner: Ana Pérez, founder, Lima", "owner: Someone else"), encoding="utf-8")
    run(root)
    case("never overwrites written text", "Ana Pérez" in (root / "AGENTS.md").read_text(encoding="utf-8"))

    bad = {
        "unknown key": "levle: project\n",
        "bad level": "level: team\n",
        "personal OS reporting up": "level: personal-os\nreports_to: acme/acme-os\n",
        "project reporting to none": "level: project\nreports_to: none\n",
        "bad repo": "repo: acme\n",
        "reports to itself": "repo: acme/x\nreports_to: acme/x\n",
        "bad folder row": "folder: stages | Pipeline\n",
        "answered twice": "owner: A\nowner: B\n",
    }
    for name, text in bad.items():
        (root / "_meta/setup.md").write_text(text, encoding="utf-8")
        code, out = run(root, "--check")
        case(f"rejects: {name}", code == 1 and "Invalid answers" in out, out)
    (root / "_meta/setup.md").unlink()
    case("missing answers file exits 1", run(root)[0] == 1)

print(f"\n{sum(results)}/{len(results)} passed")
raise SystemExit(0 if all(results) else 1)
