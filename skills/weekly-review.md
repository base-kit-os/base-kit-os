# Weekly review

Empty `inbox/inbox.md`: every line goes to one destination, checked against the owner's goals. Run from the owner's main repo, it also covers every linked project in `_meta/projects.md`.

## When to use it
On the day and time in `inbox/categories.md` (a scheduled task can start it), or when the owner asks to "review the inbox".

## Inputs
- `inbox/inbox.md`, `inbox/categories.md`
- The owner's goals and what they will not do now (their TELOS, if they keep one; otherwise the goal in `AGENTS.md`)
- Open pull requests that change `inbox/` (in this repo and each linked project), and branches named `inbox-YYYY-Www` (any prefix) that have none
- `_meta/projects.md`: in the main repo, the linked projects (clone each one listed with "yes")
- The current kit version: the `version:` line of the kit manifest (kit/manifest.txt) on base-kit-os main

## Steps
1. **Gather.** List the open pull requests that change `inbox/`, here and in each linked project, and bring their new lines into the review branch; do the same for any `inbox-YYYY-Www` branch with no pull request. Name each of those pull requests in step 4, to close or merge after the review. Check: every captured line appears once, under its repo, and no inbox pull request or branch was left out.
   **Kit version.** For this repo and each linked project, compare the version in its `.kit-lock` with the current kit version. Check: every repo behind is listed.
2. **Route.** For each line propose one destination and the goal it serves:
   | Destination | When |
   |---|---|
   | done / drop | takes under 2 minutes, already done, or no longer matters |
   | task where it is handled | the "Where it is handled" column of `categories.md` (a stage, another repo, the owner's own reminders) |
   | `someday.md` | outside the current focus, or serves no goal: say so explicitly |
   | `problems/` | it was already tried and got stuck (format in its README) |
   | decision | propose the line for `memory/decisions.md` |
   Check: every line has a destination and a goal, or says "no goal".
3. **Classify.** Replace `[?]` with a real area. If no area fits, propose a new row for `categories.md`.
4. **Present.** One table per repo (line, area, destination, goal), the repos behind on the kit, and the top 3 to act on this week across all repos, chosen by goal priority. Check: the owner said yes, or changed it.
5. **Apply.** In each repo with changes, remove processed lines from `inbox.md` and write them to their destinations, on one branch with one pull request. For a repo behind on the kit, start its update (Actions › kit-update › Run workflow, or `kit.py update` from a base-kit-os clone) so it gets its own pull request. Run `python -I _tools/verify.py` in each. Check: CI green and no `inbox.md` has entries left.

## Output
One pull request per repo with changes ("Weekly review YYYY-Www"), kit update pull requests for repos behind, the inbox pull requests it absorbed (to close or merge), and the top 3 in the reply. The owner merges.

## Common mistakes
- Doing the tasks during the review: the review only routes them.
- Moving something into another workspace or repo without the owner's yes.
- Letting `someday.md` hide things that serve a current goal.
- Copying sensitive details into the repo "for context".
