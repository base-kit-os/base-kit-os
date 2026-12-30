# AGENTS.md — base-kit-os

> Entry point for any model or tool working **on this repository**. Read this file and then `METHOD.md` whole before doing anything: this repo follows its own method.

## What this repo is
base-kit-os is the source of a kit that makes any git repo ready to work with AI agents under one method: `METHOD.md` (principles, work cycle, safety rules), guardrails, checks, CI, memory and problems folders, method skills, and a guided first session. `_tools/kit.py` copies the kit into a project repo and refreshes it. Users start from `README.md`.

## Owner
The maintainers of this repository on GitHub. Wherever `METHOD.md` says "the owner", it means them. Answer in the language they write in; files are in English, the README in English and Spanish.

## Folder map
| Folder | What it holds | When to read it |
|---|---|---|
| `METHOD.md` | The method every project gets. Its only home | Before any change to the method |
| `kit/` | `manifest.txt` (what projects get) and `_templates/` (files a project then owns) | When adding, removing or moving a kit file |
| `_tools/` | `kit.py` (install, update) and the scripts that travel with the kit | When changing a script, or proving a change |
| `_guardrails/` | Safety hook | Only if a block stops you: report it, do not get around it |
| `skills/` | Method skills that travel with the kit | When a step calls for one |
| `skill/base-kit-os/` | The installer as an Agent Skill (`SKILL.md`) | When changing how agents install the kit |
| `_templates/` | ISA and stage templates | When a project creates a stage |
| `docs/` | `kit-flow.svg` and its archify source | When the flow changes: redraw from the `.archify.json` |
| `memory/`, `problems/` | This repo's decisions, learnings and unfinished work | Start with `python -I _tools/brief.py .`; record when finishing |
| `_meta/tasks.md` | This repo's frequent tasks, shown by `skills/task-menu.md` | When the owner says "menu" |
| `_meta/checks.txt` | This repo's corrections as regex rules | When a correction can be a rule |
| `INSTRUCTIONS.md`, `_meta/project.md` | The chat rules every project receives (its only home), and this repo's own particulars for chat sessions | At the start of a chat session; before changing a chat rule |
| `.github/workflows/` | CI (`base-checks.yml`), and the kit update and weekly report every project runs (`kit-update.yml`, `weekly-report.yml`, both skipped in this repo) | When a PR shows ✗, or when changing how projects update |
| `inbox/` | Proposals for the kit, not yet done (`inbox.md`), ideas for later (`someday.md`), areas (`categories.md`) | When a proposal arrives; before planning a version |
| `_claude-project/` | The short text to paste in the instructions of this repo's Claude Project | When setting up or changing that Project |
| `CHANGELOG.md` | What changed in each kit version | With every version bump |

## Where this repo sits
base-kit-os is the mold, not one of the repos made from it: it has its own Claude Project, it is not in anyone's reporting tree and it writes no weekly report, although its name ends in `-os`. The kit is designed, proven and released here; a personal OS or a business OS only uses it.
- **In:** a project that needs something every project needs sends a proposal, already generic, and it lands as a line in `inbox/inbox.md` (areas in `inbox/categories.md`). The owner decides which ones become work.
- **Out:** merging to `main` is the release. Each project picks it up on Monday with its own `kit-update.yml`, or at once when its owner says "update the kit" there. "In all my projects" is said in the owner's personal OS, never here: the list of projects lives there, and this repo must not know their names.

## Rules for this repo
- **Generic only.** No personal data, no real people, clients or businesses in any file, branch, commit message or pull request text (this repo is public), and no names of the projects that use the kit: examples use neutral names (`shop`, `acme-app`). Only `NOTICE` and the copyright lines name the copyright holder.
- **One home per file.** A kit file is edited here, never in a project. If a project needs something every project needs, it comes here.
- **Prove every change** with `python -I _tools/verify.py` (the same command CI runs). A change to `kit.py` or the manifest needs a case in `_tools/test_kit.py`.
- **Releasing.** `main` is what projects receive (their `kit-update.yml` fetches it weekly). A change projects should notice raises `version:` in `kit/manifest.txt` and adds an entry to `CHANGELOG.md`, in the same pull request. Tags are optional, for projects that pin `BASE_KIT_REF`.
- **Attribution.** Keep `LICENSE` and `NOTICE`; credit any new third-party material in `NOTICE` with its license. New Python files start with the two copyright and SPDX lines.
- **Merging to `main` is the owner's call** (one-way door).
