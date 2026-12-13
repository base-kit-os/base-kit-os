# Walk test

Adapted from icm-architect (Jake Van Clief, MIT): https://github.com/RinDig/icm-architect

## When to use it
After creating or reshaping a workspace, a stage, a client folder or a context map. Also when an agent got lost in the repo: the walk test finds the structural cause.

## Inputs
- The folder to test (the root, a workspace or a client folder)
- `_tools/links.py` if a shell with Python is available

## Steps
Walk the folder cold, as an agent with no memory of this conversation:
1. **Orient.** Open the entry file (`AGENTS.md`). Can you say *where am I* and *where do I go for the current task* reading the entry file plus at most two more files?
2. **Contracts.** Pick any working folder. Does its `CONTEXT.md` name exact input paths, the job, the output and the check?
3. **Status from disk.** Can you state the status of the work only from what exists (outputs, `status:` lines, `check.md` verdicts)? `python -I _tools/brief.py <workspace>` prints it; if the brief cannot say it, the structure is missing a file, not the brief a feature.
4. **Catalog holds no books.** Is any routing file (`AGENTS.md`, `CONTEXT.md`) carrying content that belongs on a shelf? Move it and leave a pointer.
5. **One home per fact.** Is any fact stored in two places? Pick one home and link from the other.
6. **Links resolve and checks pass.** Run `python -I _tools/verify.py` from the repo root (Windows: `py -I ...`); it includes `links.py` and `checks.py`. Without Python, follow every link you touched by hand.
7. **Small steps.** Does one contract plus its inputs stay under about 8,000 tokens?
8. **Broken rules are explained.** Where the folder breaks a convention on purpose, is the reason written in its nearest `AGENTS.md` or `CONTEXT.md`?

If a step fails, fix the structure (move or split files), not by adding more explanation.

## Output
Write `check.md` in the tested folder (see `verify-against-isa.md`): first line `pass` or `fail: <which step and why>`, then one line per step.

## Common mistakes
- Walking it with the context of the conversation that built it. Pretend you have never seen it.
- Calling a missing link "fine because the file will exist later". A planned note is a stub with frontmatter only, so links resolve from the start.
