# Changelog

What changed in each kit version (`version:` in `kit/manifest.txt`). Projects receive these through `kit-update.yml` or `kit.py update`.

## Version 2 — 2026-12-13
- New: `.github/workflows/kit-update.yml`. Every Monday, or by hand, it fetches base-kit-os, runs `kit.py update` and `verify.py`, and opens a pull request when something changed. It never merges. Needs "Allow GitHub Actions to create and approve pull requests" in the repo settings. Pin a version with the repository variable `BASE_KIT_REF`.
- `.kit-lock` no longer holds a date, so an update with no kit change leaves the project unchanged.
- Fix: `brief.py` warns "Setup pending" only for real `[[PENDING: …]]` gaps in the root `AGENTS.md`, not for rules that name the marker or for workspace files.
- Fix: `use-it-like-a-user.md`, `problems/README.md` and the stage template point to `METHOD.md` (not `AGENTS.md`) for the doors and hard rules.

## Version 1 — 2026-12-13
- First public version: `METHOD.md`, guardrails, `verify.py`, `brief.py`, `checks.py`, `links.py`, `recall.py`, CI (`base-checks.yml`), `memory/` and `problems/`, method skills, the guided first session (`skills/project-setup.md`), the installer as an Agent Skill, Apache-2.0 with `NOTICE`.
