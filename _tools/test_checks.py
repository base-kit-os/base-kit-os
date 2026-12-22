# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_checks.py — proves each generic check in checks.py catches its error and lets the correct case pass.

Run from the repo root:  python -I _tools/test_checks.py
Checks of this repo only are tested in test_checks_local.py.
Builds throwaway fixture folders in a temp directory; the repo is not touched.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

CHECKS = Path(__file__).with_name("checks.py")

# (case name, files to create, check id expected to fail or None if all must pass)
CASES = [
    ("old pending marker", {"a.md": "Price: [[PENDIENTE]]"}, "PENDING"),
    ("accent in name", {"diseño.md": "x"}, "FILENAME"),
    ("space in name", {"my notes.md": "x"}, "FILENAME"),
    ("output name ok", {"s/output/2026-12-06_mug_copy_v1.md": "x"}, None),
    ("output name bad", {"s/output/final-copy.md": "x"}, "OUTPUT-NAME"),
    ("check.md ok", {"s/output/check.md": "pass\n2026-12-06 · f.md · built by: claude-builder · checked by: reviewer-session"}, None),
    ("check.md bad head", {"s/output/check.md": "PASS\n2026-12-06 · f.md · built by: a · checked by: b"}, "CHECK-MD"),
    ("builder graded itself", {"s/output/check.md": "pass\n2026-12-06 · f.md · built by: Claude · checked by: claude"}, "CHECK-MD"),
    ("skill ok", {"skills/README.md": "| `a.md` | x |", "skills/a.md": "# A\n" * 10}, None),
    ("problem ok", {"problems/2026-12-11_shop_variant-images.md": "# Images do not load\n\nstatus: open\n## Asked\nx\n## Tried\ny\n## Blocks\nz"}, None),
    ("problem bad name", {"problems/images.md": "# Images\n## Asked\n## Tried\n## Blocks"}, "PROBLEM"),
    ("problem missing heading", {"problems/2026-12-11_shop_images.md": "# Images\n## Asked\n## Tried"}, "PROBLEM"),
    ("inbox ok", {"inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "# Inbox\n\n- 2026-12-16 [shop] (task) Call the supplier — meeting\n- 2026-12-16 [?] (idea) Maybe a bundle"}, None),
    ("purpose ok", {"TELOS.md": "`M` — Sell.\n\n| O1 | Financial | Profit |\n- S1 (→ O1): Do.", "_meta/project.md": "Purpose required from: 2026-12-20", "inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-20 [shop] (task) Call → O1 — Ana"}, None),
    ("purpose mission", {"TELOS.md": "`M` — Sell.\n\n| O1 | Financial | Profit |\n- S1 (→ O1): Do.", "_meta/project.md": "Purpose required from: 2026-12-20", "inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-20 [shop] (task) Call → M — Ana"}, None),
    ("purpose project", {"TELOS.md": "`M` — Sell.\n\n| O1 | Financial | Profit |\n- S1 (→ O1): Do.", "_meta/project.md": "Purpose required from: 2026-12-20", "inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-20 [shop] (task) Call → S1 — Ana"}, None),
    ("purpose unclear", {"TELOS.md": "`M` — Sell.\n\n| O1 | Financial | Profit |\n- S1 (→ O1): Do.", "_meta/project.md": "Purpose required from: 2026-12-20", "inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-20 [shop] (task) Call → ? — Ana"}, None),
    ("purpose before the date", {"TELOS.md": "`M` — Sell.\n\n| O1 | Financial | Profit |\n- S1 (→ O1): Do.", "_meta/project.md": "Purpose required from: 2026-12-20", "inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-19 [shop] (task) Call — Ana"}, None),
    ("purpose missing", {"TELOS.md": "`M` — Sell.\n\n| O1 | Financial | Profit |\n- S1 (→ O1): Do.", "_meta/project.md": "Purpose required from: 2026-12-20", "inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-20 [shop] (task) Call — Ana"}, "PURPOSE"),
    ("purpose unknown id", {"TELOS.md": "`M` — Sell.\n\n| O1 | Financial | Profit |\n- S1 (→ O1): Do.", "_meta/project.md": "Purpose required from: 2026-12-20", "inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-20 [shop] (task) Call → O9 — Ana"}, "PURPOSE"),
    ("purpose not asked for", {"inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-20 [shop] (task) Call — Ana"}, None),
    ("purpose goals file in the OS above", {"_meta/project.md": "Purpose required from: 2026-12-20", "inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-20 [shop] (task) Call → O9 — Ana"}, None),
    ("inbox bad format", {"inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- call the supplier"}, "INBOX"),
    ("inbox bad type", {"inbox/categories.md": "| `shop` | x |", "inbox/inbox.md": "- 2026-12-16 [shop] (todo) Call"}, "INBOX"),
    ("inbox unknown area", {"inbox/categories.md": "| `shop` | x |", "inbox/someday.md": "- 2026-12-16 [moon] (idea) Go"}, "INBOX"),
    ("report final ok", {"reports/2026-W51.md": "# Weekly report\n\nstatus: final\n"}, None),
    ("report without status ok", {"reports/2026-W50.md": "# Weekly report\n"}, None),
    ("report still draft", {"reports/2026-W51.md": "# Weekly report\n\nstatus: draft\n"}, "REPORT"),
    ("report bad name", {"reports/week-51.md": "x"}, "REPORT"),
    ("report final with projects summary pending", {"reports/2026-W51.md": "# Weekly report\n\nstatus: final\n\n## Projects summary\n- [[PENDING: projects summary, written by this repo's weekly review]]\n"}, "REPORT"),
    ("report draft may keep projects summary pending", {"reports/2026-W50.md": "# Weekly report\n\n## Projects summary\n- [[PENDING: projects summary, written by this repo's weekly review]]\n"}, None),
    ("skill too long", {"skills/README.md": "| `a.md` | x |", "skills/a.md": "line\n" * 81}, "SKILL"),
    ("skill not indexed", {"skills/README.md": "| `b.md` | x |", "skills/a.md": "# A"}, "SKILL"),
    ("memory ok", {"memory/decisions.md": "# Decisions\n\nFormat: `- YYYY-MM-DD [workspace] Decision`\n\n- 2026-12-13 [base] Adopt brief.py — reason"}, None),
    ("memory bad entry", {"memory/decisions.md": "# Decisions\n\n- Adopt brief.py, no date or workspace"}, "MEMORY"),
    ("memory too long", {"memory/learnings.md": "- 2026-12-13 [base] x\n" * 301}, "MEMORY"),
    ("memory summary exempt", {"memory/_summary-2026.md": "- old entries summarized freely\n" * 400}, None),
    ("repo rule hit", {"_meta/checks.txt": "LEGAL | \\bAcme Inc\\b | the company is \"ACME S.A.S.\"", "notes.md": "Acme Inc said"}, "REPO-RULE"),
    ("repo rule skips input", {"_meta/checks.txt": "LEGAL | \\bAcme Inc\\b | the company is \"ACME S.A.S.\"", "input/notes.md": "Acme Inc said"}, None),
    ("tree personal OS ok", {"_meta/projects.md": "Reports to: none\n\n| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n| `me/blog` | Blog | G1 | Me | yes | active |\n| `acme/acme-os` | Client OS: Acme | G2 | Me | no | inactive |\n"}, None),
    ("tree client OS ok", {"_meta/projects.md": "Reports to: `me/base` (personal OS)\n\n| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n| `acme/ads` | Ads | G2 | Me | yes | active |\n"}, None),
    ("tree pending setup ok", {"_meta/projects.md": "Reports to: [[PENDING: owner/repo]]\n\n| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n"}, None),
    ("tree no status column ok", {"_meta/projects.md": "Reports to: none\n\n| Repo | What it is |\n|---|---|\n| `me/blog` | Blog |\n"}, None),
    ("tree missing reports to", {"_meta/projects.md": "| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n| `me/blog` | Blog | G1 | Me | yes | active |\n"}, "TREE"),
    ("tree old main repo line", {"_meta/projects.md": "Main repo: none\n"}, "TREE"),
    ("tree bad status", {"_meta/projects.md": "Reports to: none\n\n| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n| `me/blog` | Blog | G1 | Me | yes | paused |\n"}, "TREE"),
    ("tree repo twice", {"_meta/projects.md": "Reports to: none\n\n| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n| `me/blog` | Blog | G1 | Me | yes | active |\n| `me/blog` | Blog | G1 | Me | yes | active |\n"}, "TREE"),
    ("tree missing cell", {"_meta/projects.md": "Reports to: none\n\n| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n| `me/blog` | Blog | G1 | Me | yes |\n"}, "TREE"),
    ("tree client project in personal OS", {"_meta/projects.md": "Reports to: none\n\n| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n| `acme/acme-os` | Client OS: Acme | G2 | Me | no | active |\n| `acme/ads` | Ads | G2 | Me | yes | active |\n"}, "TREE"),
    ("tree client OS below a client OS", {"_meta/projects.md": "Reports to: me/base\n\n| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n| `acme/sub-os` | Client OS: Sub | G2 | Me | no | active |\n"}, "TREE"),
    ("tree lists the repo above", {"_meta/projects.md": "Reports to: me/base\n\n| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |\n|---|---|---|---|---|---|\n| `me/base` | Base | G1 | Me | no | active |\n"}, "TREE"),
]


def run(case_files):
    with tempfile.TemporaryDirectory() as tmp:
        for name, content in case_files.items():
            path = Path(tmp, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(CHECKS), tmp], capture_output=True, text=True)
        return r.returncode, r.stdout


def run_cases(cases):
    ok = 0
    for name, case_files, expected in cases:
        code, out = run(case_files)
        failed_ids = {line.split()[0] for line in out.splitlines() if line and not line.endswith("failure(s)")}
        good = (code == 0 and not failed_ids) if expected is None else (code == 1 and failed_ids == {expected})
        ok += good
        print(f"{'OK  ' if good else 'FAIL'} {name}" + ("" if good else f"\n     {out.strip()}"))
    print(f"\n{ok}/{len(cases)} correct")
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    sys.exit(run_cases(CASES))
