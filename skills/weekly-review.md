# Weekly review

Empty `inbox/inbox.md`: every line goes to one destination, checked against the owner's goals.

## When to use it
On the day and time in `inbox/categories.md` (a scheduled task can start it), or when the owner asks to "review the inbox".

## Inputs
- `inbox/inbox.md`, `inbox/categories.md`
- The owner's goals and what they will not do now (their TELOS, if they keep one; otherwise the goal in `AGENTS.md`)
- Open branches named `inbox-YYYY-Www` (any prefix), if any

## Steps
1. **Gather.** Bring the lines from any open inbox branch into the review branch. Check: `inbox.md` holds every captured line once.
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
4. **Present.** One table (line, area, destination, goal) and the top 3 to act on this week, chosen by goal priority. Check: the owner said yes, or changed it.
5. **Apply.** Remove processed lines from `inbox.md` and write them to their destinations, on one branch with one pull request. Run `python -I _tools/verify.py`. Check: CI green and `inbox.md` has no entries left.

## Output
One pull request per week ("Weekly review YYYY-Www") that the owner merges, and the top 3 in the reply.

## Common mistakes
- Doing the tasks during the review: the review only routes them.
- Moving something into another workspace or repo without the owner's yes.
- Letting `someday.md` hide things that serve a current goal.
- Copying sensitive details into the repo "for context".
