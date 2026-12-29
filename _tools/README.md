# _tools/ — Scripts

Optional, standard-library Python 3. Run from the repo root (Windows: `py` instead of `python`). An agent without a shell can skip them.
The scripts in the first table travel with base-kit-os (`kit/manifest.txt`) to every project repo and are refreshed from it; do not edit them in a project.

## In every repo (kit)

| Script | What it does | Command |
|---|---|---|
| `verify.py` | Runs every check and test of the repo in one command: `checks.py`, `links.py`, each `test_*.py` and `_guardrails/test_guard.py`. The same command CI runs on every pull request (`.github/workflows/base-checks.yml`). Exit 1 if any fails. | `python -I _tools/verify.py` |
| `brief.py` | One screen to start work: open problems, the workspace's last decisions and the last three method (`[base]`) decisions, learnings and each stage's status from disk (latest output, `check.md` verdict). Stores nothing; reads existing files. | `python -I _tools/brief.py <workspace>` (`.` in a repo without workspaces) |
| `test_brief.py` | Proves brief shows its workspace, hides others and reads stage status | `python -I _tools/test_brief.py` |
| `checks.py` | Generic deterministic checks: `[[PENDING]]` marker, file and output names, `check.md` format and builder ≠ checker, lean skills, `problems/` format, inbox lines, weekly reports still in draft (`REPORT`), the reporting tree in `_meta/projects.md` (`TREE`), `memory/` entry format and size, and the repo's regex rules in `_meta/checks.txt` (check `REPO-RULE`). Also runs `checks_local.py` if the repo has one. Exit 1 if any fails. | `python -I _tools/checks.py` |
| `test_checks.py` | Proves each generic check catches its error and lets the correct case pass | `python -I _tools/test_checks.py` |
| `links.py` | Lists every relative markdown link, `@` import and backticked input path (under an `Inputs` heading) that does not resolve. Exit 1 if any. | `python -I _tools/links.py` |
| `tree.py` | The one reader of `_meta/projects.md` (the reporting tree): "Reports to:", the repos below, their `Status` and Client OS rows. Used by `checks.py` (check `TREE`), `report.py`, `cascade.py` and `review_inputs.py`; as a command it prints this repo's place | `python -I _tools/tree.py` |
| `cascade.py` | "Update the kit in all my projects" by code: walks the tree level by level through GitHub, skips inactive repos with what is below them, and prints one table (under, status, kit version, action); flags a wrong "Reports to:", a default branch that is not main or a repo it cannot reach. `--dispatch` starts `kit-update` where a repo is behind. Needs `gh` | `python -I _tools/cascade.py [--dispatch]` |
| `test_cascade.py` | Proves the walk, the inactive skip, the flags and that nothing starts without `--dispatch` | `python -I _tools/test_cascade.py` |
| `review_inputs.py` | Gathers the weekly review's inputs (`skills/weekly-review.md`, step 1) for this repo and each active repo below: kit version, this week's report and its pull request, inbox lines, inbox pull requests and orphan `inbox-YYYY-Www` branches, inactive repos and `_candidates/`. One markdown page; changes nothing. Needs `gh` | `python -I _tools/review_inputs.py [--today YYYY-MM-DD]` |
| `test_review_inputs.py` | Proves it reads only active repos below, finds the report in its pull request and names what it cannot reach | `python -I _tools/test_review_inputs.py` |
| `ask.py` | Turns a request in plain words (English or Spanish) into the workflow to follow: its skill, first calls, one-way doors and when it is done. Kit routes plus this repo's `_meta/tasks.md` rows; a tie or no match is listed, never guessed. `--json` for other tools; in base-kit-os also `kit.py ask` | `python -I _tools/ask.py "<request>"` |
| `test_ask.py` | Proves Spanish and English requests reach the same workflow, every kit menu task is routed, project tasks are read, and ties are not guessed | `python -I _tools/test_ask.py` |
| `tasks.py` | The owner's task list as GitHub issues (`skills/tasks-in-github.md`): lists, creates, schedules, closes, asks the owner and reads the answer, and moves inbox lines to tasks (shows the plan first; `--yes` does it). Refuses a task with no explanation. Needs `gh` | `python -I _tools/tasks.py list` |
| `test_tasks.py` | Proves the card is written and read, one line changes without touching the rest, a cut move repeats nothing, and a review needs proof | `python -I _tools/test_tasks.py` |
| `setup.py` | Fills `AGENTS.md`, `_meta/project.md`, `_claude-project/INSTRUCTIONS.md` and the "Reports to:" line from the owner's setup answers in `_meta/setup.md` (`skills/project-setup.md`): checks them first (level, reports_to, repo, folder rows), replaces only `[[PENDING` placeholders, never written text; twice changes nothing | `python -I _tools/setup.py [--check] [--dry-run]` |
| `test_setup.py` | Proves it fills the kit's starting files, keeps unanswered items pending, never overwrites and rejects invalid answers (runs in base-kit-os; skipped in a project) | `python -I _tools/test_setup.py` |
| `report.py` | Writes this week's `reports/YYYY-Www.md` for the repo it reports to (`_meta/projects.md`; a client OS also gets a projects summary to fill): work merged, problems, new decisions and learnings, inbox, kit version, and 2–4 questions for the responsible person. Never overwrites. Run weekly by `.github/workflows/weekly-report.yml`; see `reports/README.md` | `python -I _tools/report.py [--print]` |
| `test_report.py` | Proves report reads the week from git, asks from the facts and never overwrites | `python -I _tools/test_report.py` |
| `report_view.py` | Builds one HTML panel (`reports/panel.html`, not committed) with every repo's latest report and inbox: tabs Reports and Inbox, a box per question, Approve and Copy answers; `--lang es` for Spanish and `--notes` for a written summary per repo. Opens in any browser; as a Claude Artifact with `db` it keeps answers and approvals (`reports/README.md`, "Panel") | `python -I _tools/report_view.py . ../project=PR_URL --lang es --notes notes.json` |
| `test_report_view.py` | Proves the panel reads reports and inboxes, links pull requests and escapes values | `python -I _tools/test_report_view.py` |
| `recall.py` | Searches every `.md` (skips `_archive/` unless `--all`) and prints the lines around the best matches, each with its file head. Ignores accents. Use it before reading files. | `python -I _tools/recall.py <words>` |
| `test_recall.py` | Proves recall returns fragments, folds accents and skips the archive | `python -I _tools/test_recall.py` |

