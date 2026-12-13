# Independent review

## When to use it
For any output at the "Deliverable" or "Publishable" level of its ISA, before `check.md` says `pass`. The agent that built something judges it with optimism; a reviewer that did not build it reads it with doubt. Drafts can be self-checked.

## Inputs
Only what a cold reviewer needs, and nothing from the builder's conversation:
- The stage `CONTEXT.md` (or the task's `isa.md`)
- The output file and its evidence (`preview` image, command output)
- The inputs the contract names (to compare against, e.g. the brief)

## Steps
1. **Start a session that did not build it.** Any of these works:
   - A new chat or a new run of the same tool, given only the inputs above.
   - A subagent, in tools that have them, given only the inputs above.
   - A different model or tool (vendor-independent by design).
   - The owner, when the stage has a human gate.
2. **Give the reviewer this instruction:** "You did not build this. Your job is to find what fails. Apply `skills/verify-against-isa.md` to this output, criterion by criterion, with evidence. Run `python -I _tools/verify.py`. Look actively for weak claims, logical leaps, missing steps and unstated assumptions. Default to `fail` when the evidence is missing."
3. **The reviewer writes `check.md`** with `built by: X · checked by: Y`, where Y is not X.
4. **If it fails,** the builder fixes the output and a reviewer checks again. The reviewer never fixes the output itself; a fix by the reviewer makes it the builder.

## Output
`check.md` in the stage's `output/` folder, written by the reviewer (format in `verify-against-isa.md`).

## Common mistakes
- Pasting the builder's reasoning into the reviewer's prompt. The reviewer must judge the file, not the story about it.
- Letting the reviewer soften a criterion. Criteria change only by editing the contract, separately.
- Using it for every small draft. It costs a second run; save it for work that leaves the repo or that the owner will rely on.
