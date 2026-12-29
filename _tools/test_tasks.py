# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""test_tasks.py — proves tasks.py writes and reads the card, changes one line only, and moves the inbox without losing or repeating.

Run from the repo root:  python -I _tools/test_tasks.py
GitHub is simulated in memory and the inbox is a temp folder: nothing real is touched.
"""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True  # keep the repo clean of __pycache__
sys.path.insert(0, str(Path(__file__).parent))
import tasks  # noqa: E402

INBOX = """# Inbox

- 2026-12-16 [shop] (task) Fix the size → O5 — Ana, call
- 2026-12-17 [os] (idea) Rename a folder → ? — agent: Claude
- 2026-12-18 [shop] (task) Write the returns SOP → O3 — Ana
"""
PLAN = [{"line": "Fix the", "title": "Correct the size", "stage": "next", "who": "Ana", "detail": "**What it is:** see https://shop.test/x"}, {"line": "Write the returns", "drop": "done: PR 3"}]
CASES = []


def case(fn):
    CASES.append(fn)
    return fn


class GitHub:
    """Issues and labels of one repo, and every write it got."""

    def __init__(self, issues=(), fail_at=0):
        self.issues, self.labels, self.writes, self.fail_at = list(issues), [], [], fail_at

    def __call__(self, path, method="GET", body=None):
        if method != "GET":
            self.writes.append((method, path, body))
            if len(self.writes) == self.fail_at:
                raise SystemExit("cut")
        if "/labels" in path:
            if method == "POST":
                self.labels.append(body["name"])
            return [{"name": n} for n in self.labels] if "page=1" in path else []
        if method == "POST":
            self.issues.append({**body, "number": len(self.issues) + 1, "html_url": "url", "labels": [{"name": n} for n in body["labels"]]})
            return self.issues[-1]
        if "issues?" in path:
            page = int(path.rsplit("page=", 1)[1])
            return self.issues[(page - 1) * 100:page * 100]
        hit = next(i for i in self.issues if i["number"] == int(path.rsplit("/", 1)[1]))
        hit.update(body or {})
        return hit


def stops(fn, *args):
    try:
        fn(*args)
    except (SystemExit, ValueError):
        return True
    return False


def move(git, yes, root, plan=PLAN):
    tasks.gh, out = git, io.StringIO()
    (root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    with contextlib.redirect_stdout(out):
        tasks.from_inbox("o/r", root, root / "plan.json", yes)
    return out.getvalue()


def folder():
    root = Path(tempfile.mkdtemp())
    (root / "inbox").mkdir()
    (root / "inbox" / "inbox.md").write_text(INBOX, encoding="utf-8")
    return root


@case
def card_has_its_lines_and_labels():
    c = tasks.card("Buy  boxes", "O4", "Ana", "Ana", "shop", "now", "2026-12-30", "Detail")
    assert c == {"title": "Buy boxes", "body": "- Serves: O4\n- Responsible: Ana\n- Day: 2026-12-30\n- Source: Ana\n\nDetail\n", "labels": ["task", "area:shop", "stage:now"]}, c
    for bad in (("", "O4", "", ""), ("x" * 201, "O4", "", ""), ("x", "sales", "", ""), ("x", "O4", "", "", "", "soon"), ("x", "O4", "", "", "", "", "2026-02-31")):
        assert stops(tasks.card, *bad), bad


@case
def one_line_changes_and_the_rest_stays():
    body = "- Serves: O4\r\n- Day: 2026-12-30\n\nText\n- Day: of the text"
    assert tasks.with_field(body, "Day", "2027-01-02") == body.replace("2026-12-30", "2027-01-02")
    assert tasks.with_field(body, "Day", "") == body.replace("- Day: 2026-12-30\n", "")
    assert tasks.field(tasks.with_field("Only text", "Day", "2027-01-02"), "Day") == "2027-01-02"
    assert tasks.with_field(None, "Day", "") == ""


@case
def reads_every_page():
    tasks.gh = GitHub([{"number": n} for n in range(250)])
    assert len(tasks.pages("o/r", "labels=task")) == 250


@case
def does_not_touch_an_issue_that_is_not_a_task():
    tasks.gh = GitHub([{"number": 1, "labels": [{"name": "bug"}]}, {"number": 2, "labels": [{"name": "task"}], "pull_request": {}}])
    assert stops(tasks.one, "o/r", 1) and stops(tasks.one, "o/r", 2)


@case
def moving_only_shows_until_yes():
    root, git = folder(), GitHub()
    out = move(git, False, root)
    assert "1 tasks, 1 dropped, 1 stay" in out and "Nothing was changed" in out, out
    assert not git.writes and (root / "inbox" / "inbox.md").read_text(encoding="utf-8") == INBOX


@case
def moving_creates_removes_and_keeps_the_rest():
    root, git = folder(), GitHub()
    move(git, True, root)
    left = (root / "inbox" / "inbox.md").read_text(encoding="utf-8")
    assert left == "# Inbox\n\n- 2026-12-17 [os] (idea) Rename a folder → ? — agent: Claude\n", left
    assert len(git.issues) == 1 and "- Serves: O5\n- Responsible: Ana\n- Source: Ana, call\n" in git.issues[0]["body"], git.issues
    assert "Fix the size" in git.issues[0]["body"]


@case
def a_cut_run_does_not_repeat_a_task():
    root, git = folder(), GitHub()
    move(git, True, root)
    (root / "inbox" / "inbox.md").write_text(INBOX, encoding="utf-8")  # as if it stopped before removing the lines
    move(git, True, root)
    assert len(git.issues) == 1 and "Fix the size" not in (root / "inbox" / "inbox.md").read_text(encoding="utf-8")
    root, git = folder(), GitHub(fail_at=1)
    assert stops(move, git, True, root) and (root / "inbox" / "inbox.md").read_text(encoding="utf-8") == INBOX


@case
def a_plan_that_does_not_match_stops_before_writing():
    for plan in ([{"line": "Nothing like it", "title": "x"}], [{"line": "", "title": "x"}], [{"line": "Fix the"}], PLAN[:1] * 2, [{"line": "Fix the", "title": "x", "detail": "https://shop.test", "stage": "soon"}], [{"line": "Fix the", "title": "x"}]):
        git = GitHub()
        assert stops(move, git, True, folder(), plan) and not git.writes, plan


@case
def setup_creates_only_missing_labels():
    root, git = folder(), GitHub()
    (root / "inbox" / "categories.md").write_text("| `shop` | x |\n", encoding="utf-8")
    git.labels, tasks.gh = ["task"], git
    with contextlib.redirect_stdout(io.StringIO()):
        tasks.labels("o/r", root)
        tasks.labels("o/r", root)
    assert sorted(git.labels) == ["area:shop", "stage:later", "stage:next", "stage:now", "task"], git.labels


@case
def a_task_needs_its_explanation():
    git = tasks.gh = GitHub()
    for detail in ("", "Fix it", "From the inbox, 2026-12-16 (task): " + "the same title in another language " * 5):
        assert stops(tasks.add, "o/r", tasks.card("Fix", "O4", "Ana", "Ana, https://chat.test", detail=detail)) and not git.writes, detail
    for detail in ("See https://shop.test/x", "What it is and why it matters. " * 4):
        tasks.add("o/r", tasks.card(detail[:9], "O4", "Ana", "Ana", detail=detail))
    assert len(git.issues) == 2
    assert not tasks.explained("- Serves: O4\n\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_") and not tasks.explained(None)


@case
def a_question_for_the_owner():
    card = "- Serves: O4\n- Source: Ana\n\n**Qué es:** algo\n\n**Lista cuando:** se ve bien\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_\n"
    got = tasks.waiting(card, "review", "¿Queda  bien? [La imagen](https://x.test/a)", ["El marco es el real => foto 2"], ["El texto se lee => muy pequeño"], "2026-12-29")
    assert "- Waiting: 2026-12-29 review ¿Queda bien? [La imagen](https://x.test/a)\n" in got and got.endswith("_Generated by [Claude Code](https://claude.ai/code)_\n"), got
    assert "**Revisión:**\n- [x] El marco es el real => foto 2\n- [ ] El texto se lee => muy pequeño\n" in got
    # Without proof, without points, without «Lista cuando» or with a question still open, it does not go to the owner
    for args in ((card, "review", "¿Bien?"), (card, "review", "¿Bien?", ["El marco"]), (card, "review", "¿Bien?", ["El marco => "]), ("- Serves: O4\n", "review", "¿Bien?", ["a => b"]), (card, "answer", "¿Bien?", ["a => b"]), (card, "answer", " "), (got, "answer", "¿Otra?")):
        assert stops(tasks.waiting, *args), args
    done = tasks.with_field(got, "Answered", "2026-12-30 changes: el tercero")
    assert stops(tasks.waiting, done, "answer", "¿Otra?")
    body, note = tasks.resumed(done)
    assert body.strip() == card.strip().replace("\n\n---", "\n\n---") and "changes: el tercero" in note and "- [ ] El texto se lee" in note, body
    assert stops(tasks.resumed, card)
    assert tasks.with_field(tasks.waiting(card, "answer", "¿Sí?", day="2026-12-29"), "Waiting", "") == card


@case
def writes_in_the_language_of_the_card():
    card = "- Serves: O4\n\n**What it is:** a page\n\n**Done when:** it opens\n"
    got = tasks.waiting(card, "review", "Is it right?", ["It opens => opened on a phone"], day="2026-12-29")
    assert "**Review:**\n- [x] It opens => opened on a phone\n" in got, got
    body, note = tasks.resumed(got)
    assert body.strip() == card.strip() and note.startswith("**Question:** 2026-12-29 review Is it right?\n\n**Answer:** no answer"), note


@case
def today_is_the_day_of_the_repo():
    root = folder()
    assert tasks.today(root) == tasks.datetime.datetime.now(tasks.datetime.timezone.utc).date().isoformat()
    (root / "_meta").mkdir()
    for zone, ok in (("Etc/GMT+12", True), ("Etc/GMT-14", True), ("Nowhere/City", False)):
        (root / "_meta" / "project.md").write_text(f"# Project\n\nTime zone: {zone}\n", encoding="utf-8")
        if ok:
            assert tasks.today(root) == tasks.datetime.datetime.now(tasks.zoneinfo.ZoneInfo(zone)).date().isoformat(), zone
        else:
            assert stops(tasks.today, root), zone


@case
def finds_the_repo():
    for url in ("https://github.com/o/r.git", "git@github.com:o/r.git", "http://proxy/git/o/r"):
        assert tasks.repo_of(url) == "o/r", url


if __name__ == "__main__":
    failed = 0
    for fn in CASES:
        try:
            fn()
        except AssertionError as e:
            failed += 1
            print(f"FAIL {fn.__name__}: {e}")
    print(f"{len(CASES) - failed}/{len(CASES)} pass")
    sys.exit(1 if failed else 0)
