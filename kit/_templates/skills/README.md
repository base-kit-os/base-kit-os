# skills/

Reusable techniques in **plain markdown**, with no vendor-specific code. The ones listed below come with base-kit-os and are refreshed by `kit.py update`; add this repo's own skills to the index too.

## How a skill is used
A stage calls it in its `CONTEXT.md` ("Also read: `skills/X.md`"), or you ask for it directly ("apply `skills/X.md` to this file").

## Index
| Skill | What for |
|---|---|
| `verify-against-isa.md` | Check any result against its done criteria before delivering it |
| `walk-test.md` | Check that this repo or a folder can be used cold, from the files alone |
| `use-it-like-a-user.md` | Prove an output works by using it the way the real person would, and keep the evidence |
| `independent-review.md` | Have a session that did not build the work judge it, so the builder does not grade itself |
| `project-setup.md` | Configure this repo after the kit lands: fill `AGENTS.md`, draw the repo map, write the Claude Project instructions |
| `weekly-review.md` | Empty `inbox/inbox.md` once a week: route every line to one destination, checked against the owner's goals |
| `kit-update.md` | When the owner says "update the kit": bring in the latest base-kit-os as one pull request, explained in plain words |
| `extract-practices.md` | Find in a project's past work what was repeated or worked once with a real result, and propose it as a skill or a method in the `_candidates/` of the OS it reports to |
| `task-menu.md` | When the owner says "menu" (or "menú"): show the kit's tasks and this repo's (`_meta/tasks.md`) as options to tap, then run the one picked |
| `tasks-in-github.md` | Keep the owner's tasks as GitHub issues, one per task, with an explanation anybody understands: set a repo up, create, schedule, close, ask the owner (optional, private repos) |
| `one-entry.md` | In an OS with several projects: the owner asks in one place, the area of the task decides which project does it, and the OS follows it (optional) |

## Keeping skills lean
At most 80 lines each, born from real use, listed above (`python -I _tools/checks.py`, check `SKILL`). A procedure done the same way twice becomes a script in `_tools/` with a test.
