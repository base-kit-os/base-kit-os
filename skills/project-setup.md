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
   0. **Where does this repo sit in the reporting tree** (project → its OS → personal OS; `reports/README.md`, "Levels")? One of: the owner's **personal OS** (top, reports to none); a **business OS** (one per business, a client's or the owner's own; the tree calls it client OS; reports to the personal OS); a **project** of the owner's own (reports to the personal OS); a **client's project** (reports to that client's OS, never to the personal OS). For the last two kinds, which repo is its OS? Propose it from the name first (`reports/README.md`, "Names": `<prefix>-<x>` reports to `<prefix>-os`; a `-os` repo is an OS and reports to the personal OS), then from the repo's owner (a repo under a client's GitHub account is likely that client's). If the name breaks the convention, offer a name that follows it; renaming is the owner's call.
   1. Who owns it (name, role, city), and what is the project, in one or two sentences?
   2. Which of the owner's goals does it serve? If they keep a TELOS you can read, offer its G list; otherwise ask.
   3. Working language of the files, and language for chat? Which goals file (a TELOS) should chat sessions prioritize with, if any?
   4. What do the project's own folders hold (propose from step 1)? Does it have a pipeline that deserves `stages/`?
   5. Which actions here are one-way doors (deploy, migration, sending to a client, money)?
   6. Name of the Claude Project on claude.ai, and any rule specific to this project (rules for chat sessions only go, with a name, under "Own rules" in `_meta/project.md`).
   Write the answers in `_meta/setup.md`, one `key: value` per line (its header names the keys). Unanswered items stay empty there and `[[PENDING: ...]]` in the files; never invent them.
3. **Fill `AGENTS.md`, by script.** Run `python -I _tools/setup.py --dry-run`, then `python -I _tools/setup.py`: it checks the answers and writes them into `AGENTS.md` (folder rows, rules, one-way doors), `_meta/project.md` (chat language, goals file), `_claude-project/INSTRUCTIONS.md` and the "Reports to:" line, never over text already written, and drops the "First session" line when nothing is pending. If it says an answer is invalid, fix `_meta/setup.md`, not the files. Edit by hand only what the script does not cover.
   **Place it in the tree** (answer 0). In `_meta/projects.md` (the script already wrote "Reports to:") replace the explanation above the table with one sentence on this repo's level. Then by level:
   - **Project or client's project:** leave the table empty. In `inbox/categories.md`, the review line says its inbox is reviewed in the review of the repo it reports to, with that review's day and time. **Register it above:** in the repo it reports to, add its row to `_meta/projects.md` (`Status`: `active`) (and the repo to that OS's `AGENTS.md` row for `_meta/projects.md`, if it names its projects), on a branch with its own pull request. If the client has no OS yet, do not point the project at the personal OS for now: stop and propose setting up the client OS first (this skill, level "client OS"), and leave "Reports to:" `[[PENDING: the client's OS]]`.
   - **Client OS:** reports to the personal OS; its table lists only that client's projects (move them out of the personal OS's table, if they were there, in the same round of pull requests). Its weekly review must run **before** the personal OS's (an earlier hour on the same day, or the day before), so its projects summary is ready: write that in `inbox/categories.md` and, where the owner runs reviews as scheduled tasks, offer to create one for it. Register it above as one row, "Client OS: <client>", with "Inbox reviewed here: no (its own review)".
   - **Business OS (client OS), its goals:** if the repo has no `TELOS.md`, copy `_templates/business-telos.md` there and fill it with the owner (mission and vision first), name it under "Prioritize with" in `_meta/project.md`, and add `Purpose required from: <today>` there.
   - **Personal OS:** `Reports to: none`; its table lists the owner's own projects and one row per client OS, never a client's projects.
   Weekly report: tell the owner the one GitHub switch and the optional variables in `reports/README.md` ("Set up"), and offer to run the workflow once to see the first report.
   Fill `inbox/categories.md` too: one area per project folder or line of work, the goal each serves, where it is handled, and the weekly review day and time the owner wants.
4. **Draw the map.** Edit the Mermaid block in `_meta/repo-map.md` so it shows this repo: the project folders and how work moves through them (stages, or code → tests → deploy), next to the kit parts. It is the map's only home: plain text, rendered by GitHub, readable by any model.
   - If the agent has a diagram skill (in Claude: **archify**), render that block as a native `workflow` (or `architecture` for a code repo), export a static SVG to `_meta/repo-map.svg`, and add an image line pointing to `repo-map.svg` under the Mermaid block. Its working folder `.archify/` stays out of git (`.gitignore`). Redraw the SVG whenever the block changes.
   - Without one, the Mermaid block is enough.
5. **Project instructions.** `setup.py` filled `_claude-project/INSTRUCTIONS.md` in step 3: three lines, the repo name and "read and follow INSTRUCTIONS.md". Show the owner the block inside its code fence, ready to paste into the Project instructions on claude.ai, and remind them to connect the repo to the Project. The rules themselves live in the repo: the kit's in `INSTRUCTIONS.md`, this repo's in `_meta/project.md` and `AGENTS.md`.
6. **Prove.** `python -I _tools/verify.py` passes (its check `TREE` validates `_meta/projects.md`; in an OS, `python -I _tools/cascade.py` also confirms each repo below names this one in "Reports to:") and `python -I _tools/brief.py .` no longer says `Setup pending`. After the push, the PR shows the CI mark (✓); a ✗ means not done.
7. **Record.** Add `- YYYY-MM-DD [<repo tag>] Project set up with base-kit-os (version N) — serves <G>` to `memory/decisions.md`, commit on a branch and open a PR. Merging is the owner's call.

## Output
`_meta/setup.md` with the answers, filled `AGENTS.md`, `_meta/repo-map.md` (plus `repo-map.svg` when a diagram skill ran), filled `_meta/project.md` and `_claude-project/INSTRUCTIONS.md`, the paste-ready block in the reply, one decision line and a PR.

## Common mistakes
- Asking the questions one at a time, or guessing the answers instead of marking them `[[PENDING`.
- Pointing a client's project at the personal OS because the client OS does not exist yet: set the client OS up first.
- Filling "Reports to:" here but not adding the row in the repo above: its review would never see this repo.
- Putting rules in the Project instructions. They only name the repo and point to `INSTRUCTIONS.md`; the kit's rules are there, this repo's in `_meta/project.md` and `AGENTS.md`.
- Editing kit files (listed in `.kit-lock`) while setting up. Only `AGENTS.md`, `_meta/`, `_claude-project/`, `memory/` and `skills/README.md` belong to the project.
- Drawing the map only as an image. The Mermaid block is the source; the SVG is a view of it.
