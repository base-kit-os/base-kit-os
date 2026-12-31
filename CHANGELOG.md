# Changelog

What changed in each kit version (`version:` in `kit/manifest.txt`). Projects receive these through `kit-update.yml` or `kit.py update`.

## Version 26 — 2026-12-31
- **One entry for several projects, optional** (`skills/one-entry.md`, new): the owner asks for everything in the OS; the area of the task decides which project does it (`_meta/routing.md`, which each OS writes), every request is a task of the OS, and the project closes it or asks from its own repo. A yes does not travel between projects, and the rules live in each repo because a message between projects can be blocked.
- `ask.py` gets the route "One entry for my projects"; `skills/tasks-in-github.md` points to it.
- Existing projects: nothing changes until the owner of an OS asks for it; then follow "Set it up" in the skill. It needs tasks as GitHub issues (version 25).

## Version 25 — 2026-12-29
- **Tasks as GitHub issues, optional** (`skills/tasks-in-github.md`, `_tools/tasks.py`, new): one issue per task in the repo it belongs to, with labels for area and stage and an explanation (what it is, why it matters, how it is today, done when, links) that `tasks.py add` requires. The inbox stays as the way in: a line leaves it when its issue exists.
- `tasks.py` lists, creates, schedules, closes, asks the owner (`wait`) and reads the answer (`resume`), and moves the inbox with a plan the owner sees first (`from-inbox`). Cards in English or Spanish. `test_tasks.py` proves it with GitHub simulated.
- `ask.py` and the task menu get "Open tasks"; `skills/weekly-review.md` names the issue as a destination.
- Existing projects: nothing changes until the owner asks to keep tasks this way; then follow "Set up a repo" in the skill. Only in private repos. A repo that already had its own copy of these files sees them as a conflict: compare them and keep the kit's.

## Version 24 — 2026-12-29
- Fix: `kit-update.yml` failed with `stale info` whenever its pull request for the same kit version was still open from an earlier run (for example, one by hand in the morning and the scheduled one in the afternoon). It now refreshes that branch, pushes nothing if the update is already there, and leaves the branch alone if its last commit is not the workflow's own. `test_kit.py` runs that step against a local remote.
- `kit-update.yml` says what to do when a kit version changes files in `.github/workflows/`, which GitHub does not let the workflow push.
- Existing projects, once: this version changes a workflow file, so the Monday run cannot deliver it. Tell your agent "update the kit" (in an OS, "update the kit in all my projects").

## Version 23 — 2026-12-22
- **Two kinds of OS, personal and business** (`_meta/projects.md` seed, `reports/README.md`): a personal OS follows a person's goals; a business OS (what the tree calls client OS) runs one business, with a mission kept by routines and processes and a vision reached with projects.
- `_templates/business-telos.md` (new): the `TELOS.md` of a business OS: mission, vision, goals, balanced scorecard, SWOT, risks and projects, each with an id. `skills/project-setup.md` copies it when setting one up.
- **Every task has a purpose** (`INSTRUCTIONS.md`, `METHOD.md`, `inbox/README.md`): whatever creates a task names the id it serves, written `→ O1` before the source in the inbox, or `→ ?` until the weekly review settles it (`skills/weekly-review.md`).
- Check `PURPOSE` in `checks.py`: off until `_meta/project.md` says `Purpose required from: YYYY-MM-DD`, so no existing inbox breaks.
- Existing projects, once: in a business OS, complete `TELOS.md` with the parts of the template it lacks; in any repo that wants the rule enforced, add the `Purpose required from:` line.

## Version 22 — 2026-12-21
- **Names say where a repo reports** (`reports/README.md`, "Names"): an OS ends in `-os`; a project starts with its OS's prefix (`acme-shop` → `acme-os`); the personal OS gathers every `-os` repo, and when it uses a prefix (`me-os`) the owner's own projects carry it too. The Claude Project on a repo carries the repo's name. `_meta/projects.md` is still the source the scripts read; a repo that cannot follow the convention stays as an exception the owner decides.
- `tree.py`: `naming_note()`. `cascade.py` adds a note (not an error) to every repo whose name breaks the convention. `skills/project-setup.md` proposes the OS from the name first.
- Existing projects: nothing by hand. Renaming a repo to follow the convention is the owner's call.

