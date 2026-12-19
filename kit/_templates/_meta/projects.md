# Linked projects

Reporting is a tree. Each repo reports to **one** repo above it and reviews only the repos directly below it, so a person or agent working on a repo never needs access to the levels above.

| Level | Reports to | Lists here |
|---|---|---|
| **Personal OS** (the owner's top repo) | nobody (`Reports to: none`) | the owner's own projects and the OS of each client |
| **Client OS** (one per client) | the personal OS, with one summary a week | that client's projects |
| **Project** | its OS: the client's OS for a client project, the personal OS for the owner's own | nothing (empty table) |

The weekly review (`skills/weekly-review.md`) reads the inbox and weekly report (`reports/README.md`) of each repo in the table, checks that its kit version is current and sends each its priorities back. A client OS row stands for all that client's projects: its weekly report carries a projects summary written by the client OS's own review, never the detail of each project. Never list a client's projects in the personal OS. `Responsible` is who answers that repo's weekly report questions.

`Status` is `active` or `inactive`. An inactive repo stays in the table but is skipped by the weekly review (inbox, report, kit version, priorities), by the projects summary and by "update the kit in all my projects", until the owner writes `active` again; then the next kit update brings it current. A row with no status counts as active.

Reports to: [[PENDING: owner/repo of the repo above this one (a client project names its client's OS, never the personal OS); "none" if this is the personal OS]]

| Repo | What it is | Goal it serves | Responsible | Inbox reviewed here | Status |
|---|---|---|---|---|---|
