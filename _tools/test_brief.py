# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_brief.py — proves brief.py shows the right workspace, hides others, and reads stage status from disk.

Run from the repo root:  python -I _tools/test_brief.py
Builds a throwaway fixture in a temp directory; the repo is not touched.
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from brief import brief  # noqa: E402

FILES = {
    "memory/decisions.md": "# Decisions\n\n- 2026-11-01 [shop] Early shop rule\n- 2026-12-01 [base] Base rule\n- 2026-12-02 [shop] Shop rule\n- 2026-12-03 [consulting] Client rule\n"
    + "".join(f"- 2026-12-1{i} [base] Later base rule {i}\n" for i in range(4)),
    "memory/learnings.md": "# Learnings\n\n- 2026-12-04 [shop] Variant images fail → check: SHOPIFY-HTML\n",
    "problems/2026-12-05_shop_images.md": "# Images do not load\n\nstatus: open\n## Asked\n## Tried\n## Blocks\n",
    "problems/2026-12-06_shop_old.md": "# Old one\n\nstatus: solved\n## Asked\n## Tried\n## Blocks\n",
    "problems/2026-12-07_consulting_map.md": "# Map gap\n\nstatus: open\n## Asked\n## Tried\n## Blocks\n",
    "shop/stages/01-brief/output/2026-12-08_mug_brief_v1.md": "x",
    "shop/stages/01-brief/output/2026-12-09_mug_brief_v2.md": "x",
    "shop/stages/01-brief/output/check.md": "pass\n2026-12-09 · f.md · built by: a · checked by: b",
    "shop/stages/02-copy/output/.gitkeep": "",
    "inbox/inbox.md": "# Inbox\n\n- 2026-12-15 [shop] (task) Call the supplier\n- 2026-12-12 [?] (idea) A bundle\n",
}

CASES = [
    ("own decision shown", "Shop rule", True),
    ("other workspace hidden", "Client rule", False),
    ("learning shown", "Variant images fail", True),
    ("open problem shown", "Images do not load", True),
    ("solved problem hidden", "Old one", False),
    ("other workspace problem hidden", "Map gap", False),
    ("latest output and verdict", "01-brief: 2 output(s), latest 2026-12-09_mug_brief_v2.md · pass", True),
    ("empty stage", "02-copy: empty", True),
    ("inbox count and oldest date", "2 item(s) waiting, oldest 2026-12-12", True),
]

with tempfile.TemporaryDirectory() as tmp:
    for name, content in FILES.items():
        path = Path(tmp, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    out = brief(tmp, "shop")
    short = brief(tmp, "shop", n_decisions=1)

with tempfile.TemporaryDirectory() as tmp:
    repo = Path(tmp, "acme-app")
    for name, content in {"memory/decisions.md": "- 2026-12-13 [acme-app] Use Postgres\n- 2026-12-13 [other] Not this\n",
                          "node_modules/x/stages/01-a/output/f.md": "x"}.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    dot = brief(repo, ".")
with tempfile.TemporaryDirectory() as tmp:
    repo = Path(tmp, "kitrepo")
    repo.mkdir()
    (repo / "AGENTS.md").write_text("Name: [[PENDING: x]]\nRule: mark gaps as `[[PENDING: ...]]`.\n", encoding="utf-8")
    (repo / "shop").mkdir()
    (repo / "shop" / "AGENTS.md").write_text("Rule: never invent prices; mark them `[[PENDING]]`.\n", encoding="utf-8")
    no_kit = brief(repo, ".")
    (repo / ".kit-lock").write_text("# kit\n", encoding="utf-8")
    pending = brief(repo, ".")
    workspace = brief(repo, "shop")
    (repo / "AGENTS.md").write_text("Name: Acme App\n", encoding="utf-8")
    done = brief(repo, ".")
CASES.append(("setup pending only in kit repos", "Setup pending" not in no_kit and "Setup pending: AGENTS.md has 1" in pending, True))
CASES.append(("setup warning gone when filled", "Setup pending" not in done, True))
CASES.append(("a rule naming the marker in code is not a gap", "Setup pending: AGENTS.md has 1 " in pending, True))
CASES.append(("a workspace brief reports the root's setup, not its own file", "Setup pending: AGENTS.md has 1 " in workspace, True))
CASES.append(("dot uses the repo folder name as tag", "Use Postgres" in dot and "Not this" not in dot, True))
CASES.append(("dot skips node_modules stages", "no stages yet" in dot, True))
CASES.append(("no inbox folder shows empty", "## Inbox\n- empty" in dot, True))
CASES.append(("decision limit", "Early shop rule" not in short and "Shop rule" in short, True))
CASES.append(("base decisions do not crowd out the workspace's", "Early shop rule" in out and "Later base rule 3" in out, True))
CASES.append(("base decisions capped at 3", "Later base rule 0" not in out, True))

ok = 0
for name, needle, expected in CASES:
    found = needle if isinstance(needle, bool) else needle in out
    good = found == expected
    ok += good
    print(f"{'OK  ' if good else 'FAIL'} {name}")
if ok != len(CASES):
    print("\n" + out)
print(f"\n{ok}/{len(CASES)} correct")
sys.exit(0 if ok == len(CASES) else 1)
