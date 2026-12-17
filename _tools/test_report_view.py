# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_report_view.py — proves report_view.py reads reports and inboxes, escapes them and writes one page.

Run from the repo root:  python -I _tools/test_report_view.py
Builds throwaway repos in a temp directory; this repo is not touched.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("report_view.py").resolve()
sys.path.insert(0, str(SCRIPT.parent))
from report_view import parse_report  # noqa: E402

results = []


def case(name, good, detail=""):
    results.append(good)
    print(f"{'OK  ' if good else 'FAIL'} {name}" + ("" if good else f"\n     {detail}"))


REPORT = """# Weekly report 2026-W51 — shop-os

Intro line.

status: draft

## Merged
- #7 Add gift cards
## Problems still open (blockers)
- none
## Questions for the responsible person
Answer under each question.

1. What did you learn?
   Answer: Photos need 2000 px

2. What do you need from the main repo?
   Answer:

3. Which piece of work did you do the same way as before this week?
   Suggested from the project's chats: weekly price update (3 chats)
   Answer:

4. Anything else?
   Suggested from the project's chats:
   Answer:
"""

p = parse_report(REPORT)
case("title and status", p["title"].startswith("Weekly report 2026-W51") and p["status"] == "draft", p)
case("sections and items", p["sections"][0] == {"name": "Merged", "items": ["#7 Add gift cards"]}, p["sections"])
case("questions with answers", p["questions"] == [{"q": "What did you learn?", "a": "Photos need 2000 px"},
                                                  {"q": "What do you need from the main repo?", "a": ""},
                                                  {"q": "Which piece of work did you do the same way as before this week?", "a": "",
                                                   "hint": "weekly price update (3 chats)"},
                                                  {"q": "Anything else?", "a": ""}], p["questions"])

with tempfile.TemporaryDirectory() as tmp:
    a, b = Path(tmp, "shop-os"), Path(tmp, "hub")
    (a / "reports").mkdir(parents=True)
    (a / "reports" / "2026-W50.md").write_text("# Old\n\nstatus: final\n", encoding="utf-8")
    (a / "reports" / "2026-W51.md").write_text(REPORT.replace("gift cards", "<script>x</script>"), encoding="utf-8")
    (a / "inbox").mkdir()
    (a / "inbox" / "inbox.md").write_text("# Inbox\n\n- 2026-12-16 [shop] (task) Call the supplier\nnot a line\n", encoding="utf-8")
    b.mkdir()
    out = Path(tmp, "panel.html")
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(b), f"{a}=https://github.com/acme/shop-os/pull/9", "--out", str(out)],
                       capture_output=True, text=True)
    case("writes the page", r.returncode == 0 and out.exists(), r.stdout + r.stderr)
    page = out.read_text(encoding="utf-8")
    raw = page.split('<script id="data" type="application/json">')[1].split("</script>")[0]
    data = json.loads(raw)
    shop = data["repos"][1]
    case("reads the newest report", shop["report"]["week"] == "2026-W51", shop)
    case("links the pull request", shop["report"]["pr"] == "https://github.com/acme/shop-os/pull/9")
    case("reads inbox lines only", shop["inbox"] == [{"date": "2026-12-16", "area": "shop", "type": "task", "text": "Call the supplier"}])
    case("repo without report", data["repos"][0]["report"] is None and data["repos"][0]["inbox"] == [])
    case("data cannot close its script tag", "<script>x</script>" not in raw and "\\u003cscript>" in raw)
    case("page escapes values when drawn", "esc(i)" in page and "esc(tq(q.q))" in page)
    notes = Path(tmp, "notes.json")
    notes.write_text(json.dumps({"shop-os": {"summary": "Semana de <b>tarjetas</b>.", "points": ["Tarjetas de regalo"]}}), encoding="utf-8")
    es = Path(tmp, "es.html")
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(a), "--lang", "es", "--notes", str(notes), "--out", str(es)], capture_output=True, text=True)
    page_es = es.read_text(encoding="utf-8") if es.exists() else ""
    data_es = json.loads(page_es.split('<script id="data" type="application/json">')[1].split("</script>")[0]) if page_es else {}
    case("Spanish page and default title", r.returncode == 0 and '<html lang="es">' in page_es and "<title>Panel semanal</title>" in page_es, r.stdout + r.stderr)
    case("Spanish words and headings", data_es.get("t", {}).get("approve") == "Aprobar informe" and data_es["t"]["sections"]["Merged"] == "Lo que se fusionó")
    case("notes carried and escaped in the data", data_es.get("notes", {}).get("shop-os", {}).get("points") == ["Tarjetas de regalo"] and "<b>" not in page_es.split('type="application/json">')[1].split("</script>")[0])
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(Path(tmp, "missing"))], capture_output=True, text=True)
    case("missing folder: exit 2", r.returncode == 2, r.stdout)

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
