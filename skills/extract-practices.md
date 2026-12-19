# Extract practices

Finds, in a project's past work, the workflows worth keeping and proposes them as **skills** (a concrete task with fixed steps an agent can run) or **methods** (a way of working, a criterion or a decision rule that guides several tasks). It proposes; the owner decides in the weekly review.

## When to use it
- The owner asks to "extract practices", "what did we repeat in this project?" or "extrae flujos y metodologías".
- The weekly report asks for it: "suggest repeated work for this week's report" runs it over this week only (`reports/README.md`, "Repeated work").
- Near the end of a project or a long piece of work, before its chats are forgotten.

## Inputs
- `<project>`: the project it runs for, by default the one where the session runs.
- Its past work: the project's conversations where the tool keeps them (in a chat app: the project's chats, threads and memory), its `memory/`, merged pull requests and outputs. A tool with no chat history uses only the repo and says so.
- The owner's goals and what they will not do now (their TELOS: goals and the "will not do" list, if they keep one; otherwise the goal in `AGENTS.md`).
- What already exists in the OS this repo reports to (the "Reports to:" line in `_meta/projects.md`, "Main repo:" in older copies; this repo if it says none): `skills/`, `METHOD.md`, and any folder its `AGENTS.md` names for methods or knowledge.
- Scope: all of the project's history, or one week (weekly report).

## Steps
1. **Read.** Go through the past work in scope, newest first, and note each workflow with the thread or file where it happened. Check: every thread and merged pull request in scope was looked at, or the reply says which could not be read.
2. **Pick.** Keep what was done the same way 2 or more times, or once with a real result (something delivered, published or merged). Check: every kept item names that evidence.
3. **Classify.** Mark each one `skill` or `method` (definitions at the top). Check: each has one type.
4. **Describe.** For each one write:
   - Name (short, in the owner's language)
   - Type: skill or method
   - Steps or principles, 3 to 5 lines
   - Times used, and where (threads, pull requests, files)
   - The owner's corrections: what changed from the first attempt
   - Goal it serves (a G of the TELOS, or the `AGENTS.md` goal), or "none"
   Check: no field is empty; a missing fact is `[[PENDING: ...]]`, never invented.
5. **Filter.** Drop what already exists in that OS and what is on the owner's "will not do" list. If an item improves something that exists, keep it in a separate list as "improves `<file>`". Check: each dropped item names the file or line that covers it.
6. **Deliver.** In the OS this repo reports to, on a new branch (or on the branch of this project's open `_candidates` pull request, if there is one), write `_candidates/<project>.md` (create the folder if missing). If the file exists, update it: add new items, update counts and keep the rest. Start the file with one line: what it is, the date and the scope. Run `python -I _tools/verify.py`, commit, push and open a pull request. Do not merge. Check: CI green and the link is in the reply.
7. **Weekly report.** When run for it, also write on the report's `Suggested from the project's chats:` line one short phrase per item (name and times used) and the candidates pull request link, nothing else. The answer under it stays the responsible person's.

## Output
`_candidates/<project>.md` in the OS this repo reports to, in an open pull request, and in the reply: how many items, by type, with the top 3 by goal. The weekly review (`skills/weekly-review.md`) decides each one: write it as a skill or method, apply the improvement, or drop it.

## Common mistakes
- Proposing ideas that were never used: a candidate is born from real work.
- Writing the skill or method itself here: this only proposes.
- Copying private details (clients, people, figures) from chats into the candidates file: name the workflow, not the case.
- Proposing something that OS already has under another name: search before adding.
- Filling in the person's answer in the weekly report.
