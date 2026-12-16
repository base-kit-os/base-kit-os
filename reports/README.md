# reports/

The weekly report this repo sends to the owner's **main repo** (their hub), so progress, blockers and learnings from every project land in one place, and priorities flow back. One file per week: `YYYY-Www.md` (ISO week).

## The weekly cycle
| When | What happens | Who |
|---|---|---|
| Friday, end of day (the `cron` line in `.github/workflows/weekly-report.yml`) | `_tools/report.py` writes `reports/YYYY-Www.md` from facts: work merged, problems opened, still open and closed, new decisions and learnings, inbox, kit version. It ends with 2–3 questions built from those facts. The workflow opens a pull request "Weekly report YYYY-Www" assigned to the responsible person | automatic, no agent needed |
| Before the weekly review | The responsible person answers under each question: edit the file in the pull request, or reply in a comment. A line each | the person in the `Responsible` column of the main repo's `_meta/projects.md` |
| Before it is final | The owner reads the whole report with the answers and, when it is right, changes `status: draft` to `status: final` (or tells an agent to). Until then the `REPORT` check fails and the pull request shows ✗, so a draft never lands on `main` by mistake. Then the owner merges it | the owner |
| Weekly review (day in `inbox/categories.md`) | In the main repo, `skills/weekly-review.md` reads every linked project's report and answers, shows one view of progress, blockers and learnings, proposes which learnings go to the main repo's `memory/`, and sends each project its priorities for the week as lines in its `inbox/inbox.md` | an agent, with the owner's yes |

The main repo writes its own report too, so its review sees every repo the same way.

## Set up (once per repo)
1. Have kit version 6 or later (`.kit-lock`): it brings `report.py` and the workflow.
2. In GitHub: *Settings › Actions › General › Allow GitHub Actions to create and approve pull requests* (the same switch `kit-update.yml` needs).
3. Optional repository variables (*Settings › Secrets and variables › Actions › Variables*): `REPORT_ASSIGNEE` (GitHub login of the responsible person; default the repo owner) and `REPORT_TZ` (time zone for the date, such as `America/New_York`; default UTC).
4. In the main repo, give the project a row in `_meta/projects.md` with its responsible person.
5. Try it: *Actions › weekly-report › Run workflow*. A pull request appears within a minute.

## Operate
- **Run it now:** Actions › weekly-report › Run workflow, or `python -I _tools/report.py` on a branch (`--print` only shows it).
- **Change the day or hour:** edit the `cron` line (UTC) in the workflow. A kit update never overwrites an edited file; it reports it.
- **Pause it:** Actions › weekly-report › ⋯ › Disable workflow. Enable it the same way.
- **A report already exists for the week** (on `main` or in its open pull request): it is never overwritten, so answers are safe. To write it again, close the pull request and delete its branch, or delete the file on a branch.
- **Better questions:** they come from the facts. Keep `problems/` and `memory/` current and the report asks about what matters.

## Draft and final
Every report starts as `status: draft`. Only the owner makes it final, after reading it with the answers: an agent may change the line only on the owner's explicit yes for that report. A report can be corrected while it is a draft; once final and merged, a later fix goes in the next week's report.

## Rules
- The report holds facts and the responsible person's answers, never secrets or sensitive personal details.
- Answers are information for the owner's review, not decisions: decisions go to `memory/decisions.md` with the owner's yes.
- Merging a report pull request is the owner's call, like any merge.
