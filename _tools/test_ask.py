# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_ask.py — proves ask.py routes requests in English and Spanish to the same workflow every time,
covers every kit task of the menu, reads this repo's own tasks, and says so when nothing or more than one fits.

Run from the repo root:  python -I _tools/test_ask.py
Uses throwaway folders in a temp directory; this repo is not touched.
"""
import contextlib
import importlib.util
import io
import json
import re
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ask", HERE / "ask.py")
ask = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ask)
ROOT = HERE.parent
BARE = Path(tempfile.mkdtemp()) / "repo"  # no _meta/tasks.md: kit routes only, whatever this repo's own tasks are
results = []


def case(name, good, detail=""):
    good = bool(good)
    results.append(good)
    print(f"{'OK  ' if good else 'FAIL'} {name}" + ("" if good else f"\n     {detail}"))


def route_id(request, root=BARE):
    r = ask.ask(request, root)
    return r["route"]["id"] if r["route"] else r["status"]


EXPECTED = {
    "actualiza el kit": "kit-update",
    "Actualiza el kit en todos mis proyectos": "cascade",
    "update the kit in all my projects": "cascade",
    "haz la revisión semanal": "weekly-review",
    "¿Dónde estamos?": "brief",
    "anota esta idea para después": "capture",
    "agrega un proyecto nuevo": "register",
    "responde el informe de esta semana": "report",
    "menú": "menu",
    "verifica que todo pase": "verify",
    "configura este repo": "setup",
    "instala el kit en un repo": "install",
    "¿A cuál proyecto mando esto?": "one-entry",
    "quiero una entrada única para todo": "one-entry",
    "hazme un café": "none",
}
for request, want in EXPECTED.items():
    got = route_id(request)
    case(f"'{request}' -> {want}", got == want, f"got {got}")

# Same answer every time (no randomness, no order effects).
case("same request, same answer", len({route_id("actualiza el kit en todos mis proyectos") for _ in range(5)}) == 1)

# Every kit task of the menu (skills/task-menu.md) has a route, found by its own label.
menu = (ROOT / "skills" / "task-menu.md").read_text(encoding="utf-8").split("## Kit tasks", 1)[1].split("##", 1)[0]
labels = [c.split("|")[2].strip() for c in menu.splitlines() if c.startswith("|") and not re.match(r"\|\s*(Group|-)", c)]
missing = [l for l in labels if ask.ask(l, BARE)["status"] != "found" or ask.ask(l, BARE)["route"]["label"] != l]
case("every kit menu task routes to itself", bool(labels) and not missing, f"missing: {missing}")

# Every skill a route names exists in base-kit-os (kit-only routes included) or travels with the kit.
manifest = (ROOT / "kit" / "manifest.txt")
if manifest.exists():
    shipped = {l.split()[1] for l in manifest.read_text(encoding="utf-8").splitlines() if l[:5] in ("owned", "seed ")}
    bad = [r["id"] for r in ask.ROUTES if r["skill"] and not (ROOT / r["skill"]).exists()]
    bad += [r["id"] for r in ask.ROUTES if r["skill"] and not r.get("kit_only") and r["skill"] not in shipped]
    case("route skills exist and travel with the kit", not bad, f"bad: {bad}")
    tools = [w for r in ask.ROUTES for c in r["first"] for w in re.findall(r"_tools/\w+\.py", c)]
    case("first calls name kit scripts", all(t in shipped or (ROOT / t).exists() for t in tools),
         f"{[t for t in tools if t not in shipped]}")

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "_meta").mkdir()
    (root / "_meta" / "tasks.md").write_text(
        "# Task menu\n\n| Group | Label | What to do |\n|---|---|---|\n"
        "| Shop | Nueva ficha de producto | Write a listing with stages/ for <product> |\n"
        "| Mine | Weekly review | Apply skills/weekly-review.md, then email the summary |\n", encoding="utf-8")
    r = ask.ask("haz una ficha de producto para el cuadro nuevo", root)
    case("reads this repo's own tasks", r["route"] and r["route"]["label"] == "Nueva ficha de producto", str(r))
    r = ask.ask("weekly review", root)
    case("a project task replaces the kit task of the same label",
         r["route"] and r["route"].get("project") and "email" in r["route"]["what"], str(r))
    out = ask.render(ask.ask("instala el kit", root), "instala el kit", root)
    case("kit-only skill outside base-kit-os points to the clone", ask.KIT_CLONE in out, out)
    case("ask works with no _meta/tasks.md", route_id("menú", root / "nowhere") == "menu")

# Ties and no match are not guessed.
fake = [{"id": "x", "label": "X", "keywords": ["alpha"], "skill": None, "first": [], "doors": [], "done": "."},
        {"id": "y", "label": "Y", "keywords": ["alpha"], "skill": None, "first": [], "doors": [], "done": "."}]
saved, ask.ROUTES = ask.ROUTES, fake
case("a tie lists the candidates instead of picking one", ask.ask("alpha", Path("/nonexistent"))["status"] == "tie")
ask.ROUTES = saved

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    code = ask.main(["--json", "actualiza el kit"], BARE)
data = json.loads(buf.getvalue())
case("--json gives the workflow and exit 0", code == 0 and data["route"]["id"] == "kit-update" and data["route"]["first"])
with contextlib.redirect_stdout(io.StringIO()):
    code = ask.main(["hazme un café"], BARE)
case("no match exits 1", code == 1)

print(f"\n{sum(results)}/{len(results)} passed")
raise SystemExit(0 if all(results) else 1)
