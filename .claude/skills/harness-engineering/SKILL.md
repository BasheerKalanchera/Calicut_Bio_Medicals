---
name: harness-engineering
description: Cabio Sales OS daily retro (one per session type per day, at wind-up) and weekly Harness Engineering review (was "process review"; tracker docs/Process-Improvements.md). Load at wind-up for the day for the retro, when a session finds a missed day's retro, and when Plan & Chore's chore check says the Harness Engineering review is due.
---

# Cabio — daily retro and weekly Harness Engineering review

Origins of each rule: `docs/Process-Rules-History.md` (grep the date tag).
Moved here from CLAUDE.md on 2026-10-08
(`docs/Harness-Engineering-Implementation-Plan.md`). Renamed from `process-review` 2026-10-15 (Basheer).
Cut down 2026-10-21 (Basheer): counting judgement slips cost his time and
did not bring them down; two trial guards for them failed their tests. The
one measure now is how often Basheer had to correct Claude.

## Moved from CLAUDE.md (2026-11-29)
Word for word (`docs/Trim-CLAUDE-md-Implementation-Plan.md`, M3 and M7):
- **Daily retro and Harness Engineering review:** one short retro per day
  per session type, written at wind-up in `docs/Session-Retro-<type>.md`
  (the count of Basheer's corrections across that day's sessions of that
  type); a day with no retro is written first by the next session of that
  type. A slip that touched live data, UAT or lost work goes to the tracker
  at once. The weekly Harness Engineering review when Plan & Chore's chore check says it's
  due — load the `harness-engineering` skill for both. *(2026-10-06,
  2026-10-08, 2026-10-21, 2026-11-29, 2026-12-04)*
- **A requested retrospective** — show it in chat as its own turn before writing it
  to Progress-Archive and committing. *(2026-09-18)*

## Daily retro (one per session type per day, short)
Written once a day, when Basheer winds up for the day — not at each
refresh — in that session type's file: `docs/Session-Retro-Plan-and-Chore.md`,
`docs/Session-Retro-Build-and-Test.md` or `docs/Session-Retro-Build.md`
(Build: the worktree copy, on the branch). Heading `## <d> <Mon> <yyyy> — N
corrections`. Older retros (before 29 Nov 2026) stay in Progress-Archive.
*(2026-11-29)*
- **Corrections from Basheer today: N** — each time he had to correct,
  re-ask or undo something of mine, a few words each (e.g. "Why should we
  delete the /build's handover note?"), across all of today's sessions of
  this type. Count from his messages, not from memory: run
  `backend/.venv/Scripts/python.exe -I -X utf8 .claude/tools/day_messages.py <plan|build|parallel> <yyyy-mm-dd> <scratchpad>/day.txt`
  (full scratchpad path) and read the file; pasted blocks are marked,
  only his own words count.
- Only if a slip could be stopped by a guard (a tool check): +1 on its
  tracker item in `docs/Process-Improvements.md`, or a new P-number if
  none fits — in the retro. A slip that touched live data, UAT or lost
  work goes to the tracker at once, when it happens, not at wind-up.
  Everything else is just a correction in the count; no tracker line, no
  watch-list line. *(2026-10-21, 2026-11-29)*
- Written before the day's last docs batch, so it goes in it. The
  per-message hook reminds at a wind-up message; if today's heading is
  already there, add a short addendum under it instead.
- **A missed day:** each session's first reply runs
  `day_messages.py <type> --missing`; a day it lists is written first
  (from that day's messages), before other work. *(2026-11-29)*
  (Plan & Chore 2 skips this; session 1 does it. *(2026-12-07)*)
Show it in chat first only when Basheer asked for the retro.

## Harness Engineering review (weekly)
Weekly from 2026-10-21 (was every other day; Basheer). Only after Basheer
says yes. Aim: his time on process work comes down to zero.
1. Add up the corrections in the three `docs/Session-Retro-*.md` files
   (and, until a week after 29 Nov 2026, Progress-Archive) since the last review; compare
   with the week before.
2. Name any correction that came back two or more times and could be
   stopped by a guard; Basheer picks build it or leave it. Build at most
   one, shown first.
3. Watch-list lines with no repeat 14 days after "Added" are deleted.
4. Add one line under "Reviews" in the tracker: date, corrections this
   week vs last, what was built. The chore check (`.claude/tools/due_today.sh`)
   reads this line's date.
5. Changes go in the next docs batch (own approval).
