# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""tasks.py — the owner's task list as GitHub issues: one issue per task, in the repo it belongs to.

The rules and the shape of a task are in skills/tasks-in-github.md. Needs the GitHub CLI (`gh`) signed in with
permission on the repo's issues; it only calls `gh api`. The repo is the `origin` of the current folder, or --repo.

  python -I _tools/tasks.py list                         open tasks, by stage; says which ones lack an explanation
  python -I _tools/tasks.py add "Order the boxes" --serves O4 --area ops --stage now --who Ana --source Ana --detail "What it is, why, done when, links"
  python -I _tools/tasks.py day 12 2026-12-30            schedule it ("-" removes the day)
  python -I _tools/tasks.py done 12                      close it as completed
  python -I _tools/tasks.py drop 12                      close it as not planned
  python -I _tools/tasks.py wait 12 approval "Do I publish the page? [The page](https://…)"
                                                         ask the owner something the task cannot go on without: answer, approval or review
  python -I _tools/tasks.py wait 12 review "Is it right? [The image](https://…)" --proof "point => how it was checked" --fails "point => what is wrong"
                                                         a review needs every point of the card's "Done when", each with its proof
  python -I _tools/tasks.py resume 12                    the answer was read: it goes to a comment and the card is clean again
  python -I _tools/tasks.py setup                        create the labels, once per repo (safe to repeat)
  python -I _tools/tasks.py from-inbox plan.json         move inbox lines to tasks: only says what it would do
  python -I _tools/tasks.py from-inbox plan.json --yes   does it, and removes each line from inbox/inbox.md

The words the script writes in a card are in English or in Spanish, the language of that card's headings.
Today is the day in the zone named by a `Time zone: Area/City` line of _meta/project.md; without it, in UTC.
Standard library only.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
import zoneinfo
from pathlib import Path

LABEL, STAGES = "task", ("now", "next", "later")
SERVES = re.compile(r"^([GOS]\d+|[MV])$")
LINE = re.compile(r"^- (\d{4}-\d\d-\d\d) \[([a-z0-9]+|\?)\] \((task|idea|follow-up)\) (.+)$")
COLORS = {LABEL: "1d76db", "stage:now": "b60205", "stage:next": "fbca04", "stage:later": "c5def5"}


