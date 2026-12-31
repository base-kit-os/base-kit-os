# One entry for several projects

Let the owner ask for everything in one place: the OS receives the request, writes it down as a task, sends it to the project that does that work and follows it to the end. Optional: an OS uses it from the day the owner sets it up ("Set it up", below).

## When to use it
- The owner has several projects below one OS and wants to ask in one place, or keeps asking where something goes.
- A request reaches the OS and another project does that work.
- Not worth it with one or two projects, or before the OS keeps its tasks as issues (`skills/tasks-in-github.md`): set that up first.

## The five rules
1. **The area decides the project; nobody guesses.** Each area of `inbox/categories.md` belongs to one project, in the table of `_meta/routing.md`. A request that touches two projects is two tasks.
2. **Every request is a task of the OS**, also when another project does it, so there is one list to look at. This replaces, for these requests, the line of `skills/tasks-in-github.md` that puts a task in the repo it belongs to. Small follow-ups that a project finds for itself stay in its own `inbox/`.
3. **A yes does not travel.** The task lets a project do work that can be undone. A one-way door (`METHOD.md`) needs the owner's yes in the chat of the project that will do it, even if the owner already said yes in the OS.
4. **The rules live in the repos; a message is only a notice.** A message between projects may ask the owner for permission each time, or be blocked. So each project has these rules in its `_meta/project.md`, and the task holds all it needs. If the message does not arrive, the owner says "do task 12" in that project and nothing is lost. A blocked message is reported, never sent another way.
5. **The OS does not do the project's work.** It records, sends, follows and reports.

## How a request travels
1. The owner asks in the OS. The agent reads `_meta/routing.md` and names the project. No area fits: ask the owner once, and add the area.
2. It creates the task with its area and its explanation (`tasks.py add`), and gives the owner the link.
3. It tells the project in a short message: the task's link and one line of what is asked.
4. The project works in its own repo. Its pull request says `Closes acme/acme-os#12`; with nothing to merge, it proves the result and runs `python -I _tools/tasks.py --repo acme/acme-os done 12`.
5. If it needs the owner: `python -I _tools/tasks.py --repo acme/acme-os wait 12 answer|approval|review "Question? [The thing](https://…)"`.
6. The OS reads the list and tells the owner what is done, what has not moved and what waits for them.

## Set it up
1. **Read before dividing.** Read the `AGENTS.md` of every active repo in `_meta/projects.md`: what it does, its folders, its one-way doors. List what two projects claim and what none does.
2. **The owner settles each overlap:** one owner per kind of work, with your recommendation. Do not write a guess as if it were decided.
3. **Write `_meta/routing.md`** in the OS, with one row per project and every area of `inbox/categories.md` in exactly one row:

```
| Area of the task | Project | Works in | Gets | Does not get |
|---|---|---|---|---|
| `shop` | acme-shop | `acme/acme-shop` | Pages, checkout, apps | Prices, ads |
| `os`, `other` | acme-os | this repo | Goals, methods | Work that belongs to one project |
```

   A project with no repo gets a row too: it writes its result in a comment of the task. Add the file to the folder map of `AGENTS.md`.
4. **Write the rules in each project**, in `_meta/project.md`, one pull request per repo:

```
- **Requests from the OS:** they arrive as tasks of `acme/acme-os`. Read the task whole before starting; a one-way door needs the owner's yes in this chat.
- **Close or ask:** the pull request says `Closes acme/acme-os#N`, or `tasks.py --repo acme/acme-os done N` with the proof; to ask the owner, `wait N`.
- **Who does what:** the table is `_meta/routing.md` of `acme/acme-os`. Work of another project is not done here: say which one does it.
```

5. **Fix what contradicts the table** in each repo's `AGENTS.md` and folder notes, in the same pull request.
6. **Try it with one real, small task** that can be undone, from the request to the close, before telling every project.

## Done when
- Every area is in one row of `_meta/routing.md`, and every active project has the three rules on `main`.
- One real task made the trip: asked in the OS, answered by its project in the task, with no copying by the owner.
