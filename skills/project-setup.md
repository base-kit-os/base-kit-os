# Project setup

Turns a repo that just received base-kit-os into a configured project: its `AGENTS.md` filled in, a map of the repo drawn, and the text to paste into the Claude Project instructions. Pilot until its first real use.

## When to use it
- `python -I _tools/brief.py .` says `Setup pending`, or `AGENTS.md` still has `[[PENDING` lines.
- The owner says "configura este repo", "set up this project" or asks for the Project instructions again.

## Inputs
- `AGENTS.md`, `METHOD.md` and `.kit-lock` of this repo
- The kit's starting files for the Project instructions and the repo map, in the `_claude-project/` and `_meta/` folders
- The repo's own folders, read with `ls` or `git ls-files`, never loaded whole

## Steps
1. **State.** Run `python -I _tools/brief.py .` and count the `[[PENDING` lines in `AGENTS.md`. List the repo's top-level folders that are not part of the kit (the kit files are in `.kit-lock`).
2. **Interview, once.** Ask the owner in one message, with a proposed answer for each where the repo shows one (use a multiple-choice tool if the agent has it):
   1. Who owns it (name, role, city), and what is the project, in one or two sentences?
   2. Which of the owner's goals does it serve? If they keep a TELOS you can read, offer its G list; otherwise ask.
   3. Working language of the files, and language for chat?
   4. What do the project's own folders hold (propose from step 1)? Does it have a pipeline that deserves `stages/`?
   5. Which actions here are one-way doors (deploy, migration, sending to a client, money)?
   6. Name of the Claude Project on claude.ai, and any rule specific to this project.
   Unanswered items stay `[[PENDING: ...]]`; never invent them.
3. **Fill `AGENTS.md`.** Replace each `[[PENDING` with the answer; add one folder-map row per project folder. Keep the `## Kit` section as it is. Remove the "First session" line only when no `[[PENDING` is left.
   Fill `_meta/projects.md` (reporting is a tree: personal OS → client OS → project). Ask which repo this one reports to: a client's project reports to that client's OS, never to the owner's personal OS; a client OS and the owner's own projects report to the personal OS; the personal OS writes `none`. Write it in the "Reports to:" line. If this repo has projects below it (a personal OS or a client OS), list only those direct ones with the person responsible for each. If it reports up, say in `inbox/categories.md` that its inbox is reviewed in that repo's review, and give the owner the row to add to that repo's table.
   Weekly report: tell the owner the one GitHub switch and the optional variables in `reports/README.md` ("Set up"), and offer to run the workflow once to see the first report.
   Fill `inbox/categories.md` too: one area per project folder or line of work, the goal each serves, where it is handled, and the weekly review day and time the owner wants.
4. **Draw the map.** Edit the Mermaid block in `_meta/repo-map.md` so it shows this repo: the project folders and how work moves through them (stages, or code → tests → deploy), next to the kit parts. It is the map's only home: plain text, rendered by GitHub, readable by any model.
   - If the agent has a diagram skill (in Claude: **archify**), render that block as a native `workflow` (or `architecture` for a code repo), export a static SVG to `_meta/repo-map.svg`, and add an image line pointing to `repo-map.svg` under the Mermaid block. Its working folder `.archify/` stays out of git (`.gitignore`). Redraw the SVG whenever the block changes.
   - Without one, the Mermaid block is enough.
5. **Project instructions.** Fill `_claude-project/INSTRUCTIONS.md` (project name, repo, language, the one-way doors from step 2). Then show the owner the block inside its code fence, ready to paste into the Project instructions on claude.ai, and remind them to connect the repo to the Project.
6. **Prove.** `python -I _tools/verify.py` passes and `python -I _tools/brief.py .` no longer says `Setup pending`. After the push, the PR shows the CI mark (✓); a ✗ means not done.
7. **Record.** Add `- YYYY-MM-DD [<repo tag>] Project set up with base-kit-os (version N) — serves <G>` to `memory/decisions.md`, commit on a branch and open a PR. Merging is the owner's call.

## Output
Filled `AGENTS.md`, `_meta/repo-map.md` (plus `repo-map.svg` when a diagram skill ran), filled `_claude-project/INSTRUCTIONS.md`, the paste-ready block in the reply, one decision line and a PR.

## Common mistakes
- Asking the six questions one at a time, or guessing the answers instead of marking them `[[PENDING`.
- Putting the method in the Project instructions. They only point to the repo; the method is `METHOD.md`.
- Editing kit files (listed in `.kit-lock`) while setting up. Only `AGENTS.md`, `_meta/`, `_claude-project/`, `memory/` and `skills/README.md` belong to the project.
- Drawing the map only as an image. The Mermaid block is the source; the SVG is a view of it.
