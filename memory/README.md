# memory/

This repo's memory, in plain text and versioned with git. It replaces each tool's internal memory, which does not carry over from one vendor to another.

| File | What goes in | Who writes |
|---|---|---|
| `decisions.md` | Decisions made, with date and reason | The agent proposes and the owner confirms |
| `learnings.md` | What worked or failed, with the check in `_tools/checks.py` that now catches it | The agent, when closing a task |

## Rules
- Append only. History is not rewritten: if something changes, add a new entry that says what it replaces.
- One line per entry, with a `YYYY-MM-DD` date and the workspace in brackets.
- No secrets or sensitive personal data.
- If a file grows past 300 lines, summarize old entries in `_summary-YYYY.md` and keep the recent ones. `python -I _tools/checks.py` (check `MEMORY`) enforces the line format and the limit.

## How it is read
Agents do not load these files whole. `python -I _tools/brief.py <workspace>` prints the entries tagged with that workspace (and the last `[base]` ones), its open problems and its stage status in one screen. That is why the one-line format with `[workspace]` matters.
