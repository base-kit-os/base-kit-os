# Decisions

Format: `- YYYY-MM-DD [tag] Decision — reason`. The tag is this repo's folder name (what `python -I _tools/brief.py .` prints as its tag), or `[base]` for a change to the method itself.
- 2026-12-13 [base-kit-os] First public version: METHOD.md, kit/manifest.txt (version 1), kit.py, method skills, the installer as an Agent Skill, CI, Apache-2.0 with NOTICE; README in English and Spanish.
- 2026-12-16 [base] Kit version 3 adds inbox/ (method owned, lists and categories seeded per project), proactive capture in METHOD.md step 7 (classify and ask before adding, never straight to main), skills/weekly-review.md, check INBOX and an inbox line in brief.py — every project needs a place for what comes up and is not done now; problems/ stays for asked-tried-stuck work only.
- 2026-12-16 [base] Kit version 4 adds skills/kit-update.md, triggered by "update the kit" (named in METHOD.md): an on-demand update as one pull request with CI and a plain-words summary — owners ask in everyday words instead of waiting for the weekly run; the trigger says "kit", not "repo", so non-technical people can use it.
