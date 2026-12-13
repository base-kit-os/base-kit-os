# problems/

Work that is not finished, one file per problem, so the next session (any model, any device) picks it up from disk instead of from a chat.

Adapted from mote's `problems/` (Sahil Lavingia, MIT license): https://github.com/slavingia/mote

## When to write one
When a task ends with part of the ask not done, after a real attempt. Name the file in your answer to the owner.
Not for ideas, goals or a to-do list: a problem is something that was asked, tried and got stuck.

## Format
File name: `YYYY-MM-DD_workspace_topic.md` (example: `2026-12-11_shop_variant-images.md`).

```
# <The problem in one line>

status: open
## Asked
What the owner asked, in one or two lines, with links to the inputs.
## Tried
What was done and what happened. Facts, not guesses.
## Blocks
What stops it: a missing fact (`[[PENDING: ...]]`), an access, a one-way door waiting for the owner, an error.
```

`python -I _tools/checks.py` (check `PROBLEM`) verifies the first line and the three headings.

## Rules
- **Leave open problems alone** unless the owner asks or the task at hand solves one. They are not an agenda.
- **Find them by search:** `python -I _tools/recall.py <words>` covers this folder too.
- **When solved:** put what is worth keeping where it belongs (a check in `_tools/checks.py`, a line in `memory/learnings.md` or `memory/decisions.md`, a fix in a skill), then move the file to `problems/_archive/`. Never delete it (root `AGENTS.md`, hard rules).
- No secrets or sensitive personal data, as everywhere in the repo.