## Version 21 — 2026-12-21
- **One set of chat rules for every project.** `INSTRUCTIONS.md` (new, owned: "update the kit" refreshes it) holds the rules every chat session follows, which each project used to repeat as numbered rules in its Project instructions: read `AGENTS.md`, `METHOD.md` and `_meta/project.md`; chat language; priorities from a goals file; the repo as source of truth (fresh clone, complete content with path, `memory/decisions.md`); one-way doors; red CI is not done; ideas to the inbox without asking; "actualiza el kit", "menú" and `ask.py`. A new rule is written once here and reaches every project.
- `_meta/project.md` (new seed, the project owns it, "update the kit" never touches it): what is particular to the repo for chat sessions: chat language, the goals file to prioritize with, and its own rules, each with a name instead of a number. Files language, one-way doors and project rules stay in `AGENTS.md`, their one home.
- The Project instructions template (`_claude-project/INSTRUCTIONS.md`) is now three lines, the same in every project except the repo name: which repo to clone and "Before answering, read and follow INSTRUCTIONS.md at the root of the repo".
- `setup.py` writes `chat_language` and the new `prioritize_with` answer into `_meta/project.md`; files language and one-way doors only into `AGENTS.md`. `AGENTS.md` template: rows for `INSTRUCTIONS.md` and `_meta/project.md`; the chat language points to `_meta/project.md`.
- Existing projects, once: (1) fill `_meta/project.md` from the old Project instructions: chat language, goals file, and each rule that is neither in `INSTRUCTIONS.md` nor in `AGENTS.md`, with a name; (2) replace the block in `_claude-project/INSTRUCTIONS.md` with the three-line block of the template; (3) paste that block into the Project instructions on claude.ai. The numbered rules 1–10 are now in `INSTRUCTIONS.md`.

## Version 20 — 2026-12-21
- Inbox capture **without asking**: every idea, task or follow-up that the owner or an agent mentions and that is not done in the current task is recorded in `inbox/inbox.md` with no "Add to the inbox?" question, on a branch with its pull request, and the reply lists the lines and gives the link. What an agent proposes is recorded, not executed: only the owner turns a line into work, in the weekly review. `METHOD.md` step 7 and `inbox/README.md` ("Capturing") say so.
- Inbox lines name their **source**: `— <owner's name>`, `— agent: <name>` or `— weekly review YYYY-Www` (`inbox/README.md`, "Format"). The `INBOX` check does not require it yet, so older lines still pass.
- The Project instructions template (`_claude-project/INSTRUCTIONS.md`) gets rule 10 with the same rule. It is a seed: existing projects add it to their own file and paste it into their Claude Project.
- Existing projects: add rule 10 to `_claude-project/INSTRUCTIONS.md` and to the Project instructions on claude.ai.

## Version 19 — 2026-12-20
- Installer skill (`skill/base-kit-os/SKILL.md`), for a brand-new repo: the owner is asked to create it with **Add a README** ticked, so `main` exists from the start. A new step 2, before the working branch, checks that the target has commits; if it has none, with the owner's okay it creates `main` with an empty first commit (or asks the owner to add a README on GitHub when the session may push only its own branch), and checks that `main` is the default branch. Without it, the agent's own branch became the default of an empty repo and the pull request had no `main` to target. Later steps are renumbered (Branch is now 3, Register 9).
- `_tools/ask.py`, route "install the kit": a first call checks whether the target has `main`, and creating it in an empty repo is listed as a one-way door that needs the owner's okay.
- Existing projects: nothing by hand.

