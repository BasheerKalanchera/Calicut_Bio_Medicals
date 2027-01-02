---
name: progress-update
description: Write a plain-language summary of one day's progress on Cabio
  Sales OS for Basheer to paste into their personal journal. Use when
  Basheer types /progress-update (optionally with a date).
---

# Daily progress entry

For Basheer's personal journal, to see the project's day-by-day progress.

## Never
- Look for, open, ask about or write to the journal. Basheer pastes the
  entry in themselves.
- Save the entry anywhere in the project, or send it to anyone.

## Which day
- The date given; otherwise yesterday. If nothing was done that day, use
  the last day with work and say so.

## Gather (all sessions, read-only; say so in one line first)
1. Commits for that day. A docs batch belongs to the day in its title,
   whenever it was committed: include a later batch titled for this day, and
   leave out one titled for an earlier day. If its title has no day, go by
   the dates of the archive entries it adds. Other commits go by their
   commit date. (Basheer, 1 Jan 2027)
2. Entries headed with that day in the month's progress archive, committed
   or not. An entry headed with another day is never that day's work.
3. Each session's handover note. If it has moved on to a later day, use the
   version in that day's docs batch (`git show <commit>:<note>`), or the
   archive if there is none, so "Still open / next" shows how things stood
   at the end of that day.
Before writing, check that every archive entry for the day is covered,
including chores (backup, checks, tidy-up, retros). Commits alone miss them.

Read before writing (Basheer, 6 Dec): every line comes from the archive
entry, or the document an item points to (Backlog entry, plan, rule),
read in full. Never write a line from a commit title alone. If what an
item means or why it matters isn't clear, open its source before writing
it. (5 Dec entry: a Backlog entry described from a commit title as "a
table of who can do what"; it was really a check of where each business
rule is enforced.)

## The entry
Markdown in one box, ready for Google Docs "Paste from Markdown" (Basheer,
6 Dec): `## <date>` heading, then the one-sentence summary, `###` per
session, bold group headings (`**Plans and decisions**`), `- ` bullets.
A long item may be a short main point with indented sub-bullets (four
spaces) for its details; still one topic per bullet. Below the box, the
first time in a session, remind him: Tools → Preferences → "Enable
Markdown", then Edit → Paste from Markdown. No technical names, file
names or commit codes. Start with the date and a one-line summary of
the day.

Group by session (Plan & Chore, Build & Test, Build), dropping a session
that did nothing that day. Under each, one line per item. When a session
did a lot, sort its items under these headings, dropping empty ones:
1. App work (each item says how far it got: built, tested, or moved to
   UAT)
2. Plans and decisions (including test plans written)
3. Other work and chores (meeting preparation, team queries, backup,
   checks, messages, retros, and anything skipped)
End with "Still open / next" for the whole day.

About 20 lines in all. One line per item; never repeat an item under two
headings. Only what was worked on that day. The list of everything pending is a
separate skill, not built yet (Backlog "What is pending skill").

## How it reads (Basheer, 3 Dec)
- The opening summary is one sentence: the day's two or three main results.
- One topic, one line. Everything about it goes there, even when it
  touches two headings; put it under the heading that fits best.
- Steps of one piece of work (review, fixes, test) form one line that ends
  with how far it got.
- A decision goes on the line of the work it belongs to. It gets its own
  line only when no other work on it happened that day.
- Each line starts with what was done ("Approved…", "Wrote…",
  "Finished…"), not a topic name and a colon. No three lines in a row
  starting with the same words.
- Everyday words: no screen or field labels ("switched-off type"), no
  shorthand ("Phase 2 first"). The app's names for things ("Opportunity")
  stay.
- At most one semicolon per line; more means two points: merge or cut.
- Six months from now (Basheer, 6 Dec): each line must make sense on its
  own to someone who doesn't remember the day. It says what was done and
  why it matters, and names what it refers to ("the Activity Type table
  and Marketing User Access", not "two builds"; "mistakes Basheer had to
  point out", not "corrections"). No session hand-offs or internal
  process words ("asked Plan & Chore", "mailbox", "retro" is fine).

## Check before showing
Re-read the draft against every rule in "How it reads" and "Truthfulness",
line by line, and fix what fails. Then check that every number is in the
sources and every archive entry for the day is covered. Show only the
checked version; no list of what was fixed unless Basheer asks.

Cold reader (Basheer, 6 Dec): then give the draft, and nothing else (no
sources, no conversation), to a fresh agent (Agent tool, general-purpose)
with this task: "This is one day's entry in a project owner's journal,
to be read six months from now by its owner, Basheer, who won't remember
the day. He knows these terms, so don't flag them: Cabio, Sales OS, Dev,
UAT, Claude, the session names (Plan & Chore, Build & Test, Build), and
the names of Cabio's people (e.g. Haroon, Pranav). List every line that doesn't make sense on its own, uses an unexplained
term, or doesn't say why it matters. Reply with the lines and the reason
only." Fix each line it flags from the sources (never by guessing), then
show the entry. If it flags nothing, show the entry as is. (Reader named
as Basheer, with his known terms: Basheer, 7 Dec.)

## Truthfulness
- Keep "built", "tested", "approved" and "planned" distinct.
- Every number comes from the three sources; nothing from memory.
- Name a session only for work it is doing now (from its handover note);
  never say which session will build a plan.
- Use the app's words ("Opportunity").
- Include Basheer's key decisions that day: those that approve a plan,
  change what goes to UAT, or change a date the team will notice. Minor
  ones can be left out.

## After showing it
Below the box, name the sources in one line. Say where a particular line
came from only when Basheer asks (Basheer, 6 Dec: a per-line source list
clutters the reply). Make any changes Basheer asks for. Nothing else to
record.

## The standard to match (2 Dec entry, approved by Basheer 3 Dec; three lines fixed to the rules the same day)
Match its wording; its plain-text layout is superseded by the Markdown
layout in "The entry" (6 Dec).
```
2 Dec 2026 — The Activity Type table passed testing on Dev, the Hand Over Work plan was approved, and part of Rudrappa's work moved to Abijith P.

PLAN & CHORE
Plans and decisions
- Approved the Hand Over Work plan (all 13 decisions) and wrote its test plan.
- Wrote a paper on machine-and-probe sets for the leadership team, with a clickable page and an animation; not sent yet. No change to Sales OS for this until Phase 2.
- Moved two topics to Phase 2: selling to a set margin, and probe sets in the app.
- Moved overdue next actions into the team training from 11 Dec; the payment terms review waits until then too.
Other work and chores
- Moved 7 next actions on Opportunities from Rudrappa (leaving) to Abijith P on UAT, as Shruthi chose; the other 146 stay with Rudrappa for now, and Shruthi has a PDF of contact details (145 customers) to pass on.
- Took the UAT backup and copied it to Google Drive.
- Tidied the documentation: found 7 problems, fixed 6.
- Cleared some old questions: two demo questions dropped; Ambalpadi's customer pays the EMIs straight to Cabio.
- Wrote the daily retro.

BUILD & TEST
- Finished the Activity Type table: reviewed the code, fixed what the review found, and passed all 41 Dev test steps with no faults. Decided no length limit on activity type names.
- Updated the business rules and reference documents to match.
- Wrote the daily retro.

STILL OPEN / NEXT
- Choose which probe-sets version to send, and send it.
- Build Marketing User Access, then Hand Over Work; test both once merged.
- Answer Build & Test's open questions, including when code reviews should happen.
- Waiting for Pranav's demo checklist.
```
