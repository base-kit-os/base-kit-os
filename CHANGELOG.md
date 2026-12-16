# Changelog

What changed in each kit version (`version:` in `kit/manifest.txt`). Projects receive these through `kit-update.yml` or `kit.py update`.

## Version 5 — 2026-12-16
- New skill `skills/kit-update.md`: say "update the kit" (or "actualiza el kit") and the agent brings in the latest base-kit-os now, instead of waiting for Monday: it runs `kit.py update` on a branch, settles or lists conflicts, does the changelog's manual steps, proves it with `verify.py` and opens one pull request explained in plain words. Without a shell it points to Actions › `kit-update` › Run workflow.
- In the owner's main repo, "update the kit in all my projects" does the same for every linked project in `_meta/projects.md`. The installer adds each new project to that table and writes its main repo.
- `METHOD.md` and the Project instructions template name the phrase, so every agent finds the skill. Nothing to do by hand in existing projects; add the phrase to your Claude Project instructions if you keep them.

## Version 4 — 2026-12-16
- New seed `_meta/projects.md`: the owner's main repo (their hub) lists the linked projects; other repos name their main repo. One weekly review covers them all.
- `skills/weekly-review.md`: in the main repo it gathers every linked project's inbox, lists the repos behind on the kit and starts their kit update, and opens one pull request per repo with changes.
- `skills/project-setup.md` fills `_meta/projects.md`. Existing projects: fill it by hand after this update.

## Version 3 — 2026-12-16
- New: `inbox/` to capture ideas, tasks and follow-ups that come up and are not done right away. `inbox/README.md` (kit) holds the method: one-line format `- YYYY-MM-DD [area] (task|idea|follow-up) text`, search by area or type with grep or `recall.py`. Seeds the project owns: `inbox.md`, `someday.md` (ideas for later, reviewed with the owner's goals) and `categories.md` (the project's areas and its weekly review day).
- `METHOD.md`, cycle step 7: agents list what they noticed, classified, and ask the owner before adding it to the inbox. Never straight to `main`.
- New skill `skills/weekly-review.md`: route every inbox line to one destination, checked against the owner's goals, with one pull request a week.
- New check `INBOX` in `checks.py` (format and known area). `brief.py` shows how many inbox items wait and the oldest date.
- `skills/project-setup.md` fills `inbox/categories.md`. Existing projects: fill it by hand after this update.

## Version 2 — 2026-12-13
- New: `.github/workflows/kit-update.yml`. Every Monday, or by hand, it fetches base-kit-os, runs `kit.py update` and `verify.py`, and opens a pull request when something changed. It never merges. Needs "Allow GitHub Actions to create and approve pull requests" in the repo settings. Pin a version with the repository variable `BASE_KIT_REF`.
- `.kit-lock` no longer holds a date, so an update with no kit change leaves the project unchanged.
- Fix: `brief.py` warns "Setup pending" only for real `[[PENDING: …]]` gaps in the root `AGENTS.md`, not for rules that name the marker or for workspace files.
- Fix: `use-it-like-a-user.md`, `problems/README.md` and the stage template point to `METHOD.md` (not `AGENTS.md`) for the doors and hard rules.

## Version 1 — 2026-12-13
- First public version: `METHOD.md`, guardrails, `verify.py`, `brief.py`, `checks.py`, `links.py`, `recall.py`, CI (`base-checks.yml`), `memory/` and `problems/`, method skills, the guided first session (`skills/project-setup.md`), the installer as an Agent Skill, Apache-2.0 with `NOTICE`.
