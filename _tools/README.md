# _tools/ — Scripts

Optional, standard-library Python 3. Run from the repo root (Windows: `py` instead of `python`). An agent without a shell can skip them.
The scripts in the first table travel with base-kit-os (`kit/manifest.txt`) to every project repo and are refreshed from it; do not edit them in a project.

## In every repo (kit)

| Script | What it does | Command |
|---|---|---|
| `verify.py` | Runs every check and test of the repo in one command: `checks.py`, `links.py`, each `test_*.py` and `_guardrails/test_guard.py`. The same command CI runs on every pull request (`.github/workflows/base-checks.yml`). Exit 1 if any fails. | `python -I _tools/verify.py` |
| `brief.py` | One screen to start work: open problems, the workspace's last decisions and the last three method (`[base]`) decisions, learnings and each stage's status from disk (latest output, `check.md` verdict). Stores nothing; reads existing files. | `python -I _tools/brief.py <workspace>` (`.` in a repo without workspaces) |
| `test_brief.py` | Proves brief shows its workspace, hides others and reads stage status | `python -I _tools/test_brief.py` |
| `checks.py` | Generic deterministic checks: `[[PENDING]]` marker, file and output names, `check.md` format and builder ≠ checker, lean skills, `problems/` format, inbox lines, weekly reports still in draft (`REPORT`), `memory/` entry format and size, and the repo's regex rules in `_meta/checks.txt` (check `REPO-RULE`). Also runs `checks_local.py` if the repo has one. Exit 1 if any fails. | `python -I _tools/checks.py` |
| `test_checks.py` | Proves each generic check catches its error and lets the correct case pass | `python -I _tools/test_checks.py` |
| `links.py` | Lists every relative markdown link, `@` import and backticked input path (under an `Inputs` heading) that does not resolve. Exit 1 if any. | `python -I _tools/links.py` |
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
| `kit.py` | Installs or refreshes the kit in a project repo; never deletes, never overwrites a file edited in the project. See `kit/README.md` | `python -I _tools/kit.py install\|update <project-folder> [--dry-run]` |
| `test_kit.py` | Proves install, update, conflicts, license files and the installed repo passing its own checks | `python -I _tools/test_kit.py` |

## Sources
`checks.py`, `brief.py`, `report.py`, `verify.py` and `kit.py` are original to base-kit-os. Source of `links.py`: icm-architect by Jake Van Clief, MIT license (`LICENSE-icm-architect`), copied unchanged from https://github.com/RinDig/icm-architect. Source of `recall.py`: mote by Sahil Lavingia, MIT license (`LICENSE-mote`), https://github.com/slavingia/mote — rewritten in pure Python (no grep, runs on Windows), with accent folding. Source of the idea behind `brief.py`: claude-mem by Alex Newman (Apache-2.0), https://github.com/thedotmack/claude-mem — only the idea (index first, details on demand); no code copied. Full credits in `NOTICE`.

Note on `links.py`: it checks input lists under an English `Inputs` heading; stage contracts list inputs in tables, so for those it only checks regular links.