**Adding a check in a project:** if a regex is enough, add a line to `_meta/checks.txt`. If it needs code, create `_tools/checks_local.py` with a `register(checks_module)` function that returns `{id: function}`, plus a `test_checks_local.py`. Both belong to the project; the kit never overwrites them. A check every repo needs goes to `checks.py` in base-kit-os.

## Only in base-kit-os

| Script | What it does | Command |
|---|---|---|
| `kit.py` | Installs or refreshes the kit in a project repo; never deletes, never overwrites a file edited in the project. See `kit/README.md`. `ask` runs `ask.py` here | `python -I _tools/kit.py install\|update <project-folder> [--dry-run]` or `kit.py ask "<request>"` |
| `test_kit.py` | Proves install, update, conflicts, license files and the installed repo passing its own checks | `python -I _tools/test_kit.py` |

## Sources
`checks.py`, `brief.py`, `ask.py`, `setup.py`, `report.py`, `tree.py`, `cascade.py`, `review_inputs.py`, `tasks.py`, `verify.py` and `kit.py` are original to base-kit-os. Source of `links.py`: icm-architect by Jake Van Clief, MIT license (`LICENSE-icm-architect`), copied unchanged from https://github.com/RinDig/icm-architect. Source of `recall.py`: mote by Sahil Lavingia, MIT license (`LICENSE-mote`), https://github.com/slavingia/mote — rewritten in pure Python (no grep, runs on Windows), with accent folding. Source of the idea behind `brief.py`: claude-mem by Alex Newman (Apache-2.0), https://github.com/thedotmack/claude-mem — only the idea (index first, details on demand); no code copied. Full credits in `NOTICE`.

Note on `links.py`: it checks input lists under an English `Inputs` heading; stage contracts list inputs in tables, so for those it only checks regular links.
