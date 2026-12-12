"""Stage only one session's part of the shared docs (Daily Retro plan, Basheer 2026-11-29).

Progress-Archive and Backlog are written by all three sessions. This puts into
git's index only this session's sections; the working files are not changed.

  Progress-Archive-*.md: a changed or new section goes in when its heading names
    this session ("29 Nov 2026 — Plan & Chore: …"). A changed section whose
    heading names another session, or none, stays as it was at the last commit
    (a new one is left out), unless --archive names it.
  Backlog.md: headings don't name a session, so a changed or new entry goes in
    only when --backlog names it (part of its title). Never guessed.
  --whole: other files, staged as they are (handover note, plans, retro file).

It can't see who wrote a line inside a section: lines another session added
under this session's heading go in with it. Check `git diff --cached` after.

Kinds: plan (Plan & Chore 1), plan2 (Plan & Chore 2), build (Build & Test),
parallel (Build).

Usage: stage_docs.py plan|plan2|build|parallel [--whole FILE ...] [--backlog TITLE ...]
                     [--archive HEADING ...] [--dry-run] [--repo DIR]
"""
import argparse
import re
import subprocess
import sys

# Two Plan & Chore sessions can run at once (2026-12-07,
# docs/Parallel-Plan-and-Chore-Sessions-Implementation-Plan.md): session 2 heads its
# entries "(Plan & Chore 2)"; "plan" is session 1, any "Plan & Chore" not followed by a number.
SESSION_RE = {
    "plan": re.compile(r"Plan\s*(?:&|and)\s*Chore(?!\s*\d)", re.I),
    "plan2": re.compile(r"Plan\s*(?:&|and)\s*Chore\s*2\b", re.I),
    "build": re.compile(r"Build\s*(?:&|and)\s*Test", re.I),
    "parallel": re.compile(r"\bBuild\b(?!\s*(?:&|and)\s*Test)", re.I),
}
ARCHIVE_RE = re.compile(r"^docs/Progress-Archive-\d{4}-\d{2}\.md$")
BACKLOG = "docs/Backlog.md"
SPLIT = re.compile(r"(?m)^(?=#{2,3} )")


def git(repo, *args, data=None):
    return subprocess.run(["git", "-C", repo, *args], input=data, check=True, capture_output=True).stdout


def sections(text: str):
    """[(heading, text)]; the part before the first heading has heading ""."""
    out = []
    for part in SPLIT.split(text):
        if part:
            first = part.split("\n", 1)[0]
            out.append((first if first.startswith("#") else "", part))
    return out


def names(heading: str):
    return [k for k, rx in SESSION_RE.items() if rx.search(heading)]


def filter_text(kind, path, work, head, chosen):
    """(text to stage, [kept changed headings], [left-out headings], [warnings])."""
    old = dict(sections(head))
    old_parts = {t for _, t in sections(head)}
    staged, kept, left, warn = [], [], [], []
    for heading, part in sections(work):
        if part in old_parts:
            staged.append(part)  # unchanged
            continue
        title = heading.lstrip("#").strip() or "(top of file)"
        if path == BACKLOG:
            mine = any(c.lower() in title.lower() for c in chosen)
        else:
            who = names(heading)
            mine = kind in who or any(c.lower() in title.lower() for c in chosen)
            if mine and len(who) > 1:
                warn.append(f"{path}: heading names more than one session: {title[:90]}")
            if not who and not mine:
                warn.append(f"{path}: changed section names no session (add it with --archive): {title[:90]}")
        if mine:
            staged.append(part)
            kept.append(title)
        else:
            left.append(title)
            if heading in old:
                staged.append(old[heading])  # keep the committed version
    # Sections removed from the working file: drop one only when it is this session's.
    work_heads = {h for h, _ in sections(work)}
    prev = None
    for heading, part in sections(head):
        if heading and heading not in work_heads:
            title = heading.lstrip("#").strip()
            named = any(c.lower() in title.lower() for c in chosen)
            if named or (path != BACKLOG and kind in names(heading)):
                kept.append(f"{title} (removed)")
            else:
                left.append(f"{title} (removal)")
                at = next((i + 1 for i, s in enumerate(staged) if prev is not None and s.split("\n", 1)[0] == prev), len(staged))
                staged.insert(at, part)  # stays where it was
        prev = heading
    text = "".join(staged)
    if text and not text.endswith("\n"):
        text += "\n"
    return text, kept, left, warn


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("kind", choices=sorted(SESSION_RE))
    p.add_argument("--whole", nargs="*", default=[])
    p.add_argument("--backlog", nargs="*", default=[])
    p.add_argument("--archive", nargs="*", default=[])
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--repo", default=".")
    a = p.parse_args(argv)
    repo = git(a.repo, "rev-parse", "--show-toplevel").decode().strip()

    already = git(repo, "diff", "--cached", "--name-only").decode().strip()
    if already:
        sys.exit("Stopped: something is already staged:\n" + already)

    changed = git(repo, "diff", "--name-only").decode().split()
    changed += git(repo, "ls-files", "--others", "--exclude-standard", "docs").decode().split()
    shared = [f for f in changed if ARCHIVE_RE.match(f) or f == BACKLOG]

    for path in a.whole:
        if path in shared:
            sys.exit(f"Stopped: {path} is shared; it is filtered, not staged whole.")
    if a.whole and not a.dry_run:
        git(repo, "add", "--", *a.whole)
    for path in a.whole:
        print(f"whole: {path}")

    for path in shared:
        with open(f"{repo}/{path}", encoding="utf-8", newline="") as fh:
            work = fh.read().replace("\r\n", "\n")
        try:
            head = git(repo, "show", f"HEAD:{path}").decode("utf-8").replace("\r\n", "\n")
        except subprocess.CalledProcessError:
            head = ""
        chosen = a.backlog if path == BACKLOG else a.archive
        text, kept, left, warn = filter_text(a.kind, path, work, head, chosen)
        for t in kept:
            print(f"in:       {path}: {t[:100]}")
        for t in left:
            print(f"left out: {path}: {t[:100]}")
        for w in warn:
            print(f"WARNING:  {w}")
        if not a.dry_run and kept:
            blob = git(repo, "hash-object", "-w", "--stdin", f"--path={path}", data=text.encode("utf-8"))
            git(repo, "update-index", "--add", "--cacheinfo", f"100644,{blob.decode().strip()},{path}")
    if not a.dry_run:
        print(git(repo, "diff", "--cached", "--stat").decode(), end="")


if __name__ == "__main__":
    main()
