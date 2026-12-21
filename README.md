# base-kit-os

**English** · [Español](#español)

A kit that turns any git repo into a place where AI agents work under one method: plain folders and markdown, safety rules, checks that prove the work, and a guided first session. It works with Claude Code, Codex, Cursor, Gemini CLI or a local model, because everything lives in the repo, not in one tool's settings.

![How a project repo gets the method](docs/kit-flow.svg)

## What a repo gets
| | |
|---|---|
| `METHOD.md` | Principles, the work cycle, naming, hard rules, five safety rules and a table of one-way and two-way doors (what an agent may do alone, what the owner approves) |
| `AGENTS.md` | The project's own map: who the owner is, what the project is, its folders and its one-way doors. Filled in during the first session |
| `INSTRUCTIONS.md` | The rules every chat session follows (Claude Project or another chat tool), the same in every project: the Project instructions only name the repo and say "read and follow INSTRUCTIONS.md", so a new rule is written once here and reaches every project with the kit update |
| `_guardrails/` | A hook for Claude Code that blocks secrets, risky deletes, force pushes and unknown network calls |
| `_tools/` | `verify.py` (every check and test in one command), `brief.py` (where we are, in one screen), `checks.py`, `links.py`, `recall.py`, `report.py` (the weekly report) |
| `.github/workflows/` | CI that runs `verify.py` on every pull request (merge only on ✓), a weekly kit update that opens a pull request when this repo improves, and a weekly report pull request for the OS this repo reports to |
| `memory/`, `problems/` | Decisions, learnings and unfinished work, in plain text, so the next session (any model) picks up from disk |
| `reports/` | One report a week (`YYYY-Www.md`): facts from git and the repo, plus 2–4 questions the responsible person answers. Reporting is a tree: a project reports to its OS (a client's project to that client's OS), and a client OS sends the owner's personal OS one summary of its projects. Each OS reads the reports below it in its weekly review and sends priorities back (`reports/README.md`) |
| `inbox/` | Ideas, tasks and follow-ups that come up and are not done now: agents notice them, classify them and record them without asking (with a pull request; what an agent proposes is recorded, not executed); a weekly review routes each one (`skills/weekly-review.md`) |
| `skills/` | Method skills: setup, independent review, use it like a user, check against done criteria, walk test, extract practices (skills and methods worth keeping from a project's past work), task menu (say "menu" and tap a frequent task instead of typing it) |
| `_claude-project/`, `_meta/` | The three lines to paste in a Claude Project's instructions, the repo's particulars for chat sessions (`_meta/project.md`: chat language, goals file, its own named rules), the repo map, the repo's own rules, which repo this one reports to and, in an OS, the repos directly below it that its weekly review covers |

The kit never touches your code and never imposes folders beyond these.

## Install

**Easiest: ask your agent.** In any agent that can clone GitHub repos and run Python, paste:

```
Install base-kit-os (https://github.com/base-kit-os/base-kit-os) in <your repo>
and set it up. Follow skill/base-kit-os/SKILL.md from that repo: dry run first,
stop on any conflict, ask me the setup questions in one message, prove it with
verify.py, open a pull request and do not merge it. Give me the PR link, the CI
result and the block for my Claude Project instructions.
```

**As a skill.** `skill/base-kit-os/` follows the open [Agent Skills](https://agentskills.io) format, so agents that support it (Claude, Codex, Cursor and others) can load it. Add that folder as a skill in your agent (in Claude Code, copy it to `~/.claude/skills/`), then say "install base-kit-os in this repo".

**By hand.**
```
git clone --depth 1 https://github.com/base-kit-os/base-kit-os
cd base-kit-os
python -I _tools/kit.py install ../my-project --dry-run   # see what would change
python -I _tools/kit.py install ../my-project             # add the kit
```
Then, in your project, open a session and say "set up this repo": the agent follows `skills/project-setup.md`.

## First session
The setup skill asks the owner six questions in one message (who owns it and what it is, the goal it serves, languages, folders, one-way doors, the Claude Project's name), then fills `AGENTS.md`, draws the repo map (Mermaid; an SVG too if a diagram tool is available) and writes the block to paste into the Claude Project instructions. It proves everything with `verify.py` and opens a pull request.

## Keeping it current
This repo is the source of truth: improvements land here, listed in [`CHANGELOG.md`](CHANGELOG.md).
- **Automatic:** every project gets `.github/workflows/kit-update.yml`. Each Monday (or from the Actions tab) it fetches this repo, runs `kit.py update` and `verify.py`, and opens a pull request if anything changed. You review and merge. Turn on *Settings › Actions › General › Allow GitHub Actions to create and approve pull requests* once. To stay on a fixed version, set the repository variable `BASE_KIT_REF` to a tag or branch.
- **By asking:** tell your agent "update the kit". It follows `skills/kit-update.md` and opens the same pull request right away, with CI and a plain-words summary. In an OS, "update the kit in all my projects" does it for every active repo in `_meta/projects.md` (an `inactive` one is skipped until you mark it active again), and each client OS passes it on to its own projects.
- **By hand:** `python -I _tools/kit.py update ../my-project` from a clone of this repo.

Either way, kit files edited inside a project are never overwritten (they are reported as conflicts), and files the project owns (`AGENTS.md`, `memory/`, `_meta/`…) are never touched.

## Principles
1. The repository is the system: folders, markdown, git. No frameworks.
2. Vendor-independent: nothing important lives in a tool's config folder.
3. Intent first, and "done" means proven.
4. Minimum context: search before reading.
5. Every folder explains itself.
6. The owner's judgment stays theirs: agents propose, the owner decides.

## License and credits
Apache License 2.0: use, modify and share it, also commercially, keeping `LICENSE` and `NOTICE` and marking the files you change. Every project gets both files in `_kit/`. Third-party parts and credited ideas (icm-architect, mote, the Interpretable Context Methodology, Nate Herk's guardrails experiment, claude-mem, LifeOS) are listed in [`NOTICE`](NOTICE). Shared as is, without warranty or support commitment.

---

## Español

[English](#base-kit-os) · **Español**

Un kit que convierte cualquier repositorio git en un lugar donde los agentes de IA trabajan con un mismo método: carpetas y markdown, reglas de seguridad, checks que prueban el trabajo y una primera sesión guiada. Funciona con Claude Code, Codex, Cursor, Gemini CLI o un modelo local, porque todo vive en el repo y no en la configuración de una herramienta.

## Qué recibe un repo
| | |
|---|---|
| `METHOD.md` | Principios, el ciclo de trabajo, convenciones de nombres, reglas duras, cinco reglas de seguridad y una tabla de puertas de una y dos vías (qué puede hacer un agente solo y qué aprueba el dueño) |
| `AGENTS.md` | El mapa propio del proyecto: quién es el dueño, qué es el proyecto, sus carpetas y sus puertas de una vía. Se llena en la primera sesión |
| `INSTRUCTIONS.md` | Las reglas que sigue toda sesión de chat (Project de Claude u otra herramienta), iguales en todos los proyectos: las instrucciones del Project solo nombran el repo y dicen "lee y sigue INSTRUCTIONS.md", así una regla nueva se escribe una vez aquí y llega a cada proyecto con la actualización del kit |
| `_guardrails/` | Un hook para Claude Code que bloquea secretos, borrados riesgosos, force push y llamadas de red desconocidas |
| `_tools/` | `verify.py` (todos los checks y tests en un comando), `brief.py` (dónde estamos, en una pantalla), `checks.py`, `links.py`, `recall.py`, `report.py` (el informe semanal) |
| `.github/workflows/` | CI que corre `verify.py` en cada pull request (se fusiona solo con ✓) , una actualización semanal del kit que abre un pull request cuando este repo mejora y un pull request semanal con el informe para el OS al que reporta este repo |
| `memory/`, `problems/` | Decisiones, aprendizajes y trabajo pendiente en texto plano, para que la siguiente sesión (con cualquier modelo) retome desde el disco |
| `reports/` | Un informe por semana (`YYYY-Www.md`): hechos sacados de git y del repo, más 2–4 preguntas que responde la persona responsable. Los informes forman un árbol: un proyecto reporta a su OS (el proyecto de un cliente, al OS de ese cliente) y el OS de cada cliente envía al OS personal del dueño un solo resumen de sus proyectos. Cada OS lee los informes de abajo en su revisión semanal y devuelve las prioridades (`reports/README.md`) |
| `inbox/` | Ideas, tareas y seguimientos que surgen y no se hacen ahora: los agentes los detectan, los clasifican y los registran sin preguntar (con un pull request; lo que propone un agente se registra, no se ejecuta); una revisión semanal da destino a cada uno (`skills/weekly-review.md`) |
| `skills/` | Skills del método: configuración, revisión independiente, usarlo como el usuario, verificar contra los criterios de terminado, walk test, extraer prácticas (skills y metodologías que vale la pena guardar del trabajo de un proyecto), menú de tareas (di "menú" y toca una tarea frecuente en vez de escribirla) |
| `_claude-project/`, `_meta/` | Las tres líneas para pegar en las instrucciones de un Project de Claude, lo particular del repo para las sesiones de chat (`_meta/project.md`: idioma del chat, archivo de metas, sus reglas propias con nombre), el mapa del repo, las reglas propias del repo a qué repo reporta este y, en un OS, los repos directamente debajo que cubre su revisión semanal |

El kit nunca toca tu código ni impone carpetas aparte de estas.

## Instalación

**Lo más fácil: pídeselo a tu agente.** En cualquier agente que pueda clonar repos de GitHub y correr Python, pega:

```
Instala base-kit-os (https://github.com/base-kit-os/base-kit-os) en <tu repo>
y configúralo. Sigue skill/base-kit-os/SKILL.md de ese repo: primero un dry run,
detente ante cualquier conflicto, hazme las preguntas de configuración en un solo
mensaje, pruébalo con verify.py, abre un pull request y no lo fusiones. Dame el
link del PR, el resultado del CI y el bloque para las instrucciones de mi Project de Claude.
```

**Como skill.** `skill/base-kit-os/` sigue el formato abierto [Agent Skills](https://agentskills.io), así que los agentes que lo soportan (Claude, Codex, Cursor y otros) pueden cargarla. Agrega esa carpeta como skill en tu agente (en Claude Code, cópiala en `~/.claude/skills/`) y di "instala base-kit-os en este repo".

**A mano.**
```
git clone --depth 1 https://github.com/base-kit-os/base-kit-os
cd base-kit-os
python -I _tools/kit.py install ../mi-proyecto --dry-run   # ver qué cambiaría
python -I _tools/kit.py install ../mi-proyecto             # agregar el kit
```
Después, en tu proyecto, abre una sesión y di "configura este repo": el agente sigue `skills/project-setup.md`.

## Primera sesión
La skill de configuración le hace al dueño seis preguntas en un solo mensaje (quién es el dueño y qué es el proyecto, a qué meta sirve, idiomas, carpetas, puertas de una vía y nombre del Project de Claude). Luego llena `AGENTS.md`, dibuja el mapa del repo (en Mermaid, y también en SVG si hay una herramienta de diagramas) y escribe el bloque para pegar en las instrucciones del Project. Lo prueba todo con `verify.py` y abre un pull request.

## Mantenerlo al día
Este repo es la fuente de la verdad: las mejoras llegan aquí y quedan en [`CHANGELOG.md`](CHANGELOG.md).
- **Automático:** cada proyecto recibe `.github/workflows/kit-update.yml`. Cada lunes (o a mano desde la pestaña Actions) trae este repo, corre `kit.py update` y `verify.py`, y abre un pull request si algo cambió. Tú lo revisas y lo fusionas. Activa una sola vez *Settings › Actions › General › Allow GitHub Actions to create and approve pull requests*. Para quedarte en una versión fija, define la variable del repositorio `BASE_KIT_REF` con un tag o una rama.
- **Pidiéndolo:** dile a tu agente "actualiza el kit". Sigue `skills/kit-update.md` y abre el mismo pull request en el momento, con CI y un resumen en palabras simples. En un OS, "actualiza el kit en todos mis proyectos" lo hace con cada repo activo de `_meta/projects.md` (uno `inactive` se salta hasta que lo vuelvas a marcar activo), y el OS de cada cliente lo pasa a sus propios proyectos.
- **A mano:** `python -I _tools/kit.py update ../mi-proyecto` desde un clon de este repo.

En ambos casos, los archivos del kit editados dentro de un proyecto nunca se sobrescriben (se reportan como conflicto), y los archivos del proyecto (`AGENTS.md`, `memory/`, `_meta/`…) nunca se tocan.

## Principios
1. El repositorio es el sistema: carpetas, markdown y git. Sin frameworks.
2. Independiente del proveedor: nada importante vive en la configuración de una herramienta.
3. Primero la intención; "terminado" significa probado.
4. Contexto mínimo: buscar antes de leer.
5. Cada carpeta se explica sola.
6. El criterio del dueño es suyo: los agentes proponen, el dueño decide.

## Licencia y créditos
Licencia Apache 2.0: úsalo, modifícalo y compártelo, también con fines comerciales, conservando `LICENSE` y `NOTICE` y marcando los archivos que cambies. Cada proyecto recibe ambos archivos en `_kit/`. Las partes de terceros y las ideas reconocidas (icm-architect, mote, la Interpretable Context Methodology, el experimento de guardrails de Nate Herk, claude-mem, LifeOS) están en [`NOTICE`](NOTICE). Se comparte tal cual, sin garantía ni compromiso de soporte.
