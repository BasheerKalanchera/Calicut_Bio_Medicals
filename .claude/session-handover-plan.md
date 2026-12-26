# Handover — Plan & Chore session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Build & Test
keeps its own note: `.claude/session-handover-build.md`. Only the Plan & Chore
session edits this note._

- **Weekly documentation tidy-up done 26 Dec** (16 fixes, sweep log 26 Dec line), not committed: goes in tonight's docs batch. **Parked by Basheer, 26 Dec, all seven questions: raise them next week, once target setting and planning are done (plans due 31 Dec), not before.** List: Backlog "Waiting on people", last line. Payment Terms: leadership review in early January. Offered, not answered: messages to Build & Test (its note's trial-page files are gone; Training Videos plan lacks `8f1192a`) and Plan & Chore 2 (video 3 no longer waits for Haroon). **Wound up 26 Dec:** retro written; docs batch shown to Basheer for his yes (check `git log` for it). Next session: Due today list first, then the re-check of targets and plans before 31 Dec (UAT, ask first).
- **26 Dec:** WhatsApp messages sent, UAT backup done and on Drive (Basheer; archive 26 Dec). **Basheer changed UAT's User Directory 26 Dec: Kodagu removed from Shruthi, Chikkamagaluru from Fahad**, until they decide how to divide the hospitals there. Notes to the Area Managers' group and Fahad sent (Basheer, 26 Dec). **Waiting:** Shruthi and Fazal on who covers which towns in both districts; Fahad on whether Rekha hospital is needed in the plan due 31 Dec (if yes, settle Chikkamagaluru first). Then the taluk split on UAT: steps in `docs/Zone-Hierarchy-Territory-Data-2026-08.md` "Update 2026-12-26" (copy on Desktop\Cabio); Basheer does it once the taluk list is agreed. No further note to Shruthi and Fazal (Basheer). Screen check passed (Basheer): Fazal and Shruthi no longer show on each other's screens. Haroon told of the change (Basheer, own words). **Jan–Mar 2027 progress** checked on UAT 26 Dec (archive): 8 of 12 have targets, 2 of 12 plans submitted; note with four questions sent to Haroon, waiting; Ravi Kumar is leaving (Basheer, 26 Dec): leave him out of targets and plans (so 8 of 11, 2 of 11), and his open Opportunities and next actions need a new owner before his login is deactivated (last day not known). Basheer sent Shruthi a screenshot of his Handover screen details and follows up with her later on 26 Dec; no UAT script needed. Reminder on targets and plans sent to the Area Managers' group (Basheer, 26 Dec); offer a re-check before 31 Dec (UAT, ask first). Visibility plan parked in the Backlog (Basheer, 26 Dec).
- **Wound up 25 Dec:** docs batch `04648c6` committed and pushed (this note, 21–25 Dec archive sections, 22 and 25 Dec retros). Plan & Chore 2's and Build & Test's changes are still uncommitted, theirs to commit. Usage check skipped for 26 Dec (Basheer).
- **Commit check — parked until after the training (Basheer, 22 Dec: not before 25 Dec; don't raise it).** Files kept (`commit_guard.py`, `commit-guard.sh`, `test_commit_guard.py`), not run: not in `settings.json` (checked 22 Dec); rule 40 text in CLAUDE.md. To be redone from scratch. Cause found 22 Dec: archive 22 Dec.
- **Rule cut-down — resumed 21 Dec.** Rules 14, 15 deleted, rule 40 check built (`commit_guard.py`), committed `0e12754`; CLAUDE.md 39; next rule 59, check in before each. **Paused for Basheer's break, 21 Dec:** rule 59 proposal shown, not answered: add "load the post-push checklist" to the after-push reminder (`session_clock.py` `on_push`) and a shell-guard note on commits touching Traceability/Scorecard/its HTML (run `generate_scorecard.py --check`), then delete rule 59 (CLAUDE.md 39 → 38); reminders instead of the plan's refusal (difference flagged). 59 → 41 was pushed (last `eb88957`). Where each rule stands and what is open: `docs/Process-Improvements.md` "For the next review" item 2, "Progress, 15 Dec 2026"; plan `docs/Rule-Cut-Down-Implementation-Plan.md`. **Next week:** step (4), rules 14, 15, 40, 59 B and C, check in before each; before deleting a rule, check it holds no fact written nowhere else. Basheer: no new rules, don't complicate the harness.
- **Dividing Kodagu and Chikkamagaluru (Shruthi, Fazal, Fahad):** when setting up the towns/taluks, each person must hold only their own, nobody the whole shared district: `TEAM_SCOPE_BUILDERS` lets the holder of a district see anyone holding a taluk inside it. The two 25 Dec questions to Haroon no longer need an answer (Basheer, 26 Dec).
- **December training follow-up** (`docs/Team-Training-December-Implementation-Plan.md`): plan and Backlog updated 26 Dec, not committed. Managers set targets; staff enter plans by 31 Dec.
  - Best-practice note (D8, `Desktop\Cabio\haroon-best-practices-note.txt`): Target and Plan lines shown 17 Dec, not saved; check if still needed.
- **UAT move, 20 Dec: steps 1–6 done by 07:01.** UAT on `676c2b0`, database 0074; backup `cabio_uat_2026-12-20_0634.dump`, on Drive (Basheer); look-only check 10 of 10 (Basheer). Detail: archive 20 Dec.
  - Records done 20 Dec, both live scorecard pages updated, messages sent (Basheer). Committed and pushed `fdfa947` with `scripts/uat_data_quality_check.py`; the 20 Dec retro is in `e51aa00`. Wound up 20 Dec.
  - **User Manual done 26 Dec:** approved by Basheer, committed and pushed `97d2f36`. The move's last item, the four library warnings, checked 26 Dec (archive): nothing urgent for UAT. Update, and an exact version list for Python, are in the Backlog (Basheer, 26 Dec); Basheer: no message to Build & Test needed. Manual's Discard line corrected after `97d2f36`; goes in tonight's docs batch. Today's other docs changes wait for tonight's docs batch.
  - Haroon to enter 2027 targets for six brands before the first meeting (in his message).
  - Harness Engineering review done 21 Dec (fixes A, B, P122 committed `0e12754`; archive 21 Dec). UAT backup 21 Dec done, on Drive.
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
- Delete Dev test data from Duplicate hospitals Part A (five "zz Test
  duplicate guard…" hospitals, "zz Test contact") and "kims" (Rudrappa,
  Dev role check 25 Oct); read-only check first.
