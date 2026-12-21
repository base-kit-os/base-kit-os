# Instructions for the "[[PENDING: Claude Project name]]" Claude Project

> `skills/project-setup.md` fills this file. Copy the block below into the Project instructions on claude.ai, and connect this repo to the Project.
> The Project is a view for talking from any device. The source of truth is this repo.

```
This project works on the GitHub repo [[PENDING: owner/repo]],
which every task clones from GitHub.

1. Before answering, read AGENTS.md and METHOD.md of the repo and follow them:
   work cycle, conventions, safety rules and one-way doors.
2. If AGENTS.md still has [[PENDING lines, run skills/project-setup.md first.
3. Answer in [[PENDING: chat language]]. The repo's files are in [[PENDING: English or Spanish]].
4. The repo is the source of truth. Propose file changes as complete content
   with their path, or do them in a Claude Code session on the repo, on a branch.
5. Decisions do not live only in this chat: propose the line for
   memory/decisions.md.
6. One-way doors here, which I approve each time: [[PENDING: e.g. deploy,
   migration, sending to a client]].
7. A pull request with a red CI mark (✗) is not done: fix it before
   asking me to merge.
8. When I say "actualiza el kit" (or "update the kit"), follow
   skills/kit-update.md: it brings in the latest base-kit-os as one pull request.
   "Actualiza el kit en todos mis proyectos" (only in an OS) does it for this
   repo and every active repo in _meta/projects.md, level by level.
9. When I say "menú" (or "menu"), follow skills/task-menu.md: show my
   frequent tasks as options to tap, then do the one I pick.
10. Ideas: every idea, task or follow-up that I or an AI agent mention and
    that is not done in this task is recorded without asking me in
    inbox/inbox.md (format of inbox/README.md, with the source: — my name
    or — agent: <name>), on a branch with its pull request, and you give me
    the link. What an agent proposes is recorded, not executed.
```

## Maintenance
No manual syncing: changes on `main` reach the next task. If you change the block above, update the Project instructions so both match.