def gh(path, method="GET", body=None):
    cmd = ["gh", "api", path, "-X", method] + (["--input", "-"] if body is not None else [])
    r = subprocess.run(cmd, input=json.dumps(body) if body is not None else None, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit(f"GitHub said no to {method} {path}: {(r.stderr or r.stdout).strip()[:300]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def repo_of(url):
    m = re.search(r"([\w.-]+/[\w.-]+?)(?:\.git)?/?$", url.strip())
    if not m:
        raise SystemExit("No GitHub repo found: pass --repo owner/name")
    return m.group(1)


WAITS = ("answer", "approval", "review")
REVIEW = re.compile(r"^\*\*(?:Review|Revisión):\*\*[ \t]*\n(?:[ \t]*\n)?(?:- \[[ x]\] .*(?:\n|$))+\n?", re.M)


def pages(repo, query):
    """Every page: a list cut short would look complete."""
    out, page = [], 1
    while True:
        got = gh(f"repos/{repo}/issues?{query}&per_page=100&page={page}")
        out += got
        if len(got) < 100:
            return out
        page += 1


def field(body, key):
    m = re.search(rf"^- {key}:[ \t]*(.*?)[ \t]*\r?$", body or "", re.M)
    return m.group(1) if m else ""


def with_field(body, key, value):
    """Change one line of the card and leave the rest as it was; an empty value removes the line."""
    body, line = body or "", f"- {key}: {value}"
    m = re.search(rf"^- {key}:[ \t]*(.*?)[ \t]*\r?$", body, re.M)
    if not value:
        return body[:m.start()] + re.sub(r"^\n", "", body[m.end():]) if m else body
    if m:
        return body[:m.start()] + line + body[m.end():]
    gap = "\n" if body and not re.match(r"- \w+:", body) else ""
    return f"{line}\n{gap}{body}"


def card(title, serves, who, source, area="", stage="", day="", detail=""):
    title = " ".join(title.split())
    if not 0 < len(title) <= 200:
        raise SystemExit(f"The title needs 1 to 200 characters, put the rest in the detail: {title[:60]}")
    if not SERVES.match(serves) and serves != "?":
        raise SystemExit(f"What it serves is an id such as O4, S5, G1, M or V, not: {serves}")
    if stage and stage not in STAGES:
        raise SystemExit(f"The stage is one of {', '.join(STAGES)}, not: {stage}")
    if day:
        datetime.date.fromisoformat(day)
    lines = [("Serves", serves), ("Responsible", who), ("Day", day), ("Source", source)]
    body = "".join(f"- {k}: {v}\n" for k, v in lines if v) + (f"\n{detail}\n" if detail else "")
    return {"title": title, "body": body, "labels": [LABEL] + [f"area:{area}"] * bool(area) + [f"stage:{stage}"] * bool(stage)}


def explained(body):
    """Whether somebody who was not there can understand the card: a text of its own, or a link."""
    text = re.sub(r"^\s*(- \w+:.*(\n|$))+", "", (body or "").replace("\r", "")).split("\n---\n_Generated by")[0]
    text = re.sub(r"^From the inbox, .*$", "", text, flags=re.M).strip()
    return len(text) >= 80 or "https://" in text


def add(repo, new):
    if not explained(new["body"]):
        raise SystemExit("The task needs its explanation in --detail: what it is, why it matters, when it is done, and links (skills/tasks-in-github.md)")
    if any(i["title"] == new["title"] for i in pages(repo, f"labels={LABEL}&state=open")):
        raise SystemExit(f"There is already an open task with that text: {new['title']}")
    return gh(f"repos/{repo}/issues", "POST", new)


def one(repo, num):
    i = gh(f"repos/{repo}/issues/{num}")
    if "pull_request" in i or LABEL not in [x["name"] for x in i["labels"]]:
        raise SystemExit(f"#{num} is not a task")
    return i


def today(root="."):
    path, zone = Path(root) / "_meta" / "project.md", datetime.timezone.utc
    m = re.search(r"^(?:- )?(?:\*\*)?Time zone:(?:\*\*)?[ \t]*([\w/+-]+)", path.read_text(encoding="utf-8"), re.M) if path.exists() else None
    if m:
        try:
            zone = zoneinfo.ZoneInfo(m.group(1))
        except (zoneinfo.ZoneInfoNotFoundError, ValueError):
            raise SystemExit(f"_meta/project.md names a time zone this computer does not know: {m.group(1)}")
    return datetime.datetime.now(zone).date().isoformat()


def words(body):
    """The words this script writes, in the language of the card's own headings."""
    if re.search(r"^\*\*(Qué es|Lista cuando):", body or "", re.M):
        return dict(review="Revisión", question="Pregunta", answer="Respuesta", none="sin respuesta, la pregunta se retiró")
    return dict(review="Review", question="Question", answer="Answer", none="no answer, the question was withdrawn")


def points(texts, ok):
    """`point => proof` in its two parts: a point with no proof was not checked."""
    out = []
    for t in texts:
        point, _, proof = " ".join(t.split()).partition(" => ")
        if not point.strip() or not proof.strip():
            raise SystemExit(f'Each point says how it was checked, as "point => proof": {t}')
        out.append(f"- [{'x' if ok else ' '}] {point.strip()} => {proof.strip()}")
    return out


def waiting(body, kind, question, proof=(), fails=(), day=""):
    """The card with its question for the owner and, in a review, each point with its proof."""
    question, rows = " ".join(question.split()), points(proof, True) + points(fails, False)
    if kind not in WAITS or not question or len(question) > 500:
        raise SystemExit(f"Say {', '.join(WAITS)} and a question of up to 500 characters")
    if field(body, "Waiting") and not field(body, "Answered"):
        raise SystemExit(f"It is already waiting for the owner: {field(body, 'Waiting')}. Run resume first if that question no longer holds")
    if field(body, "Answered"):
        raise SystemExit(f"The owner answered and nobody read it: {field(body, 'Answered')}. Run resume first")
    if (kind == "review") != bool(rows):
        raise SystemExit("A review needs --proof or --fails for each point of the card" if kind == "review" else "Only a review has points")
    if kind == "review" and not re.search(r"^\*\*(Done when|Lista cuando):\*\*", body or "", re.M):
        raise SystemExit('The card does not say when it is done ("Done when" or "Lista cuando"): write it before asking for a review')
    body = with_field(REVIEW.sub("", (body or "").replace("\r", "")), "Waiting", f"{day or today()} {kind} {question}")
    if not rows:
        return body
    text, sign, tail = body.partition("\n---\n_Generated by")
    return f"{text.rstrip()}\n\n**{words(text)['review']}:**\n" + "\n".join(rows) + "\n" + sign + tail


def resumed(body):
    """The card without its question, and what is kept of it as a comment."""
    body = (body or "").replace("\r", "")
    if not field(body, "Waiting"):
        raise SystemExit("It is not waiting for the owner")
    block, w = REVIEW.search(body), words(body)
    note = f"**{w['question']}:** {field(body, 'Waiting')}\n\n**{w['answer']}:** {field(body, 'Answered') or w['none']}" + (f"\n\n{block.group(0).strip()}" if block else "")
    return with_field(with_field(REVIEW.sub("", body), "Waiting", ""), "Answered", ""), note


def show(issues):
    name = lambda i, p: next((x["name"][len(p):] for x in i["labels"] if x["name"].startswith(p)), "")
    for stage in (*STAGES, ""):
        rows = [i for i in issues if "pull_request" not in i and name(i, "stage:") == stage]
        if rows:
            print(f"\n{stage or 'no stage'} ({len(rows)})")
        for i in rows:
            b = i["body"]
            print(f"  #{i['number']} {i['title']}  [{name(i, 'area:') or '?'}, {field(b, 'Serves') or '?'}, {field(b, 'Responsible') or '?'}{', ' + field(b, 'Day') if field(b, 'Day') else ''}]{'' if explained(b) else '  NO EXPLANATION'}")
            if field(b, "Waiting"):
                print(f"      {'ANSWERED ' + field(b, 'Answered') + ' | asked' if field(b, 'Answered') else 'WAITING FOR THE OWNER'}: {field(b, 'Waiting')}")


def labels(repo, root):
    have, page = set(), 1
    while True:
        got = gh(f"repos/{repo}/labels?per_page=100&page={page}")
        have |= {x["name"] for x in got}
        if len(got) < 100:
            break
        page += 1
    cats = root / "inbox" / "categories.md"
    areas = re.findall(r"^\| `(\w+)` \|", cats.read_text(encoding="utf-8"), re.M) if cats.exists() else []
    want = {**COLORS, **{f"area:{a}": "ededed" for a in areas}}
    for n in [n for n in want if n not in have]:
        gh(f"repos/{repo}/labels", "POST", {"name": n, "color": want[n]})
        print(f"label {n}")


def split_line(line):
    """`- date [area] (type) What → ID — source` in its parts, or None."""
    m = LINE.match(line)
    if not m:
        return None
    date, area, kind, rest = m.groups()
    rest, _, source = rest.rpartition(" — ")
    what, _, serves = rest.rpartition(" → ")
    return dict(date=date, area=area, kind=kind, what=what or rest, serves=serves if what else "?", source=source)


def plan_moves(inbox, plan):
    """Pair each entry of the plan with its line. The plan is a list of {"line": start of what the line says, and either
    "title" and "detail" (plus optional "stage", "who", "day") to make a task, or "drop": why it leaves without one}."""
    lines = [(n, split_line(x)) for n, x in enumerate(inbox.splitlines()) if x.startswith("- ")]
    moves, used = [], set()
    for p in plan:
        hit = [(n, x) for n, x in lines if x and x["what"].startswith(p["line"])]
        if len(hit) != 1 or hit[0][0] in used:
            raise SystemExit(f"{len(hit)} inbox lines start with: {p['line']}")
        if ("title" in p) == ("drop" in p):
            raise SystemExit(f"Say a title or why it is dropped: {p['line']}")
        n, x = hit[0]
        used.add(n)
        new = None
        if "title" in p:
            new = card(p["title"], x["serves"], p.get("who", ""), x["source"], "" if x["area"] == "?" else x["area"], p.get("stage", ""), p.get("day", ""), f"{p.get('detail', '')}\n\nFrom the inbox, {x['date']} ({x['kind']}): {x['what']}".strip())
            if not explained(new["body"]):
                raise SystemExit(f"The task needs its explanation in \"detail\": {p['line']}")
        moves.append((n, x, new, p.get("drop", "")))
    return moves, [x["what"] if x else "a line with another format" for n, x in lines if n not in used]


def from_inbox(repo, root, plan_file, yes):
    path = root / "inbox" / "inbox.md"
    moves, left = plan_moves(path.read_text(encoding="utf-8"), json.loads(Path(plan_file).read_text(encoding="utf-8")))
    done = {i["title"] for i in pages(repo, f"labels={LABEL}&state=all")} if yes else set()
    for n, x, new, why in moves:
        print(f"TASK  {new['title']}  {new['labels'][1:]}" if new else f"DROP  {x['what'][:90]}  ({why})")
        if not yes:
            continue
        # Already there: an earlier run was cut before removing the line
        if new and new["title"] not in done:
            gh(f"repos/{repo}/issues", "POST", new)
        keep = path.read_text(encoding="utf-8").splitlines()
        i = next(i for i, l in enumerate(keep) if (split_line(l) or {}).get("what") == x["what"])
        path.write_text("\n".join(keep[:i] + keep[i + 1:]) + "\n", encoding="utf-8")
    for w in left:
        print(f"STAYS {w[:90]}")
    print(f"\n{sum(bool(m[2]) for m in moves)} tasks, {sum(not m[2] for m in moves)} dropped, {len(left)} stay in the inbox" + ("" if yes else ". Nothing was changed: add --yes to do it"))


def main(argv=None):
    p = argparse.ArgumentParser(description="The task list in GitHub issues (skills/tasks-in-github.md)")
    p.add_argument("--repo", help="owner/name; by default the origin of this folder")
    s = p.add_subparsers(dest="do", required=True)
    s.add_parser("list")
    s.add_parser("setup")
    a = s.add_parser("add")
    a.add_argument("title")
    for k in ("serves", "who", "source"):
        a.add_argument("--" + k, required=True)
    for k in ("area", "stage", "day", "detail"):
        a.add_argument("--" + k, default="")
    d = s.add_parser("day")
    d.add_argument("num", type=int)
    d.add_argument("day")
    for k in ("done", "drop"):
        s.add_parser(k).add_argument("num", type=int)
    w = s.add_parser("wait")
    w.add_argument("num", type=int)
    w.add_argument("kind", choices=WAITS)
    w.add_argument("question")
    w.add_argument("--proof", action="append", default=[])
    w.add_argument("--fails", action="append", default=[])
    s.add_parser("resume").add_argument("num", type=int)
    f = s.add_parser("from-inbox")
    f.add_argument("plan")
    f.add_argument("--yes", action="store_true")
    o = p.parse_args(argv)
    root = Path(".").resolve()
    repo = o.repo or repo_of(subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout)
    if o.do == "list":
        show(pages(repo, f"labels={LABEL}&state=open&sort=created&direction=asc"))
    elif o.do == "setup":
        labels(repo, root)
    elif o.do == "add":
        print(add(repo, card(o.title, o.serves, o.who, o.source, o.area, o.stage, o.day, o.detail))["html_url"])
    elif o.do == "day":
        day = "" if o.day == "-" else datetime.date.fromisoformat(o.day).isoformat()
        gh(f"repos/{repo}/issues/{o.num}", "PATCH", {"body": with_field(one(repo, o.num)["body"], "Day", day)})
    elif o.do == "wait":
        gh(f"repos/{repo}/issues/{o.num}", "PATCH", {"body": waiting(one(repo, o.num)["body"], o.kind, o.question, o.proof, o.fails)})
    elif o.do == "resume":
        body, note = resumed(one(repo, o.num)["body"])
        # First the comment: if the second step fails, the question is still in the card
        gh(f"repos/{repo}/issues/{o.num}/comments", "POST", {"body": note})
        gh(f"repos/{repo}/issues/{o.num}", "PATCH", {"body": body})
        print(note)
    elif o.do in ("done", "drop"):
        one(repo, o.num)
        gh(f"repos/{repo}/issues/{o.num}", "PATCH", {"state": "closed", "state_reason": "completed" if o.do == "done" else "not_planned"})
    else:
        from_inbox(repo, root, o.plan, o.yes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
