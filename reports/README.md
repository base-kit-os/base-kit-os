# reports/

The weekly report this repo sends to the repo it **reports to** (the "Reports to:" line in `_meta/projects.md`), so progress, blockers and learnings land one level up, and priorities flow back. One file per week: `YYYY-Www.md` (ISO week).

## Levels
Reporting is a tree, so nobody working on a repo needs access to the levels above it:

```
owner's personal OS          reports to none; reads its own projects' reports and one summary per client
├── own project              reports to the personal OS
└── client OS                reports to the personal OS with a projects summary only
    ├── client project       reports to the client OS, never to the personal OS
    └── client project
```

A client OS is a **business OS**: the OS of one business, with a mission, a vision and a scorecard (`_templates/business-telos.md`). A business of the owner's own can have one too. A personal OS follows a person's goals instead.

### Names
Names say where a repo reports, so a person or an agent knows it without opening `_meta/projects.md`:
- An OS ends in **`-os`**: `<prefix>-os` (for example `acme-os` for the client Acme, or `home-os` for an area of the owner's life).
- A project starts with its OS's prefix: `acme-shop` and `acme-ads` report to `acme-os`.
- The **personal OS** gathers every `-os` repo. Its own name is the owner's choice; when it uses a prefix (`me-os`), the owner's own projects carry it too (`me-blog` reports to `me-os`).
- The Claude Project (or any chat tool's project) on a repo carries the repo's name, so the name a person sees in the chat is the name in GitHub.
- A repo that cannot follow it stays as it is, as an exception the owner decides: `_meta/projects.md` is still what the scripts read. `cascade.py` notes every repo whose name breaks the convention, and `skills/project-setup.md` proposes the OS from the prefix.

A client OS's report has a `## Projects summary` section (`report.py` adds it when the repo reports up and lists projects below it). The client OS's own weekly review writes it, 3 to 5 lines for all its projects, before the personal OS's review; the report cannot be final while it still holds the placeholder (check `REPORT`).

## The weekly cycle
| When | What happens | Who |
|---|---|---|
| Friday, end of day (the `cron` line in `.github/workflows/weekly-report.yml`) | `_tools/report.py` writes `reports/YYYY-Www.md` from facts: work merged, problems opened, still open and closed, new decisions and learnings, inbox, kit version. It ends with 2–4 questions built from those facts. The workflow opens a pull request "Weekly report YYYY-Www" assigned to the responsible person | automatic, no agent needed |
| Before the weekly review | The responsible person answers under each question: edit the file in the pull request, or reply in a comment. A line each | the person in the `Responsible` column of the `_meta/projects.md` of the repo above |
| Before it is final | The owner reads the whole report with the answers and, when it is right, changes `status: draft` to `status: final` (or tells an agent to). Until then the `REPORT` check fails and the pull request shows ✗, so a draft never lands on `main` by mistake. Then the owner merges it | the owner |
| Weekly review (day in `inbox/categories.md`) | In each OS, `skills/weekly-review.md` reads the reports and answers of the repos directly below it, shows one view of progress, blockers and learnings, proposes which learnings go to its `memory/`, and sends each its priorities for the week as lines in its `inbox/inbox.md` | an agent, with the owner's yes |

Every OS writes its own report too. A client OS reviews before the personal OS (set its review day and hour earlier in `inbox/categories.md`), so its projects summary is ready when the personal OS reads it.

## Set up (once per repo)
1. Have kit version 6 or later (`.kit-lock`): it brings `report.py` and the workflow.
2. In GitHub: *Settings › Actions › General › Allow GitHub Actions to create and approve pull requests* (the same switch `kit-update.yml` needs).
3. Optional repository variables (*Settings › Secrets and variables › Actions › Variables*): `REPORT_ASSIGNEE` (GitHub login of the responsible person; default the repo owner) and `REPORT_TZ` (time zone for the date, such as `America/New_York`; default UTC).
4. In the repo it reports to, give it a row in `_meta/projects.md` with its responsible person (a client's project goes in the client OS, not in the personal OS).
5. Try it: *Actions › weekly-report › Run workflow*. A pull request appears within a minute.

## Operate
- **Run it now:** Actions › weekly-report › Run workflow, or `python -I _tools/report.py` on a branch (`--print` only shows it).
- **Change the day or hour:** edit the `cron` line (UTC) in the workflow. A kit update never overwrites an edited file; it reports it.
- **Pause it:** Actions › weekly-report › ⋯ › Disable workflow. Enable it the same way.
- **A report already exists for the week** (on `main` or in its open pull request): it is never overwritten, so answers are safe. To write it again, close the pull request and delete its branch, or delete the file on a branch.
- **Better questions:** they come from the facts. Keep `problems/` and `memory/` current and the report asks about what matters.
- **Repeated work:** in a week with merged work, the last question asks which work was done the same way as before, with an empty line above the answer: `Suggested from the project's chats:`. The script cannot read chats, so that line is filled by an agent that can: open a chat where the tool keeps this project's past conversations (for example, inside its project in the chat app) and ask "suggest repeated work for this week's report". The agent follows `skills/extract-practices.md` over this week only: it proposes each workflow as a skill or a method in the `_candidates/<project>.md` of the OS this repo reports to (its own pull request) and writes on that line one short phrase per item with that pull request's link, nothing else. The suggestion is the agent's; the answer stays the responsible person's. The weekly review lists the answers and the `_candidates/` items as skill, method or script candidates (`skills/README.md`: a skill is born from real use; done the same way twice, it becomes a script). A tool with no chat history leaves the line empty.

## Panel
`_tools/report_view.py` builds one page with every repo's report for the week (tab Reports) and every inbox (tab Inbox): status, what moved, blockers, a box under each question, **Approve report** and **Copy answers**. The repos stay the source of truth; the page is a view rebuilt each week.
- **Any browser, any tool:** from an OS, with each repo of its `_meta/projects.md` cloned next to it on its report branch, run `python -I _tools/report_view.py . ../project-a=<report PR URL> --out reports/panel.html` and open the file (do not commit it). Answers typed there stay in that browser: **Copy answers** and paste them into the report's pull request.
- **Language and summary:** `--lang es` shows the page in Spanish (`en` is the default); use the owner's language. Before building it, an agent may write `notes.json` (`{"<repo>": {"summary": "...", "points": ["..."]}}`): per repo, two or three plain sentences on what the week meant and 3 to 5 points, in the owner's language, written only from that repo's report and inbox (no invented facts or figures). Pass it with `--notes notes.json` (do not commit it): the page shows it first as the summary and folds the raw sections under the repo detail.
- **In Claude (optional):** publish that file as an Artifact in the owner's Claude Project and give it the `db` capability (`{"db": {}}`). The page then saves answers and approvals in documents `answers/<repo>_<week>` (`answers`: list in question order, `approved`: true or false). Keep the Artifact's link in that OS's `_meta/projects.md`; republish the same Artifact each week.
- **Applying what the owner wrote in the panel (agent):** read those documents; on each report's branch write each answer after its `Answer:`, and only where `approved` is true change `status: draft` to `status: final` (pressing Approve is the owner's yes for that report). Commit, push and give the owner the pull request links. Never merge, and never answer or approve for the owner.

## Draft and final
Every report starts as `status: draft`. Only the owner makes it final, after reading it with the answers: an agent may change the line only on the owner's explicit yes for that report. A report can be corrected while it is a draft; once final and merged, a later fix goes in the next week's report.

## Rules
- The report holds facts and the responsible person's answers, never secrets or sensitive personal details.
- Answers are information for the owner's review, not decisions: decisions go to `memory/decisions.md` with the owner's yes.
- Merging a report pull request is the owner's call, like any merge.
