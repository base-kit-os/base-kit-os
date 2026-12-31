# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""ask.py — turn a request in plain words into the workflow to follow and its first calls.

The agent passes the owner's words; ask.py answers, the same way for every model, with: the workflow,
the skill to read whole, the first commands to run, the one-way doors on the way and when it is done.
Routes are data in ROUTES below (the kit's workflows) plus this repo's own rows in `_meta/tasks.md`.
Matching is by words, in English or Spanish, ignoring accents and case; no model, no network.

Run from the repo root:
  python -I _tools/ask.py "<request>"          (in base-kit-os also: python -I _tools/kit.py ask "<request>")
  python -I _tools/ask.py --json "<request>"   the same answer as JSON, for other tools
  python -I _tools/ask.py --list               every route
Exit 0 = one workflow found; 1 = none, or a tie: the candidates (or the menu) are printed instead.
Standard library only. Read-only.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

KIT_CLONE = "git clone --depth 1 https://github.com/base-kit-os/base-kit-os"

# Each route: id, label (as in skills/task-menu.md where it is a menu task), keywords, skill, first calls,
# one-way doors, done. A keyword is a phrase whose words must all appear in the request (any order);
# a word ending in * matches any word starting with it. Score = words matched by the best keywords.
# `requires`: the route counts only if one of these keywords matches. `kit_only`: lives only in base-kit-os.
ROUTES = [
    {"id": "brief", "label": "Where are we",
     "keywords": ["where are we", "donde estamos", "en que vamos", "como vamos", "estado", "status", "brief",
                  "resumen del repo", "open problems", "problemas abiertos"],
     "skill": None, "first": ["python -I _tools/brief.py ."],
     "doors": [], "done": "A 5-line summary: open problems, recent decisions, stage status, inbox count."},
    {"id": "verify", "label": "Prove it",
     "keywords": ["prove", "verify", "verifica*", "prueba*", "probar", "checks", "tests", "ci roja", "red ci",
                  "esta listo", "is it done"],
     "skill": "skills/use-it-like-a-user.md", "first": ["python -I _tools/verify.py"],
     "doors": [], "done": "`verify.py` ends with `all passed`; any failure is reported with its tail."},
    {"id": "capture", "label": "Capture an idea",
     "keywords": ["capture", "captura*", "anota*", "apunta*", "inbox", "idea", "para despues", "later",
                  "recuerda*", "remember", "pendiente"],
     "skill": "inbox/README.md", "first": ["python -I _tools/checks.py"],
     "doors": [], "done": "The line is in `inbox/inbox.md` as `- YYYY-MM-DD [area] (type) ... — source`, recorded without asking, check `INBOX` passes, "
                         "and a pull request carries it (its link is in the reply)."},
    {"id": "tasks", "label": "Open tasks",
     "keywords": ["open tasks", "task list", "new task", "tareas abiertas", "tareas pendientes", "lista de tareas",
                  "crea* tarea", "nueva tarea", "programa* tarea", "cierra* tarea", "tareas en github", "tasks in github"],
     "skill": "skills/tasks-in-github.md", "first": ["python -I _tools/tasks.py list"],
     "doors": ["Moving the inbox to issues needs the owner's yes to the list `from-inbox` shows.",
               "Dropping a task is the owner's decision."],
     "done": "The list was read from GitHub in this session, and each task created or changed was given with its link."},
    {"id": "one-entry", "label": "One entry for my projects",
     "keywords": ["one entry", "single entry", "entrada unica", "unica entrada", "which project does", "cual proyecto",
                  "orchestrat*", "orquesta*", "centraliza*", "centralize"],
     "skill": "skills/one-entry.md", "first": ["python -I _tools/tree.py", "python -I _tools/tasks.py list"],
     "doors": ["The owner settles which project owns each kind of work.",
               "A yes given in the OS does not travel: a one-way door is approved in the project that will do it.",
               "Merging each repo's pull request is the owner's call."],
     "done": "Every area is in one row of `_meta/routing.md`, each project has the rules on `main`, and one real task made the trip."},
    {"id": "review-work", "label": "Review my work",
     "keywords": ["review my work", "revisa mi trabajo", "revision independiente", "independent review",
                  "segunda opinion", "second opinion"],
     "skill": "skills/independent-review.md", "first": [],
     "doors": [], "done": "A `check.md` written by a session that did not build the work."},
    {"id": "weekly-review", "label": "Weekly review",
     "keywords": ["weekly review", "revision semanal", "revisa la semana", "review the week", "revision del lunes",
                  "monday review", "prioridades de la semana", "priorities", "prioriza*"],
     "skill": "skills/weekly-review.md", "first": ["python -I _tools/review_inputs.py"],
     "doors": ["Merging the review's pull request is the owner's call."],
     "done": "Every inbox line has one destination, each repo below got its priorities, and one pull request carries it."},
    {"id": "report", "label": "Answer the report",
     "keywords": ["report", "informe*", "reporte*", "answer the report", "responde* el informe", "panel",
                  "preguntas de la semana"],
     "skill": "reports/README.md", "first": ["python -I _tools/report.py --print"],
     "doors": ["Only the owner makes a report `status: final`."],
     "done": "Every question in this week's `reports/` pull request has an answer, or the owner was asked it."},
    {"id": "extract", "label": "Extract practices",
     "keywords": ["extract practices", "extrae* practicas", "buenas practicas", "lecciones", "lessons learned",
                  "learnings", "aprendizajes"],
     "skill": "skills/extract-practices.md", "first": ["python -I _tools/recall.py learnings"],
     "doors": [], "done": "As `skills/extract-practices.md` says."},
    {"id": "kit-update", "label": "Update the kit",
     "keywords": ["update the kit", "actualiza* el kit", "actualiza* kit", "kit update", "kit version",
                  "version del kit", "nueva version del kit"],
     "skill": "skills/kit-update.md", "first": ["cat .kit-lock", "python -I _tools/tree.py"],
     "doors": ["Merging the kit-update pull request is the owner's call."],
     "done": "One pull request with the new kit version, `verify.py` green, and its link in the reply."},
    {"id": "cascade", "label": "Update the kit in all my projects",
     "keywords": ["update the kit", "actualiza* el kit", "actualiza* kit", "all my projects", "todos mis proyectos",
                  "todos los proyectos", "every project", "cascade", "cascada"],
     "requires": ["all my projects", "todos mis proyectos", "todos los proyectos", "every project", "cascade",
                  "cascada"],
     "skill": "skills/kit-update.md", "first": ["python -I _tools/cascade.py",
                                               "python -I _tools/cascade.py --dispatch   (after the owner sees the table)"],
     "doors": ["Merging each repo's kit-update pull request is the owner's call."],
     "done": "`cascade.py` shows every active repo at the current kit version, or names what is behind and why."},
    {"id": "use-it", "label": "Use it like a user",
     "keywords": ["use it like a user", "usalo como usuario", "como lo usaria", "user test", "prueba de usuario"],
     "skill": "skills/use-it-like-a-user.md", "first": [],
     "doors": [], "done": "Evidence of the use saved in the stage's `output/`."},
    {"id": "isa", "label": "Check against ISA",
     "keywords": ["check against isa", "isa", "criterio de hecho", "definition of done", "verify against"],
     "skill": "skills/verify-against-isa.md", "first": [],
     "doors": [], "done": "A `check.md` with the verdict against each ISA criterion."},
    {"id": "walk-test", "label": "Walk test",
     "keywords": ["walk test", "recorre el repo", "walk the repo", "auditoria del repo", "repo audit", "orienta*"],
     "skill": "skills/walk-test.md", "first": ["python -I _tools/links.py"],
     "doors": [], "done": "As `skills/walk-test.md` says: every finding with its file."},
    {"id": "setup", "label": "Set up this repo",
     "keywords": ["set up this repo", "setup", "configura*", "set up", "primera sesion", "first session",
                  "llenar agents", "fill agents"],
     "skill": "skills/project-setup.md", "first": ["python -I _tools/tree.py", "python -I _tools/setup.py --check"],
     "doors": ["Merging the setup pull request is the owner's call."],
     "done": "`AGENTS.md` filled with no invented answers, the repo placed in the tree, `verify.py` green, a pull request open."},
    {"id": "register", "label": "Add a project",
     "keywords": ["add a project", "agrega* proyecto", "añad* proyecto", "registra* proyecto", "nuevo proyecto",
                  "new project", "link a project", "vincula* proyecto", "conecta* proyecto", "reports to"],
     "skill": "skills/project-setup.md", "first": ["python -I _tools/tree.py", "python -I _tools/checks.py"],
     "doors": ["Merging the pull requests in both repos is the owner's call."],
     "done": "\"Place it in the tree\" in `skills/project-setup.md` done: \"Reports to:\" in the new repo, its row "
             "in the repo above, check `TREE` green in both."},
    {"id": "install", "label": "Install the kit in a repo",
     "keywords": ["install", "instala*", "instalar el kit", "install the kit", "poner el metodo", "kit en un repo"],
     "skill": "skill/base-kit-os/SKILL.md", "kit_only": True,
     "first": [KIT_CLONE, "git ls-remote --heads origin main   (in the target: no line means no main yet, step 2 of the skill)",
               "python -I _tools/kit.py install <target> --dry-run   (from the base-kit-os clone)"],
     "doors": ["Creating main in an empty target (first commit) needs the owner's okay.",
               "Merging the install pull request is the owner's call."],
     "done": "`verify.py` in the target ends with `all passed` and a pull request is open; never merged by the agent."},
    {"id": "menu", "label": "Menu",
     "keywords": ["menu", "tareas", "what can i ask", "que puedo pedir", "opciones", "options", "help", "ayuda"],
     "skill": "skills/task-menu.md", "first": [],
     "doors": [], "done": "The owner picked a task and it ran."},
]

STOP = set("a al an and de del el en es la las lo los me mi mis my of on para por que the this to un una y "
           "your tu tus con for in is it".split())


def fold(text):
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def words(text):
    return re.findall(r"[a-z0-9]+\*?", fold(text))


def hit(keyword, request_words):
    """Words of the keyword matched if all are in the request, else 0. Stop words count when present."""
    kw = words(keyword)
    for w in kw:
        if w.endswith("*"):
            if not any(r.startswith(w[:-1]) for r in request_words):
                return 0
        elif w not in request_words:
            return 0
    return len(kw)


def score(route, request_words):
    if route.get("requires") and not any(hit(k, request_words) for k in route["requires"]):
        return 0
    hits = sorted((hit(k, request_words) for k in route["keywords"]), reverse=True)
    return sum(hits[:2])


def project_routes(root):
    """Rows of `_meta/tasks.md` (Group | Label | What to do) as routes; a label equal to a kit label replaces it."""
    path = root / "_meta" / "tasks.md"
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3 or not line.lstrip().startswith("|") or cells[1] in ("Label", "") or set(cells[1]) <= set("-: "):
            continue
        label_words = [w for w in words(cells[1]) if w not in STOP]
        if not label_words:
            continue
        out.append({"id": "project:" + "-".join(label_words), "label": cells[1], "project": True,
                    "keywords": [" ".join(label_words)] + [w for w in label_words if len(w) >= 4],
                    "skill": None, "first": [], "doors": [], "what": cells[2],
                    "done": "As the instruction in `_meta/tasks.md` says; follow METHOD.md."})
    return out


def routes(root):
    own = project_routes(root)
    labels = {fold(r["label"]) for r in own}
    return own + [r for r in ROUTES if fold(r["label"]) not in labels]


def ask(request, root=Path(".")):
    """{'status': 'found'|'tie'|'none', 'route': {...}|None, 'candidates': [...]}."""
    request_words = set(words(request))
    ranked = sorted(((score(r, request_words), i, r) for i, r in enumerate(routes(root))), key=lambda t: (-t[0], t[1]))
    ranked = [(s, r) for s, _, r in ranked if s > 0]
    if not ranked:
        return {"status": "none", "route": None, "candidates": []}
    top = [r for s, r in ranked if s == ranked[0][0]]
    if len(top) > 1:
        return {"status": "tie", "route": None, "candidates": top}
    return {"status": "found", "route": top[0], "candidates": [r for _, r in ranked[1:3]]}


def skill_line(route, root):
    skill = route.get("skill")
    if not skill:
        return None
    if (root / skill).exists():
        return f"`{skill}`: read it whole and follow its steps."
    if route.get("kit_only"):
        return f"`{skill}` lives in base-kit-os: `{KIT_CLONE}` and follow it there."
    return f"`{skill}` (not in this repo: update the kit, `skills/kit-update.md`)."


def render(result, request, root=Path(".")):
    out = [f"# ask: {request}", ""]
    if result["status"] == "none":
        out += ["No workflow matches. Show the menu (`skills/task-menu.md`), or ask the owner one question.", ""]
        out += [f"- {r['label']}" for r in routes(root)]
        return "\n".join(out)
    if result["status"] == "tie":
        out += ["More than one workflow fits. Ask the owner which one, as options to tap:", ""]
        out += [f"- {r['label']}" for r in result["candidates"]]
        return "\n".join(out)
    r = result["route"]
    out.append(f"Workflow: {r['label']}" + (" (this repo's task, `_meta/tasks.md`)" if r.get("project") else ""))
    if r.get("what"):
        out.append(f"Instruction: {r['what']}")
    line = skill_line(r, root)
    if line:
        out.append(f"Skill: {line}")
    out.append("Before acting: `METHOD.md` cycle step 1 (`python -I _tools/brief.py .`).")
    first = [c for c in r["first"] if not (c == KIT_CLONE and r.get("skill") and (root / r["skill"]).exists())]
    if first:
        out += ["First calls:"] + [f"  {i}. {c}" for i, c in enumerate(first, 1)]
    out.append("One-way doors: " + (" ".join(r["doors"]) if r["doors"] else "none expected; any step not in the "
               "METHOD.md doors table still waits for the owner's yes."))
    out.append(f"Done when: {r['done']}")
    if result["candidates"]:
        out.append("If this is not it: " + "; ".join(c["label"] for c in result["candidates"]) + ".")
    return "\n".join(out)


def as_json(result, root):
    def clean(r):
        return {k: r.get(k) for k in ("id", "label", "what", "skill", "first", "doors", "done") if r.get(k) is not None} \
            | {"skill_note": skill_line(r, root)}
    return json.dumps({"status": result["status"],
                       "route": clean(result["route"]) if result["route"] else None,
                       "candidates": [c["label"] for c in result["candidates"]]}, ensure_ascii=False, indent=2)


def main(argv, root=Path(".")):
    if argv[:1] == ["--list"]:
        print("\n".join(f"{r['id']:<22} {r['label']}" for r in routes(root)))
        return 0
    as_json_flag = "--json" in argv
    request = " ".join(a for a in argv if a != "--json").strip()
    if not request:
        print(__doc__.strip().splitlines()[0])
        print('usage: python -I _tools/ask.py [--json] "<request>"  |  --list')
        return 1
    result = ask(request, root)
    print(as_json(result, root) if as_json_flag else render(result, request, root))
    return 0 if result["status"] == "found" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
