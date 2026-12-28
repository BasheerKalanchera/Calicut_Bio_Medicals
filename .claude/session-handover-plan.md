# Handover — Plan & Chore session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Build & Test
keeps its own note: `.claude/session-handover-build.md`. Only the Plan & Chore
session edits this note._

- **Wound up 28 Dec:** retro written; docs batch prepared for Basheer's approval (check `git log` for whether it went in). Next session: Due today list first; ask how Arun's meeting went (28 Dec, 7 pm).
  - **Basheer's request, 28 Dec 16:34, not done:** record `6341b4b` in the In-App Help Editor plan: help is re-read before Add, Edit and Save; Save warns once if someone else changed it (D11); a draft is kept while visiting other screens; Status still says "Not yet built"; "Reviewed up to `6341b4b`". Plan & Chore 2 owned the file; the message to it was shown, not answered. Do it here if the file is free.
  - **People changes guide** (User Manual A4 plus Area Manager lines, and one line in the User Directory "?"): Basheer didn't like the drafts, reason not given; nothing saved. Ask, then redraft. Also open: a few screenshots in the manual (Claude suggested a trial with two).
- **Weekly documentation tidy-up done 26 Dec** (16 fixes, sweep log 26 Dec line), committed. **Parked by Basheer, 26 Dec, all seven questions: raise them next week, once target setting and planning are done (plans due 31 Dec), not before.** List: Backlog "Waiting on people", last line. Payment Terms: leadership review in early January. Offered, not answered: messages to Build & Test (its note's trial-page files are gone; Training Videos plan lacks `8f1192a`) and Plan & Chore 2 (video 3 no longer waits for Haroon).
- **26 Dec:** WhatsApp messages sent, UAT backup done and on Drive (Basheer; archive 26 Dec). **Basheer changed UAT's User Directory 26 Dec: Kodagu removed from Shruthi, Chikkamagaluru from Fahad**, until they decide how to divide the hospitals there. Notes to the Area Managers' group and Fahad sent (Basheer, 26 Dec). **Waiting:** Shruthi and Fazal on who covers which towns in both districts; Fahad on whether Rekha hospital is needed in the plan due 31 Dec (if yes, settle Chikkamagaluru first). Then the taluk split on UAT: steps in `docs/Zone-Hierarchy-Territory-Data-2026-08.md` "Update 2026-12-26" (copy on Desktop\Cabio); Basheer does it once the taluk list is agreed. No further note to Shruthi and Fazal (Basheer). Screen check passed (Basheer): Fazal and Shruthi no longer show on each other's screens. Haroon told of the change (Basheer, own words). **Jan–Mar 2027 progress** checked on UAT 26 Dec (archive): note with four questions sent to Haroon, waiting; Ravi Kumar is leaving (Basheer, 26 Dec): leave him out of targets and plans. **Hand-over to Om Hiremath done and verified on UAT 28 Dec** (archive 28 Dec). **Left:** deactivate Ravi after the last working day (date not known; check first for new work); Om's Jan–Mar plan due 31 Dec, not started. Basheer messaged Shruthi 28 Dec about Om's overdue and multiple next actions; not in that message: whether Om's ₹55 L target should go up, and Ravi's last working day. Reminder on targets and plans sent to the Area Managers' group (Basheer, 26 Dec); re-checked 27 Dec 07:56 and 09:06, no change between (archive 27 Dec): targets 10 of 11 (Vivek missing), plans submitted 2 of 11 (Fahad's approved, Shruthi's waiting), drafts Fazal and Naeem; offer one more check before 31 Dec (UAT, ask first; the question must name `uat_q4_planning_progress.py` and offer one choice only, or the guard refuses). Visibility plan parked in the Backlog (Basheer, 26 Dec).
- **Commit check — decide at the next weekly review, about 4 Jan (Basheer, 28 Dec), after a week of watching:** each daily retro notes any commit made without his clear yes. Claude's suggestion: drop it. Files kept (`commit_guard.py`, `commit-guard.sh`, `test_commit_guard.py`), not run: not in `settings.json` (checked 22 Dec); rule 40 text in CLAUDE.md. To be redone from scratch. Cause found 22 Dec: archive 22 Dec.
- **Rule cut-down — rule 59 built and deleted 28 Dec** (Basheer's yes), CLAUDE.md 39 → 38; committed and pushed `4cc3737`. A push with a feature or fix now reminds of the paperwork (`session_clock.py`), no time check after a push; `.githooks/check-scorecard.sh` refuses a commit whose scorecard files don't match. Group A left: only rule 40 (commit check, above). Then groups B and C, one at a time with Basheer: **parked to next week (Basheer, 28 Dec)**; suggestions shown for the first five judgement rules, none agreed (25 keep as one line; 26, 33, 34 delete, 34's pointers in the skills fixed; 29 shorten). Before deleting a rule, check it holds no fact written nowhere else. Where each rule stands: `docs/Process-Improvements.md` "For the next review" item 2; plan `docs/Rule-Cut-Down-Implementation-Plan.md`. Basheer: no new rules, don't complicate the harness.
- **Dividing Kodagu and Chikkamagaluru (Shruthi, Fazal, Fahad):** when setting up the towns/taluks, each person must hold only their own, nobody the whole shared district: `TEAM_SCOPE_BUILDERS` lets the holder of a district see anyone holding a taluk inside it. The two 25 Dec questions to Haroon no longer need an answer (Basheer, 26 Dec).
- **December training follow-up** (`docs/Team-Training-December-Implementation-Plan.md`): plan and Backlog updated 26 Dec (`dd7cd60`). Managers set targets; staff enter plans by 31 Dec.
  - **Arun Adarsh catch-up:** missed this week's meetings; Basheer holds a video meeting with him Mon 28 Dec, 7 pm, using the app's Training Videos (Basheer, 27 Dec). After it: Vivek's target, then Arun's and Vivek's plans. Vivek and Nishad were at Kozhikode (Basheer, 27 Dec). Video 15b is on UAT since 27 Dec (`cc15fab`), titled "Plan your quarter for Managers".
  - Best-practice note (D8, `Desktop\Cabio\haroon-best-practices-note.txt`): Target and Plan lines shown 17 Dec, not saved; check if still needed.
- **Haroon** to enter 2027 targets for six brands (in his message). UAT move of 20 Dec closed: archive 28 Dec.
- **Waiting:** Haroon's reply on the December meetings; Basheer's answers to the "waiting on people" questions (sweep log, 17 Dec line; Fahad's is recorded), then show the exact Backlog wording.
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
