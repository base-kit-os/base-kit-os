# Weekly review

Empty `inbox/inbox.md`: every line goes to one destination, checked against the owner's goals. Run from an OS (a repo whose `_meta/projects.md` lists repos below it), it also covers each **active** repo in that table (`Status` column; no status counts as active), and only those: it reads each one's weekly report (`reports/README.md`), shows one view of progress, blockers and learnings, and sends each its priorities back.

Reporting is a tree: project → its OS → the owner's personal OS. A client OS reviews its own projects first and writes one **projects summary** in its weekly report; the personal OS reads that summary, never the client's projects one by one. Priorities flow down the same way: the personal OS sends them to the client OS, whose review turns them into its projects' priorities.

## When to use it
On the day and time in `inbox/categories.md` (a scheduled task can start it), or when the owner asks to "review the inbox".

## Inputs
- `inbox/inbox.md`, `inbox/categories.md`
- The owner's goals and what they will not do now (their TELOS, if they keep one; otherwise the goal in `AGENTS.md`)
- Open pull requests that change `inbox/` (in this repo and each linked project), and branches named `inbox-YYYY-Www` (any prefix) that have none
- `_meta/projects.md`: the repos directly below this one, who is responsible for each and its status (clone each active one listed with "yes"; skip `inactive` rows in every step: no inbox, report, kit check or priorities for them); the "Reports to:" line says whether this review must also write a projects summary
- The panel's saved answers and approvals, if the owner uses one (`reports/README.md`, "Panel"): apply them first
- Open pull requests and files in this repo's `_candidates/` (from `skills/extract-practices.md`)
- This week's `reports/YYYY-Www.md` of this repo and of each linked project: from its open "Weekly report" pull request (file and comments) or from `main`
- The current kit version: the `version:` line of the kit manifest (kit/manifest.txt) on base-kit-os main

## Steps
1. **Gather.** Start with `python -I _tools/review_inputs.py`: one page with, for this repo and each active repo below, the kit version, this week's report (status, pull request, comments), inbox lines waiting, inbox pull requests and `inbox-YYYY-Www` branches with no pull request, plus the inactive repos and `_candidates/`. Use its page as the list below; if it cannot run (no shell or no `gh`), gather by hand. List the open pull requests that change `inbox/`, here and in each linked project, and bring their new lines into the review branch; do the same for any `inbox-YYYY-Www` branch with no pull request. Name each of those pull requests in step 4, to close or merge after the review. Check: every captured line appears once, under its repo, and no inbox pull request or branch was left out.
   **Kit version.** For this repo and each linked project, compare the version in its `.kit-lock` with the current kit version. Check: every repo behind is listed.
   **Reports.** Read each repo's report for the week and the responsible person's answers. Note per repo: what moved, what is blocked and since when, learnings, repeated work named in the answers, and what it asks of this repo. For a client OS, read its `Projects summary` and its own facts, not its projects. A repo with no report, no answers or a report still `status: draft` is listed as such; never fill an answer in or make a report final; a `Suggested from the project's chats:` line is an agent's suggestion, not an answer. Check: every active linked repo has a line, and the inactive ones are named once ("inactive: <repos>"), nothing more.
2. **Route.** For each line propose one destination and the goal it serves:
   | Destination | When |
   |---|---|
   | done / drop | takes under 2 minutes, already done, or no longer matters |
   | task where it is handled | the "Where it is handled" column of `categories.md` (a stage, another repo, the owner's own reminders); in a repo that keeps its tasks as GitHub issues, an issue made with `skills/tasks-in-github.md` |
   | `someday.md` | outside the current focus, or serves no goal: say so explicitly |
   | `problems/` | it was already tried and got stuck (format in its README) |
   | decision | propose the line for `memory/decisions.md` |
   Check: every line has a destination and a goal, or says "no goal". A line marked `→ ?` gets an id of the goals file here, goes to `someday.md` or is dropped: it never leaves the review as a task without a purpose. In a business OS, also name each objective and each risk with no project.
3. **Classify.** Replace `[?]` with a real area. If no area fits, propose a new row for `categories.md`.
4. **Present.** First the projects view: one row per repo (moved, blocked, learnings, asks, answered yes/no), the learnings worth keeping in this repo's `memory/learnings.md`, each project's proposed priorities for the week (1–3 lines, from its goal, blockers and asks), and the candidates: the repeated work named in the answers plus the items in `_candidates/` (skill, method or improvement to an existing file, each with its evidence and goal), each routed like an inbox line: a `(task)` to write it where it belongs (`skills/README.md`), an `(idea)` in that project's inbox, or drop. Then one inbox table per repo (line, area, destination, goal), the repos behind on the kit, and the top 3 to act on this week across all repos, chosen by goal priority. Check: the owner said yes, or changed it.
5. **Apply.** In each repo with changes, remove processed lines from `inbox.md` and write them to their destinations, on one branch with one pull request. In the same pull request, remove from `_candidates/<project>.md` the items the owner routed (the rest stay for next week), append the approved priorities to that project's `inbox/inbox.md` as `(task)` lines with source `weekly review YYYY-Www`, and in this repo add the approved learnings, each tagged with its project. For a client OS, the approved priorities go to its inbox only; its own review splits them among its projects. For a repo behind on the kit, start its update (Actions › kit-update › Run workflow, or `kit.py update` from a base-kit-os clone) so it gets its own pull request. Run `python -I _tools/verify.py` in each. Check: CI green and no `inbox.md` has entries left.
6. **Summarize up** (only when "Reports to:" names another repo). In this week's report (its open "Weekly report" pull request), replace the `[[PENDING: projects summary ...]]` line under `## Projects summary` with 3 to 5 lines in all, from the projects view the owner approved: what moved, what is blocked and since when, and what this OS needs from the one above. No per-project rows, no client detail the repo above should not hold (names of the client's people, prices, figures that are not this OS's own). Leave `status:` alone: making the report final is the owner's call. Check: no placeholder left and the summary fits in 5 lines.

## Output
One pull request per repo with changes ("Weekly review YYYY-Www"), the projects summary in this repo's report when it reports up, kit update pull requests for repos behind, the inbox and weekly report pull requests it read (to close or merge), the projects view and the top 3 in the reply. The owner merges.

## Common mistakes
- Doing the tasks during the review: the review only routes them.
- Answering a report's questions for the responsible person, or treating an answer as a decision.
- Moving something into another workspace or repo without the owner's yes.
- In the personal OS, cloning or reading a client's projects: read the client OS's summary. In a client OS, sending each project's detail up instead of the summary.
- Letting `someday.md` hide things that serve a current goal.
- Copying sensitive details into the repo "for context".
