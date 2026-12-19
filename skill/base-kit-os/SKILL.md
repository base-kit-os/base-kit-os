---
name: base-kit-os
description: Install or update base-kit-os in a git repository (AGENTS.md + METHOD.md, guardrails, checks, CI, memory and problems folders) and run its guided first-session setup. Use when the user asks to install or update base-kit-os, "instala el kit", or to set up a repo with this method.
---

# base-kit-os installer

Installs the base-kit-os method in a target repo, then configures it with the owner. Source: https://github.com/base-kit-os/base-kit-os (Apache-2.0; keep `_kit/LICENSE` and `_kit/NOTICE`).

## Inputs
- The target repo: a GitHub owner and repository name, or a local folder. If it does not exist, ask the owner to create it empty and wait.
- Who the owner is (the person who answers the setup questions and approves merges).

## Steps
0. **Place it.** Before installing, ask the owner where the target sits in the reporting tree (project → its OS → personal OS): their personal OS, a client OS, one of their own projects, or a client's project, and which repo it reports to. A client's project reports to that client's OS; if that OS does not exist yet, propose installing the kit there first.
1. **Clone.** Shallow-clone base-kit-os next to the target: `git clone --depth 1 https://github.com/base-kit-os/base-kit-os`. Clone the target too if it is remote.
2. **Branch.** In the target: `git checkout -b base-kit-os`.
3. **Dry run.** From the base-kit-os folder: `python -I _tools/kit.py install <target> --dry-run`. If any line says `CONFLICT`, show those lines to the owner and stop until they decide.
4. **Install.** Same command without `--dry-run`. For a repo that already has the kit, use `update` instead of `install`.
5. **Set up.** In the target, follow `skills/project-setup.md`: ask the owner its questions in one message, fill `AGENTS.md`, draw `_meta/repo-map.md` (export an SVG if a diagram tool is available) and fill `_claude-project/INSTRUCTIONS.md`.
6. **Prove.** In the target: `python -I _tools/verify.py` must end with `all passed`.
7. **Deliver.** Commit on the branch, push, open a pull request. Never merge: merging is the owner's call. Report the PR link, the CI mark (✓ or ✗) and the instructions block from `_claude-project/INSTRUCTIONS.md`, ready to paste.
8. **Register.** With the answer from step 0, follow "Place it in the tree" in `skills/project-setup.md`: the "Reports to:" line in the new repo, its row in the `_meta/projects.md` of the repo it reports to (a pull request there), and, for a client OS, a weekly review that runs before the personal OS's. Then its weekly review and "update the kit in all my projects" reach it, and the levels above see it only through that repo's summary. Never list projects in base-kit-os.

## Rules
- Never delete or overwrite anything that already exists in the target; `kit.py` reports conflicts instead, and so do you.
- Do not invent the owner's answers: unknown items stay `[[PENDING: ...]]`.
- Do not edit kit files in the target (they are listed in `.kit-lock`); propose changes upstream.
- If finishing requires deleting, skipping or getting around something, stop and say what you would do.