## Version 18 — 2026-12-19
- Setup answers go to a file and a script fills the files: `_meta/setup.md` (new seed, the project owns it) holds the owner's answers to the setup interview, one `key: value` per line; `_tools/setup.py` (new) checks them (level, reports_to consistent with the level, owner/repo names, folder rows) and writes them into `AGENTS.md`, `_claude-project/INSTRUCTIONS.md` and the "Reports to:" line of `_meta/projects.md`. It only replaces `[[PENDING` placeholders, never written text, so running it twice changes nothing; unanswered items stay pending. `skills/project-setup.md` steps 2, 3 and 5 use it. Proved by `_tools/test_setup.py` against the kit's own starting files.
- Guardrail 6, one-way doors in connectors: `_guardrails/guard.py` makes Claude Code ask the owner before any connector (MCP) tool that sends, publishes, deletes, changes ads or budgets, schedules, or places orders or alerts (Gmail send, Shopify theme publish or mutation, Meta Ads create or activate, Klaviyo send, broker alerts, Drive trash...). It asks, it does not forbid: the owner says yes or no each time, as `METHOD.md` asks. Reads, drafts and the agent's own servers (memory, thread messages, sessions) pass. It lives in the hook rather than in `.claude/settings.json` because the hook is refreshed in every project with the kit and matches connector names however each tool prefixes them. `test_guard.py`: 28 cases.
- Existing projects: nothing by hand. Already set up, `setup.py` finds nothing to fill.

## Version 17 — 2026-12-19
- `_tools/ask.py` (new): the agent passes the owner's request in plain words and gets back, the same for every model, the workflow to follow: the skill to read, the first calls, the one-way doors and when it is done. The same idea as an MCP's entry tool, with no server: routes are data in the script (every kit task, plus "update the kit in all my projects", "add a project" and "install the kit") and each repo's own rows in `_meta/tasks.md` (a project row with a kit task's label replaces it). Words in English or Spanish, accents and case ignored; a tie or no match lists the options instead of guessing. `--json` gives the same answer to other tools. In base-kit-os, `python -I _tools/kit.py ask "<request>"` runs it.
- `METHOD.md`: for any request that is not a stage task, run `ask.py` first. `skills/task-menu.md`: a typed request goes through `ask.py` before the menu.
- Existing projects: nothing by hand.

## Version 16 — 2026-12-19
- More of the tree is checked and walked by code, so every model gets the same answer:
- `_tools/tree.py` (new): the one reader of `_meta/projects.md` ("Reports to:", rows, `Status`, Client OS rows). `report.py` now uses it.
- Check `TREE` in `checks.py` (runs in `verify.py` and CI): one "Reports to:" line (an old "Main repo:" fails), a header and the same number of cells per row, no repo twice or equal to the repo above, `Status` only `active` or `inactive`, Client OS rows only in the personal OS, and no client's project in the personal OS (a row from the same GitHub account as a Client OS row, other than this repo's own account).
- `_tools/cascade.py` (new): "update the kit in all my projects" walks the tree through GitHub, level by level, skipping inactive repos and what is below them, and prints one table. It flags a project whose "Reports to:" does not name its OS, a default branch that is not `main` while a `main` exists (scheduled workflows would run the old branch), and repos it cannot reach. `--dispatch` starts `kit-update` in each active repo behind. `skills/kit-update.md` starts the cascade with it.
- `_tools/review_inputs.py` (new): step 1 of the weekly review as one page: per active repo below, kit version, this week's report (status, pull request, comments, a client OS's pending summary), inbox lines, inbox pull requests and `inbox-YYYY-Www` branches with no pull request; plus inactive repos and `_candidates/`. `skills/weekly-review.md` starts with it.
- Both scripts need the GitHub CLI (`gh`) signed in; without it, the skills still work by hand.
- Existing projects: nothing by hand. If `TREE` fails after the update, fix `_meta/projects.md` as its message says.

