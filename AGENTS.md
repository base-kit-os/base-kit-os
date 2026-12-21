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
| `_meta/checks.txt` | This repo's corrections as regex rules | When a correction can be a rule |
| `INSTRUCTIONS.md`, `_meta/project.md` | The chat rules every project receives (its only home), and this repo's own particulars for chat sessions | At the start of a chat session; before changing a chat rule |
| `.github/workflows/` | CI (`base-checks.yml`), and the kit update and weekly report every project runs (`kit-update.yml`, `weekly-report.yml`, both skipped in this repo) | When a PR shows ✗, or when changing how projects update |
| `CHANGELOG.md` | What changed in each kit version | With every version bump |

## Rules for this repo
- **Generic only.** No personal data, no real people, clients or businesses in any file: examples use neutral names (`shop`, `acme-app`). Only `NOTICE` and the copyright lines name the copyright holder.
- **One home per file.** A kit file is edited here, never in a project. If a project needs something every project needs, it comes here.
- **Prove every change** with `python -I _tools/verify.py` (the same command CI runs). A change to `kit.py` or the manifest needs a case in `_tools/test_kit.py`.
- **Releasing.** `main` is what projects receive (their `kit-update.yml` fetches it weekly). A change projects should notice raises `version:` in `kit/manifest.txt` and adds an entry to `CHANGELOG.md`, in the same pull request. Tags are optional, for projects that pin `BASE_KIT_REF`.
- **Attribution.** Keep `LICENSE` and `NOTICE`; credit any new third-party material in `NOTICE` with its license. New Python files start with the two copyright and SPDX lines.
- **Merging to `main` is the owner's call** (one-way door).
