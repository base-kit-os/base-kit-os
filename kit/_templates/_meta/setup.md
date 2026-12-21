# Setup answers

The owner's answers to the setup interview (`skills/project-setup.md`, step 2), one per line, so a script fills the files instead of a model: `python -I _tools/setup.py` writes them into `AGENTS.md`, `_meta/project.md`, `_claude-project/INSTRUCTIONS.md` and the "Reports to:" line of `_meta/projects.md`. It only replaces `[[PENDING` placeholders, never text already written. Leave a value empty when the owner has not answered: it stays `[[PENDING`. This project owns this file.

- `level`: `personal-os`, `client-os`, `project` or `client-project`
- `reports_to`: `none` for a personal OS; otherwise the `owner/repo` of the OS above (a client's project names its client's OS)
- `folder` and `rule` may repeat: one line per project folder (`` `path/` | what it holds | when to read it ``) and per project rule

level:
reports_to:
owner:
project_name:
what:
serves:
files_language:
chat_language:
repo:
claude_project:
prioritize_with:
one_way_doors:
folder:
rule:
