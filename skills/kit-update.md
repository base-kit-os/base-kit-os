# Kit update

Brings this project up to the latest base-kit-os, on demand, as one pull request the owner reviews. Same result as the weekly `kit-update.yml` run, but now, with CI on the pull request and the changes explained in plain words.

## When to use it
The owner says "update the kit", "actualiza el kit", "trae lo nuevo del kit", or asks whether the kit is current. "In all my projects" (or "en todos") means every linked project (below). Do not use it in base-kit-os itself.

## Inputs
- `.kit-lock` (first line: the kit version this project has)
- base-kit-os: `https://github.com/base-kit-os/base-kit-os`, branch `main`, or the tag or branch the owner pinned (repository variable `BASE_KIT_REF`)
- Open pull requests whose branch starts with `kit-update/`

## Steps
1. **Compare.** Read the version in `.kit-lock`. Clone base-kit-os with `--depth 1` into a temporary folder outside this repo and read `version:` in its `kit/manifest.txt`.
   If they match and no kit file shows as changed, tell the owner "the kit is already current (version N)" and stop.
   If an open `kit-update/` pull request already carries that version, point the owner to it instead of opening another.
2. **Update.** On a new branch (`kit-update/vN`, or the branch your tool assigns), from this repo's root:
   `python -I <kit-clone>/_tools/kit.py update .`
   It never deletes and never overwrites a kit file edited here. Check: the report ends with `kit version N`.
3. **Conflicts.** For each `CONFLICT` line, compare the project copy with the kit copy and propose a merge, keeping what the project changed on purpose. Never overwrite it without the owner's yes; if unsure, leave it and list it in the pull request.
4. **Manual steps.** **Level check** first: `_meta/projects.md` must have a "Reports to:" line (an old "Main repo:" line is renamed in this pull request, same value; the personal OS writes `none`). If a client's project still reports to the personal OS, or the personal OS lists a client's projects, do not move them here: list it as an owner's step ("move <repo> under <client> OS", `skills/project-setup.md`). In an OS whose table has no `Status` column, add it in this pull request with every row `active`, and ask the owner which ones are inactive. Then read the `CHANGELOG.md` entries newer than the old version in the kit clone. Do the steps they ask of existing projects that only touch files here (for example, add a new folder's seed); list the ones that need the owner (settings, choices).
5. **Prove.** `python -I _tools/verify.py` passes. A failure caused by the update is fixed on this branch; never skip or edit a check to pass.
6. **Deliver.** Commit (`Update base-kit-os to kit version N`), push, open the pull request with: old and new version, what changed in plain words (from the changelog), conflicts, and the owner's manual steps. Check: CI shows ✓ on the pull request.
7. **Tell the owner,** in their language and without jargon: what is new, what they need to do (if anything), and the link. Merging is their call.

## All projects at once
In an OS (a repo whose `_meta/projects.md` lists repos below it), "in all my projects" means this repo plus every **active** repo in that table (`Status` column; no status counts as active), level by level: from the personal OS it reaches the owner's projects, each client OS and, through each client OS, that client's projects; from a client OS it reaches only that client's projects. Project names live only there, never in base-kit-os, which is public. The update cascades like the reports: personal OS → client OS → client projects.
1. For each active repo, do steps 1–7 above in a fresh clone of it (outside this repo). An `inactive` repo is not cloned or updated, and neither is anything below it: it goes in the table as "skipped (inactive)". When the owner marks it `active` again, the next update brings it current.
2. **Cascade.** If that repo is itself an OS (its own `_meta/projects.md` lists repos), do "All projects at once" there too, with its table and its own statuses. Never copy a client's project list up into this repo.
3. If you cannot push to a repo, or cannot reach a client OS's projects, start its workflow instead: `gh api -X POST repos/<owner>/<repo>/actions/workflows/kit-update.yml/dispatches -f ref=main`. A repo you cannot reach at all goes in the table as "not reached", for whoever runs that client OS.
4. Reply with one table: repo (under its OS), old → new version, pull request link (or "already current", "skipped (inactive)"), conflicts, owner's steps.
In a project with nothing below it, update only this one, and say that updates for the other projects start from the OS it reports to (its "Reports to:" line in `_meta/projects.md`).

## Without a shell
If the agent cannot run commands (a chat with no code tools), point the owner to the repo's Actions tab: `kit-update` › Run workflow. It opens the same pull request. Its CI mark does not appear on bot pull requests; the proof is in the pull request text.

## Output
One pull request, or the answer "already current". Nothing merged.

## Common mistakes
- Running `kit.py` from inside the project, or cloning the kit into the project folder (it would be committed).
- Editing a kit file here to settle a conflict "for now": propose the change in base-kit-os instead.
- Listing the raw `kit.py` report as the explanation: the owner needs what changed for them.
- Merging the pull request, or treating a red ✗ as done.
