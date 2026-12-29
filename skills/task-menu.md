# Task menu

Shows the owner the tasks they ask for again and again as a menu they tap, so they do not type them each time. Kit tasks come built in; each repo adds its own in `_meta/tasks.md`.

## When to use it
- The owner says "menu", "menú", "tareas", "what can I ask?" or "¿qué puedo pedir?".
- The owner opens a session with no task.

## Inputs
- The kit tasks in the table below (refreshed by `kit.py update`).
- `_meta/tasks.md` of this repo: the project's own tasks, owned by the project. Missing or empty: show only the kit tasks.

## Kit tasks
| Group | Label | What to do |
|---|---|---|
| Day to day | Where are we | Run `python -I _tools/brief.py .` and summarize it in 5 lines |
| Day to day | Prove it | Run `python -I _tools/verify.py` and report what failed, if anything |
| Day to day | Capture an idea | Ask what the idea is, classify it and add it as `inbox/README.md` says |
| Day to day | Review my work | Apply `skills/independent-review.md` to the last piece of work |
| Day to day | Open tasks | Run `python -I _tools/tasks.py list` and offer what to do next, as `skills/tasks-in-github.md` says; if the repo does not use it yet, offer to set it up |
| Weekly | Weekly review | Apply `skills/weekly-review.md` |
| Weekly | Answer the report | Open this week's `reports/` pull request and help answer its questions |
| Weekly | Extract practices | Apply `skills/extract-practices.md` |
| Weekly | Update the kit | Apply `skills/kit-update.md` |
| Quality | Use it like a user | Apply `skills/use-it-like-a-user.md` to the latest output |
| Quality | Check against ISA | Apply `skills/verify-against-isa.md` to the latest output |
| Quality | Walk test | Apply `skills/walk-test.md` to this repo |
| Quality | Set up this repo | Apply `skills/project-setup.md` |

## Steps
0. **Typed, not tapped.** When the owner typed a request instead of saying "menu", run `python -I _tools/ask.py "<their words>"`: one workflow found, do it; a tie, offer only the candidates it lists; none, go on with step 1.
1. **Read.** Read `_meta/tasks.md` (its table only). Check: every row has a group, a label and what to do; skip and name any row that does not.
2. **Pick a group.** Offer the groups: the project's groups first, then the kit's, in the owner's language. With a choice tool (tappable options, like `AskUserQuestion` in Claude), use it: up to 4 options per question and up to 4 questions per call, so more than 4 groups go in a second question. Without one, a numbered list the owner answers with a number. Check: every group is offered once.
3. **Pick a task.** Offer the chosen group's labels the same way, in the owner's language. A group with more than 4 tasks is split across questions in one call, never cut. Check: no task is left out.
4. **Do it.** Take the chosen row's "What to do" as if the owner had typed it, and follow `METHOD.md`: one-way doors still wait for the owner's yes. If the row has `<...>` parts, ask for them in the same message. Check: the reply names the task it ran.
5. **Offer to keep.** When the owner typed a task by hand that is not in the menu and is likely to come back, offer once, at the end, the row to add to `_meta/tasks.md` with a pull request.

## `_meta/tasks.md` rows
- Label: 1 to 5 words, unique in the menu, in the owner's language.
- What to do: the full instruction, the way the owner would type it, naming the skill or file it uses. `<...>` for what changes each time.
- A project task with the same label as a kit task replaces it in this repo.

## Output
The task the owner picked, done as if they had typed it, and its usual result.

## Common mistakes
- Cutting a long group to 4 options instead of splitting it.
- Running a picked task that is a one-way door without the owner's yes.
- Copying kit tasks into `_meta/tasks.md`: they live here and update with the kit.
- Adding a row to `_meta/tasks.md` without asking.
