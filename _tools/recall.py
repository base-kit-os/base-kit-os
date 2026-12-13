# Copyright 2026 Ricardo Diaz (this adaptation). Original: mote by Sahil Lavingia, MIT (_tools/LICENSE-mote).
# SPDX-License-Identifier: Apache-2.0 AND MIT (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""recall.py — search the repo instead of loading it (principle 4: minimum sufficient context).

Prints the lines around the best matches for a few words, never a file whole. Each file shown
starts with its head (the text before its first empty line), so a fragment says what it is part of.
Then read on from the line it names, only as far as the task needs.

Run from the repo root:  python -I _tools/recall.py <words>        (Windows: py -I _tools/recall.py <words>)
Options:  --limit N  (fragments, default 5)   --all  (also search _archive/ folders)
Matching ignores case and accents, so "decisión" finds "decision". Words of 2 letters or fewer are ignored.
Standard library only. Read-only. Exit 0 with matches, 1 with none.

Adapted from mote's recall (Sahil Lavingia, MIT license, `LICENSE-mote`): https://github.com/slavingia/mote
Changes: pure Python instead of grep (runs on Windows), accent folding, skips _archive/ unless --all.
"""
import re
import sys
import unicodedata
from pathlib import Path

BEFORE, AFTER, HEAD, WIDTH = 2, 6, 400, 1200  # lines before/after a hit, max chars of a file head and of a fragment
SKIP_DIRS = {".git", "node_modules", "__pycache__"}


def fold(text):
    """Lowercase without accents, so Spanish and English spellings meet."""
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()


def terms_of(query):
    return sorted({t for t in re.findall(r"\w+", fold(query)) if len(t) > 2})


def windows(lines, terms):
    """(first, last) line indexes around hits; hits close together merge into one window."""
    start = end = None
    for n, line in enumerate(lines):
        if any(t in fold(line) for t in terms):
            if start is not None and n - BEFORE > end:
                yield start, end
                start = None
            start = max(0, n - BEFORE) if start is None else start
            end = min(len(lines) - 1, n + AFTER)
    if start is not None:
        yield start, end


def recall(root, query, limit=5, archive=False):
    root = Path(root)
    terms = terms_of(query)
    if not terms:
        return ""
    hits = []
    for p in sorted(root.rglob("*.md")):
        parts = p.relative_to(root).parts
        if SKIP_DIRS.intersection(parts) or (not archive and "_archive" in parts):
            continue
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for start, end in windows(lines, terms):
            low = fold("\n".join(lines[start:end + 1]))
            has = [t for t in terms if t in low]
            density = sum(low.count(t) for t in has) / (1 + len(low) / 1000)
            hits.append((-len(has), -density, p.relative_to(root).as_posix(), start, end, lines))
    out, last = [], None
    for _, _, name, start, end, lines in sorted(sorted(hits)[:limit], key=lambda h: (h[2], h[3])):  # reading order
        if name != last:
            head = "\n".join(lines).split("\n\n")[0].strip()[:HEAD]
            out.append(f"## {name}" + (f"\n{head}" if start else ""))  # a fragment from the top already holds the head
            last = name
        chunk = "\n".join(lines[start:end + 1]).strip()
        out.append(f"[{name}:{start + 1}]\n{chunk[:WIDTH]}{' ...' if len(chunk) > WIDTH else ''}")
    return "\n\n".join(out)


def main(argv):
    limit, archive, words = 5, False, []
    it = iter(argv)
    for a in it:
        if a == "--limit":
            limit = int(next(it, "5"))
        elif a == "--all":
            archive = True
        else:
            words.append(a)
    if not words:
        print(__doc__.strip().splitlines()[0])
        print("usage: python -I _tools/recall.py [--limit N] [--all] <words>")
        return 2
    found = recall(".", " ".join(words), limit, archive)
    print(found or "nothing found")
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
