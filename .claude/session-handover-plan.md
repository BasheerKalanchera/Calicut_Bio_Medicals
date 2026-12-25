# Handover — Plan & Chore session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Build & Test
keeps its own note: `.claude/session-handover-build.md`. Only the Plan & Chore
session edits this note._

- **FIRST THING, 26 Dec (Basheer asked, 25 Dec):** open the first reply with the two WhatsApp messages in full, each in its own ```text box, copied exactly from `C:\Users\Basheer\Desktop\Cabio\messages-to-send-2026-12-26.txt` (1: whole team, shared hospitals; 2: Fazal and Shruthi, dividing Kodagu). Not sent on 25 Dec: the team had the day off. Once Basheer says they are sent, add an archive line and delete this item.
- **Commit check — parked until after the training (Basheer, 22 Dec: not before 25 Dec; don't raise it).** Files kept (`commit_guard.py`, `commit-guard.sh`, `test_commit_guard.py`), not run: not in `settings.json` (checked 22 Dec); rule 40 text in CLAUDE.md. To be redone from scratch. Cause found 22 Dec: archive 22 Dec.
- **Rule cut-down — resumed 21 Dec.** Rules 14, 15 deleted, rule 40 check built (`commit_guard.py`), not committed; CLAUDE.md 39; next rule 59, check in before each. **Paused for Basheer's break, 21 Dec:** rule 59 proposal shown, not answered: add "load the post-push checklist" to the after-push reminder (`session_clock.py` `on_push`) and a shell-guard note on commits touching Traceability/Scorecard/its HTML (run `generate_scorecard.py --check`), then delete rule 59 (CLAUDE.md 39 → 38); reminders instead of the plan's refusal (difference flagged). 59 → 41 was pushed (last `eb88957`). Where each rule stands and what is open: `docs/Process-Improvements.md` "For the next review" item 2, "Progress, 15 Dec 2026"; plan `docs/Rule-Cut-Down-Implementation-Plan.md`. **Next week:** step (4), rules 14, 15, 40, 59 B and C, check in before each; before deleting a rule, check it holds no fact written nowhere else. Basheer: no new rules, don't complicate the harness.
- **NOW — Area Managers seeing each other's plans (Basheer, 25 Dec).** It was Team Plans, not My Plans. Basheer agreed: limit Team Plans and Target vs Actuals together to a manager's own reports, **after he runs it by Haroon** — no plan or build before that. Message sent to Haroon (Basheer, 25 Dec); waiting for the reply to its two questions. UAT look-up run 25 Dec: cause confirmed, the one shared district is Kodagu. Before any UAT move: check everyone's manager on UAT. Detail: archive 25 Dec.
- **NOW — December training follow-up** (`docs/Team-Training-December-Implementation-Plan.md`). Both meetings held (Basheer, 25 Dec; archive 25 Dec). Managers set targets in a day or two; staff enter plans by 31 Dec. Shared-hospital answer agreed (Basheer, 25 Dec); WhatsApp message final, to be sent 26 Dec (first item above). Next: show him the plan update (D17–D22 still say "tentative"; 17 Dec wording in the archive).
  - Best-practice note (D8, `Desktop\Cabio\haroon-best-practices-note.txt`): Target and Plan lines shown 17 Dec, not saved; check if still needed.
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
