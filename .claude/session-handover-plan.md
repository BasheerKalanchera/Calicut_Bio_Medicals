# Handover — Plan & Chore session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Build & Test
keeps its own note: `.claude/session-handover-build.md`. Only the Plan & Chore
session edits this note._

- **FIRST, 22 Dec — commit check (`.claude/hooks/commit_guard.py`, on in `.claude/settings.json`) refused the 21 Dec wind-up commit twice on a clear yes** ("ye." + "yes."; "commit + push first."). Basheer: made things worse; two fix proposals rejected (too loose; then over-engineered) — look at it again with him, keep it simple. Switched off 21 Dec night (removed from settings.json; rule 40 text restored), file kept. **21 Dec work committed that night**, previously uncommitted: files: CLAUDE.md, settings.json, commit_guard.py + .sh + test, shell_guard.py + test, due_today.sh, cabio-db-and-scripting SKILL.md, Rule-Cut-Down plan, Process-Improvements, this note, and the three "(Plan & Chore 1)" 21 Dec archive sections; draft message in the session scratchpad `commit_msg_21dec.txt` (may be cleared; rewrite from the archive if so).
- **Rule cut-down — resumed 21 Dec.** Rules 14, 15 deleted, rule 40 check built (`commit_guard.py`), not committed; CLAUDE.md 39; next rule 59, check in before each. **Paused for Basheer's break, 21 Dec:** rule 59 proposal shown, not answered: add "load the post-push checklist" to the after-push reminder (`session_clock.py` `on_push`) and a shell-guard note on commits touching Traceability/Scorecard/its HTML (run `generate_scorecard.py --check`), then delete rule 59 (CLAUDE.md 39 → 38); reminders instead of the plan's refusal (difference flagged). 59 → 41 was pushed (last `eb88957`). Where each rule stands and what is open: `docs/Process-Improvements.md` "For the next review" item 2, "Progress, 15 Dec 2026"; plan `docs/Rule-Cut-Down-Implementation-Plan.md`. **Next week:** step (4), rules 14, 15, 40, 59 B and C, check in before each; before deleting a rule, check it holds no fact written nowhere else. Basheer: no new rules, don't complicate the harness.
- **NOW — December training prep** (`docs/Team-Training-December-Implementation-Plan.md`, this session's file). Basheer answered the three questions 17 Dec; D17–D22 written as **tentative** (replace the 16 Dec drafts in the archive). Next: Basheer checks with Haroon; on Haroon's yes, drop "tentative" and update D2, D3, D11, D12, D14, D16 and section 2.
  - **Dates:** Kozhikode is not on 19 Dec (conference 19–20 Dec). Likely Bangalore first, 22 or 23 Dec, Kozhikode after Christmas (Basheer, not confirmed). A message to Haroon with dates was shown 17 Dec, no answer.
  - Message to Haroon about the tentative plan drafted in chat 17 Dec (replaces the dates message); Basheer sends it.
  - Best-practice note (D8, `Desktop\Cabio\haroon-best-practices-note.txt`): Target and Plan lines shown, not saved to the file; wording in the archive, 17 Dec. Save on Basheer's yes; Basheer sends.
- **UAT move, 20 Dec: steps 1–6 done by 07:01.** UAT on `676c2b0`, database 0074; backup `cabio_uat_2026-12-20_0634.dump`, on Drive (Basheer); look-only check 10 of 10 (Basheer). Detail: archive 20 Dec.
  - Records done 20 Dec, both live scorecard pages updated, messages sent (Basheer). Committed and pushed `fdfa947` with `scripts/uat_data_quality_check.py`; the 20 Dec retro is in `e51aa00`. Wound up 20 Dec.
  - **Next:** User Manual, the move's last step, starting with a new My Work section, draft shown to Basheer first (sections listed in the plan's section 5, each checked against the screen's code); then four library warnings.
  - Haroon to enter 2027 targets for six brands before the first meeting (in his message).
  - Harness Engineering review done 21 Dec (fixes A, B, P122 built, not committed; archive 21 Dec). UAT backup 21 Dec done, on Drive.
- **18 Dec:** UAT backup done (`cabio_uat_2026-12-18_0513.dump`, 537 entries; 4 Dec dump pruned); Drive copy done (Basheer). My Work "E2E passed" marks in plan and Traceability. Brand year-start question → D88 (ask before first Save), message to Build & Test 11:23 for the 20 Dec move; archive 18 Dec. Oasis duplicate merged on UAT (backup `cabio_uat_2026-12-18_1500.dump`, on Drive; Manager Note added, Basheer). Reusable `scripts/merge_duplicate_hospital.py` written, Dev practice runs passed (rolled back); goes in today's docs batch.
- **17 Dec:** Doc tidy-up done and logged. Retro written. Docs batch committed and pushed (`b2a8d89`). Next session: ask for Haroon's reply on the December meetings. **Waiting:** Basheer's answers to the "waiting on people" questions (sweep log, 17 Dec line; Fahad's is recorded), then show the exact Backlog wording.
- **My Work redesign:** built, E2E 41 of 41, on UAT 20 Dec. Left:
  - **Parked by Basheer, 17 Dec:** the "behind plan" rule (BR-PL-14). Shown and explained, not approved, not in Business-Rules; wording in the archive, 17 Dec. Raise it again when Basheer is ready.
  - Still to be shown to Basheer: the BR-OP-20 "Where shown" change.

## Paused threads (detail: archive 15 Dec "Moved from the handover note")
- Weekly usage check — done 15 Dec, next due ~22 Dec (new Render key); 8 Dec offer unanswered.
- Adoption measures (9 Dec) — five questions asked, not answered; open decisions listed.
- Doc tidy-up 10 Dec — paused at question (e); (f), (g) are waiting lines to add.
- Per-rep figures (UAT, ask first) — on hold until Plan & Chore 2 records the quarter-cycle videos.
- Probe sets paper — Q4–Q8 one by one; leadership's 5 USG answers awaited.
- Explainer video 4 — Basheer's polish changes to come; don't delete `.scratch` videos.
- Mistakes-rate / software factory — parked; `cleanupPeriodDays` question open.
- Waiting on Haroon / Pranav checklist — see archive and Backlog "Waiting on people".
- Rollout: when planning counts — Q4 (exit criteria), then ADR.
- In-app help 3a — help wording 11 of 32; every reply in that thread closes with "Help wording: N of 32 (P %)" (Basheer, 25 Oct).
- Code and UI checks trial (Backlog) — cap one day, show scope first.
- Small open asks: Backlog line 1773 wording; `.scratch/c_drive_advisor.py` owner; anonymise 3 customer names in 1 Dec baseline; Backlog removals (Audit Trail Redesign, Milestone 2); Annual SBU card pre-2026-Q3; doc set for parallel sessions (three decisions).

## Chores
- UAT User Manual says "SBU Target & Plans" (now three cards, D75): on hold until Part 2 E2E passes.
- Delete Dev test data from Duplicate hospitals Part A (five "zz Test
  duplicate guard…" hospitals, "zz Test contact") and "kims" (Rudrappa,
  Dev role check 25 Oct); read-only check first.
