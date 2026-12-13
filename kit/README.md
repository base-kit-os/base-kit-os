# kit/ — What a project repo gets, and from where

`manifest.txt` lists every file that `_tools/kit.py` copies into a project repo; `_templates/` holds the starting files a project then owns. This repo is the only home of each kit file; projects carry copies that `kit.py update` refreshes.

![How a project repo gets the method](../docs/kit-flow.svg)

## Three kinds of entry in `manifest.txt`
- **owned** `<path> [< source]`: copied from this repo (from `source` when given, e.g. `LICENSE` lands as `_kit/LICENSE`); `update` refreshes it unless the project edited it.
- **seed** `<path>`: copied once from `_templates/<path>` if missing; then the project owns it (its `AGENTS.md`, its memory, its rules).

## Rules
- Never edit a kit file inside a project (they are listed in the project's `.kit-lock`). Improve it here, then run `update` in each project.
- `kit.py` never deletes and never runs git. A project copy that was edited, or a file that existed before the kit, is reported as `CONFLICT` and left alone.
- Raise `version:` in `manifest.txt` and add a `CHANGELOG.md` entry when the kit changes in a way projects should notice. Projects pick it up through their `kit-update.yml` pull request.
- Every change here is proven with `python -I _tools/verify.py`, the same command CI runs.

## Why a manifest and a script
A GitHub template repo copies once and then drifts: each project keeps its own `guard.py` and `checks.py`. Submodules break on shallow clones and in some hosted agent workspaces. A package is a framework (principle 1). A manifest plus a copy-and-refresh script keeps one home per file with no new machinery.
