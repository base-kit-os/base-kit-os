# Verify against ISA

## When to use it
At the end of any stage or task, before delivering. It is mandatory when the stage's `CONTEXT.md` has done criteria.

## Inputs
- The result produced
- The stage's "Done criteria" table (or the task's `isa.md`)
- The anti-criteria, if any

## Steps
1. For each criterion, answer **Yes / No** and cite concrete evidence from the result: the sentence, the count or the section. "Looks like it" is not evidence.
2. Check each anti-criterion. If one applies, it counts as a "No".
3. If there is any "No":
   - Fix the result.
   - Go back to step 1. Three rounds at most.
   - If it still fails after three rounds, deliver anyway and explain which criterion fails and why.
4. At the end of the output file, add the verification block (format below).
5. **Write `check.md` next to the output** (same `output/` folder). First line exactly `pass` or `fail: <criterion and why>`, then the date, the file checked, who built it and who checked it. For "Deliverable" or "Publishable" work the checker is not the builder (`skills/independent-review.md`); `_tools/checks.py` fails if they are the same. A `fail` stops the pipeline: the next stage does not start, and you tell the owner which criterion failed.
6. Run `python -I _tools/verify.py`, and look at the PR's CI mark if there is one. Any failure is a "No".

## Output
Block at the end of the delivered file:

```
---
## ISA verification
| # | Criterion | Result | Evidence |
|---|---|---|---|
| C1 | ... | Yes | "..." |
| C2 | ... | Yes | 94 words |
Anti-criteria: none apply
Pending: [[PENDING: ...]] or "none"
Verified by: [model/tool], [date]
```

`check.md` (one per `output/` folder, for the latest version):

```
pass
2026-12-05 · 2026-12-05_product-x_copy_v2.md · built by: [session or person] · checked by: [another session or person]
```

## Common mistakes
- Marking "Yes" without evidence.
- Grading your own work on a deliverable. You built it with optimism; someone else reads it with doubt.
- Relaxing the criterion so it passes. The criterion does not change; the result does. If the criterion is wrong, say so separately.
- Forgetting the `[[PENDING]]` markers: an invented fact is a failure even if everything else passes.
