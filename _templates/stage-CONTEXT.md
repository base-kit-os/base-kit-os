# Stage NN — [Name]

> Stage contract. An agent entering this folder must be able to work by reading only this file and what it points to.

## Purpose
[What this stage transforms, in one sentence: from X to Y]

## Inputs
| What | Where | Required |
|---|---|---|
| Previous stage's output | `../NN-previous/output/` (latest version) | Yes |
| [Brand file] | `../../brand-vault/[file].md` | Yes / No |

## Also read (and nothing else)
- `../../TELOS.md` (goals section only), if the workspace keeps one
- [Skill, if any]: `../../../skills/[skill].md`

## Process
1. [Step]
2. [Step]
3. Prove it: run `python -I _tools/checks.py`; if a person will use the output, apply `skills/use-it-like-a-user.md`.
4. Verify with `skills/verify-against-isa.md` against the criteria below, by a session that did not build it (`skills/independent-review.md`). It writes `check.md`.

## Output
- Location: `output/`
- Name: `YYYY-MM-DD_[topic]_[type]_vN.md`
- Format: [expected file structure]

## Done criteria (ISA)
| # | Criterion | How it is verified |
|---|---|---|
| C1 | | |
| C2 | | |

## Human gate
- [ ] Requires the owner's approval before moving to the next stage: Yes / No
- One-way doors in this stage (see `METHOD.md` → *One-way and two-way doors*, plus the project's own in `AGENTS.md`): [none / e.g. publish to the store]
