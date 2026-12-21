# AGENTS.md — [Project name]

> Entry point for any model or tool (Claude Code, Codex, Gemini CLI, Cursor, a local model).
> Read this file and then **`METHOD.md` whole** before doing anything: it holds the work cycle, the conventions and the safety rules.
> **First session:** while this file has `[[PENDING` lines, run `skills/project-setup.md` before anything else.

## Owner
[[PENDING: name, role and city of the owner]] — the person who answers the setup questions, approves one-way doors and merges. Wherever `METHOD.md` says "the owner", it means them.
Chat language: `_meta/project.md`. Working files of this repo are in [[PENDING: English or Spanish]].

## What this project is
[[PENDING: one or two sentences]]

**Serves:** [[PENDING: the owner's goal this project serves (a G of their TELOS, if they keep one)]]. If a task does not connect to it, say so.

## Folder map
| Folder | What it holds | When to read it |
|---|---|---|
| `METHOD.md` | The method and safety rules, from base-kit-os. Do not edit here | Always, before acting |
| `INSTRUCTIONS.md` | The rules every chat session (Claude Project) follows, the same in every project, from base-kit-os. Do not edit here | At the start of a chat session |
| `memory/` | Decisions and learnings of this project | Start with `python -I _tools/brief.py .`; record when finishing |
| `problems/` | Unfinished work, one file per problem | When a task ends with part undone |
| `inbox/` | Ideas, tasks and follow-ups to do later; areas and review day in `categories.md` | When you notice something that will not be done now; in the weekly review |
| `skills/` | Techniques in plain markdown | When a step calls for one |
| `_tools/` | `brief.py`, `verify.py` (runs `checks.py`, `links.py` and every test), `recall.py` | When starting (brief) and proving a result (verify) |
| `.github/workflows/` | CI: runs `verify.py` on every pull request; a red ✗ means not done | When a PR shows ✗ |
| `_meta/checks.txt` | This repo's corrections as regex rules | When a correction can be a rule |
| `_meta/repo-map.md` | Map of this repo (Mermaid; `repo-map.svg` if drawn) | To orient yourself or explain the repo |
| `_meta/projects.md` | Which repo this one reports to (project → its OS → personal OS) and, in an OS, the repos directly below it that its weekly review covers | In the weekly review; when adding a project |
| `_meta/project.md` | This repo's particulars for chat sessions: chat language, what to prioritize with, its own named rules | At the start of a chat session, after `INSTRUCTIONS.md` |
| `_meta/tasks.md` | The owner's frequent tasks in this repo, shown with the kit's as a menu to tap (`skills/task-menu.md`) | When the owner says "menu" (or "menú") |
| `_claude-project/` | The short text to paste in the Claude Project instructions (repo name and "read INSTRUCTIONS.md") | When setting up or changing the Project on claude.ai |
| `_guardrails/` | Safety hook | Only if a block stops you: report it, do not get around it |
| [[PENDING: this project's own folders, e.g. `src/`, `stages/`]] | | |

## One-way doors of this project
The table in `METHOD.md` applies. Add here the actions of this project that a person always approves: [[PENDING: e.g. deploy to production, run a migration, send to a client]].

## Project rules
- [[PENDING: rules specific to this project]]

## Kit
This repo uses base-kit-os (version in `.kit-lock`). Files listed in `.kit-lock` are refreshed with `python -I _tools/kit.py update <this repo>`, run from a clone of base-kit-os (or say "update the kit": `skills/kit-update.md`): do not edit them here; propose the change upstream. The kit's license and authorship are in `_kit/LICENSE` and `_kit/NOTICE`: keep both when sharing or changing kit files. This file, `memory/` entries, `skills/README.md`, `_meta/` and `_claude-project/` belong to this project.