## Version 15 — 2026-12-19
- Linked projects can be **active or inactive**: `_meta/projects.md` gets a `Status` column (`active` / `inactive`; a row with no status counts as active). An inactive repo stays listed but is skipped by "update the kit in all my projects" (with everything below it), by the weekly review (inbox, report, kit version, priorities) and by the projects summary in `report.py`, so a cascade only touches the projects in use. Mark it `active` again and the next update brings it current.
- `skills/kit-update.md`: the level check adds the `Status` column to an OS's table that lacks it (every row `active`) and asks the owner which are inactive; the cascade reports skipped repos as "skipped (inactive)".
- Existing OS repos: nothing by hand; the kit update adds the column. Mark inactive projects there.

## Version 14 — 2026-12-19
- Setting up and updating a repo now follow the reporting tree (project → its OS → personal OS) from the start.
- `skills/project-setup.md`: a first question places the repo in the tree (personal OS, client OS, own project or client's project, and which repo it reports to). Then, by level: a project leaves its table empty and is **registered in the repo above** with its own pull request; a client's project never points at the personal OS (if the client has no OS yet, set that up first); a client OS lists only its client's projects, gets a weekly review that runs before the personal OS's (and the offer of a scheduled task for it), and appears in the personal OS as one row "Client OS: <client>".
- Installer skill (`skill/base-kit-os/SKILL.md`): asks where the repo sits before installing, and registers it the same way.
- `skills/kit-update.md`: a **level check** in every update (an old "Main repo:" line is renamed to "Reports to:" in the same pull request; a project in the wrong place is listed as an owner's step, never moved silently). "In all my projects" goes level by level: from the personal OS it reaches each client OS and, through it, that client's projects; from a client OS, only its projects. From a project, only that project.
- Project instructions template: rule 8 names "actualiza el kit en todos mis proyectos" for an OS. Existing projects: nothing by hand beyond updating the Project instructions on claude.ai if you keep them.

## Version 13 — 2026-12-19
- Reporting is now a tree of three levels: **project → its OS → the owner's personal OS**. A client's projects report to that client's OS, never to the personal OS, and each client OS sends the personal OS one summary a week. So people or agents working on a client's projects only need that client's OS, and the personal OS's review reads one summary per client instead of every project.
- `_meta/projects.md` (seed): the "Main repo:" line becomes "Reports to:" (`none` in the personal OS). Each OS lists only the repos directly below it: the personal OS lists the owner's own projects and the OS of each client; a client OS lists its projects. Scripts and skills still read an old "Main repo:" line.
- `report.py`: a repo that reports up and lists projects below it (a client OS) gets a `## Projects summary` section with a placeholder. Its own weekly review fills it with 3 to 5 lines for all its projects (no per-project detail). The `REPORT` check fails on a final report that still holds the placeholder. Questions now say "the OS" instead of "the main repo"; `report_view.py` translates both.
- `skills/weekly-review.md`: covers only the repos directly below; reads a client OS's summary, never its projects; in a client OS, a new step 6 writes the projects summary; priorities flow down one level at a time.
- `skills/kit-update.md`: "update the kit in all my projects" cascades: each client OS in the table runs it for its own projects.
- `skills/project-setup.md`, the installer skill, `skills/extract-practices.md`, `reports/README.md` (new "Levels" section), `inbox/categories.md` (seed) and `AGENTS.md` (seed) follow.
- **Existing projects, by hand:** in `_meta/projects.md`, rename "Main repo:" to "Reports to:" (the personal OS writes `none`). Move each client's projects out of the personal OS's table into that client's OS, point their "Reports to:" line there, and give the client OS's review an earlier day or hour than the personal OS's in `inbox/categories.md`.

## Version 12 — 2026-12-17
- New skill `skills/task-menu.md`: say "menu" (or "menú") and the agent shows the owner's frequent tasks as options to tap (a choice tool where the agent has one, like the tappable options in the Claude app; a numbered list otherwise), first the group, then the task, and runs the one picked as if it had been typed. One-way doors still wait for the owner's yes.
- The kit's own tasks come built in and update with the kit: where are we, prove it, capture an idea, review my work, weekly review, answer the report, extract practices, update the kit, use it like a user, check against ISA, walk test, set up this repo.
- New seed `_meta/tasks.md`: each repo lists its own tasks there (group, label, what to do). When the owner types a task by hand that will come back, the agent offers the row, added with a pull request.
- `METHOD.md` and the Project instructions template name the phrase. Existing projects get the skill, the index row and an empty `_meta/tasks.md` with the update; add line 9 of `_claude-project/INSTRUCTIONS.md` to your Claude Project instructions if you keep them.

## Version 11 — 2026-12-17
- New skill `skills/extract-practices.md`: reads a project's past work (its chats, threads and memory where the tool keeps them, plus `memory/` and merged pull requests) and proposes what was repeated twice or more, or worked once with a real result, as a **skill** (fixed steps an agent runs) or a **method** (a way of working or a decision rule). Each item has its steps, times used, the owner's corrections and the goal it serves; what already exists or is on the owner's "will not do" list is dropped, and improvements to existing files are listed apart. It delivers `_candidates/<project>.md` in the owner's main repo as a pull request, never merged. Ask "extract practices" (or "extrae flujos y metodologías").
- The weekly report's `Suggested from the project's chats:` line is now filled by running that skill over the week: the line gets one phrase per item and the candidates pull request link. The repeated-work question and the person's answer stay as they were.
- `skills/weekly-review.md` reads `_candidates/` with the answers and routes each candidate (write it, idea, or drop), removing the routed ones from the file. Nothing to do by hand in existing projects.

## Version 10 — 2026-12-17
- Weekly report: in a week with merged work, `report.py` also asks, last, which piece of work was done the same way as before, so repeated work is named while it is fresh. The limit goes from three questions to four, so this one never displaces another.
- Under that question the report leaves a line `Suggested from the project's chats:`. An agent with access to the project's past conversations fills it on request ("suggest repeated work for this week's report"); the script cannot read chats and a tool without chat history leaves it empty. The answer stays the responsible person's (`reports/README.md`, "Repeated work").
- `report_view.py` shows the question in Spanish with `--lang es` and the suggestion above the answer box.
- `skills/weekly-review.md`: the review notes those answers per repo and presents them as skill or script candidates, routed like inbox lines. Nothing to do by hand in existing projects.

## Version 9 — 2026-12-16
- Weekly reports start as `status: draft`; the owner reviews each one with its answers before it becomes `status: final`. New check `REPORT` in `checks.py` fails on a draft (and on a badly named report), so a draft report pull request shows ✗ until the owner approves it. `report.py`, `weekly-report.yml`, `reports/README.md` ("Draft and final") and `skills/weekly-review.md` follow. Reports written before version 9 have no status line and pass.
- New `_tools/report_view.py` (with `test_report_view.py`): one HTML panel with every repo's latest report and inbox (tabs Reports and Inbox), a box per question, Approve and Copy answers, in English or Spanish (`--lang`), with an optional summary per repo written by the agent from the report (`--notes`). Opens in any browser; published as a Claude Artifact with `db`, it keeps answers and approvals, and an agent copies them into the reports (`reports/README.md`, "Panel").

## Version 8 — 2026-12-16
- New skill `skills/kit-update.md`: say "update the kit" (or "actualiza el kit") and the agent brings in the latest base-kit-os now, instead of waiting for Monday: it runs `kit.py update` on a branch, settles or lists conflicts, does the changelog's manual steps, proves it with `verify.py` and opens one pull request explained in plain words. Without a shell it points to Actions › `kit-update` › Run workflow.
- In the owner's main repo, "update the kit in all my projects" does the same for every linked project in `_meta/projects.md`. The installer adds each new project to that table and writes its main repo.
- `METHOD.md` and the Project instructions template name the phrase, so every agent finds the skill. Nothing to do by hand in existing projects; add the phrase to your Claude Project instructions if you keep them.

## Version 7 — 2026-12-16
- Fix: `weekly-report.yml` leaves a week's report pull request alone while its branch exists, so a later run (scheduled or by hand) never overwrites the answers in it; it no longer force-pushes.

## Version 6 — 2026-12-16
- New: weekly project reports, so every project reports to the owner's main repo and the main repo sends priorities back. `reports/README.md` explains the cycle, the setup and how to operate it.
- New `_tools/report.py` (with `test_report.py`): writes `reports/YYYY-Www.md` from facts (work merged, problems opened, open and closed, new decisions and learnings, inbox, kit version) and ends with 2–3 questions for the responsible person, built from those facts. Never overwrites a report.
- New `.github/workflows/weekly-report.yml`: every Friday 22:00 UTC (or by hand) runs `report.py` and opens a pull request assigned to the responsible person, who answers in it. Optional variables `REPORT_ASSIGNEE` and `REPORT_TZ`. Needs the same Actions switch as `kit-update.yml`.
- `skills/weekly-review.md`: reads every repo's report and answers, presents a projects view (moved, blocked, learnings, asks), proposes learnings for the main repo's memory and sends each project its priorities as inbox lines.
- `skills/project-setup.md` and the seed `_meta/projects.md`: a `Responsible` column. Existing main repos: add the column by hand after this update.

## Version 5 — 2026-12-16
- `inbox/README.md` and `METHOD.md` (cycle step 7): capturing includes the pull request. On the owner's yes, the agent pushes the lines with a pull request in the same step (the task's, the week's `inbox-YYYY-Www`, or a new one) and gives its link, so no captured line waits on a branch nobody remembers.
- `skills/weekly-review.md`: step 1 starts from the open pull requests that change `inbox/` in every repo (plus any inbox branch without one), and the output names them to close or merge.

## Version 4 — 2026-12-16
- New seed `_meta/projects.md`: the owner's main repo (their hub) lists the linked projects; other repos name their main repo. One weekly review covers them all.
- `skills/weekly-review.md`: in the main repo it gathers every linked project's inbox, lists the repos behind on the kit and starts their kit update, and opens one pull request per repo with changes.
- `skills/project-setup.md` fills `_meta/projects.md`. Existing projects: fill it by hand after this update.

## Version 3 — 2026-12-16
- New: `inbox/` to capture ideas, tasks and follow-ups that come up and are not done right away. `inbox/README.md` (kit) holds the method: one-line format `- YYYY-MM-DD [area] (task|idea|follow-up) text`, search by area or type with grep or `recall.py`. Seeds the project owns: `inbox.md`, `someday.md` (ideas for later, reviewed with the owner's goals) and `categories.md` (the project's areas and its weekly review day).
- `METHOD.md`, cycle step 7: agents list what they noticed, classified, and ask the owner before adding it to the inbox. Never straight to `main`.
- New skill `skills/weekly-review.md`: route every inbox line to one destination, checked against the owner's goals, with one pull request a week.
- New check `INBOX` in `checks.py` (format and known area). `brief.py` shows how many inbox items wait and the oldest date.
- `skills/project-setup.md` fills `inbox/categories.md`. Existing projects: fill it by hand after this update.

## Version 2 — 2026-12-13
- New: `.github/workflows/kit-update.yml`. Every Monday, or by hand, it fetches base-kit-os, runs `kit.py update` and `verify.py`, and opens a pull request when something changed. It never merges. Needs "Allow GitHub Actions to create and approve pull requests" in the repo settings. Pin a version with the repository variable `BASE_KIT_REF`.
- `.kit-lock` no longer holds a date, so an update with no kit change leaves the project unchanged.
- Fix: `brief.py` warns "Setup pending" only for real `[[PENDING: …]]` gaps in the root `AGENTS.md`, not for rules that name the marker or for workspace files.
- Fix: `use-it-like-a-user.md`, `problems/README.md` and the stage template point to `METHOD.md` (not `AGENTS.md`) for the doors and hard rules.

## Version 1 — 2026-12-13
- First public version: `METHOD.md`, guardrails, `verify.py`, `brief.py`, `checks.py`, `links.py`, `recall.py`, CI (`base-checks.yml`), `memory/` and `problems/`, method skills, the guided first session (`skills/project-setup.md`), the installer as an Agent Skill, Apache-2.0 with `NOTICE`.
