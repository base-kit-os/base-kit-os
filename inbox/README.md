# inbox/

Where ideas, tasks and follow-ups land when they come up and are not done right away, so none is lost. Emptied once a week with `skills/weekly-review.md`.

The method below is the same in every repo that uses base-kit-os. What is particular to this repo (its areas, the goal each one serves, where each is handled and when the review runs) lives only in `categories.md`, which the project owns.

## Files
| File | What goes in |
|---|---|
| `inbox.md` | Captured and not yet processed. Empty after each weekly review |
| `someday.md` | Ideas kept for later: outside the owner's current focus, or serving no goal yet. Reviewed at the owner's periodic goals review (quarterly, if they keep a TELOS), not weekly |
| `categories.md` | This repo's areas, and the day and time of the weekly review |

## Format
One line per item, newest at the bottom:

`- YYYY-MM-DD [area] (type) What, in a few words → purpose — source`

- `area`: an id from `categories.md`, or `?` when it is not clear yet.
- `type`: `task` (something to do), `idea` (something to think about or try), `follow-up` (waiting on someone, or checking back).
- `purpose`: what the line serves, as one id of the goals file (see "Purpose").
- `source`: who raised it. `— <owner's name>` when the owner said it, `— agent: <name>` when an agent proposed it (the model or tool, e.g. `— agent: Claude`), `— weekly review YYYY-Www` for priorities the review sends. Add where, if useful (`— Ana, call with the supplier`).

Examples:
`- 2026-12-16 [shop] (follow-up) Ask the supplier for the new price list → O3 — Ana, call on Monday`
`- 2026-12-16 [shop] (idea) Test a gift bundle for December → G1 — agent: Claude`

`python -I _tools/checks.py` (check `INBOX`) verifies the line format and that the area exists in `categories.md`.

## Purpose
Every line says what it is for, so work follows the mission or the vision and not only the day:
- In a **business OS** and its projects: `M` (the mission: a routine or a process), `V` (the vision) or, better, the exact goal `G1`, objective `O1` or project `S1` of the business OS's `TELOS.md`.
- In a **personal OS** and the owner's own projects: a goal of the owner's TELOS (`G1`).
- `?` when it is not clear yet. The weekly review gives it an id, moves it to `someday.md` or drops it.

To enforce it, write `Purpose required from: YYYY-MM-DD` in `_meta/project.md`: the check `PURPOSE` then fails on any line of `inbox.md` from that date on without a purpose, or with an id that is not in this repo's `TELOS.md` (if it has one).

## Capturing (any agent, any tool)
1. **Notice.** While working or talking with the owner, watch for an idea, task, commitment or "I should…" that will not be done in the current task.
2. **Record without asking.** Do not ask "Add to the inbox?": every idea, task or follow-up that the owner or an agent mentions and that is not done in this task is recorded, classified as `[area] (type)`, with its purpose and its source. The owner sorts it in the weekly review.
3. **Recorded, not executed.** What an agent proposes goes to the inbox as a line; it is not started, built or sent. Only the owner turns a line into work.
4. **Append** the lines to `inbox.md` on the branch you are already working on; with no task branch, use a branch named `inbox-YYYY-Www` (one per week, with your tool's branch prefix if it needs one). Never commit straight to `main`.
5. **Capturing includes the pull request.** In the same step, push and make sure a pull request carries the lines: the task's own pull request, the week's open `inbox-YYYY-Www` pull request, or a new one. At the end of the reply, list the lines you recorded and give the owner the pull request's link. Lines on a branch with no pull request are lost: the weekly review reads `main` and open pull requests, nothing else.
6. The owner may also add lines by hand, from any device.

Not for the inbox: work that was asked, tried and got stuck (`problems/`), decisions (`memory/decisions.md`), and anything sensitive (health, minors, account numbers): keep those out of the repo, as everywhere.

## Finding things
- By area: `grep "\[shop\]" inbox/*.md`
- By type: `grep "(idea)" inbox/*.md`
- By words: `python -I _tools/recall.py <words>`
- How many are waiting: `python -I _tools/brief.py .` shows the count and the oldest date.

## Processing
Only in the weekly review (`skills/weekly-review.md`): every line leaves `inbox.md` for one destination. Git keeps the history, so processed lines are removed, not archived.
