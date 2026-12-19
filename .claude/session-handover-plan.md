# Handover — Plan & Chore session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Build & Test
keeps its own note: `.claude/session-handover-build.md`. Only the Plan & Chore
session edits this note._

- **Rule cut-down — paused 15 Dec until next week (Basheer).** CLAUDE.md 59 → 41 rules, all pushed (last `eb88957`). Where each rule stands and what is open: `docs/Process-Improvements.md` "For the next review" item 2, "Progress, 15 Dec 2026"; plan `docs/Rule-Cut-Down-Implementation-Plan.md`. **Next week:** step (4), rules 14, 15, 40, 59 B and C, check in before each; before deleting a rule, check it holds no fact written nowhere else. Basheer: no new rules, don't complicate the harness.
- **NOW — December training prep** (`docs/Team-Training-December-Implementation-Plan.md`, this session's file). Basheer answered the three questions 17 Dec; D17–D22 written as **tentative** (replace the 16 Dec drafts in the archive). Next: Basheer checks with Haroon; on Haroon's yes, drop "tentative" and update D2, D3, D11, D12, D14, D16 and section 2.
  - **Dates:** Kozhikode is not on 19 Dec (conference 19–20 Dec). Likely Bangalore first, 22 or 23 Dec, Kozhikode after Christmas (Basheer, not confirmed). A message to Haroon with dates was shown 17 Dec, no answer.
  - Message to Haroon about the tentative plan drafted in chat 17 Dec (replaces the dates message); Basheer sends it.
  - Best-practice note (D8, `Desktop\Cabio\haroon-best-practices-note.txt`): Target and Plan lines shown, not saved to the file; wording in the archive, 17 Dec. Save on Basheer's yes; Basheer sends.
- **NEXT, Sunday 20 Dec, 7 am: the UAT move.** Go given (Basheer, 19 Dec evening). Start at step 1 of the Sunday table, `docs/UAT-Promotion-2026-12-20-Plan.md` section 2; ask before each UAT step. UAT gets `676c2b0`, not the tip of `main`. After the move: User Manual (the move's last step), four library warnings.
- **19 Dec:** UAT backup done (`cabio_uat_2026-12-19_0644.dump`), Drive copy done (Basheer). UAT move plan: `docs/UAT-Promotion-2026-12-20-Plan.md`; D3 (07:00–08:00) confirmed by Haroon, 19 Dec; D7 decided: User Manual after the move. D8: "app off" message sent 19 Dec (Basheer); "what's new" messages (team; Haroon) drafted in `Desktop\Cabio\UAT-Whats-New-2026-12-20.txt`, Basheer sends after the look-only check. D5, D6 decided; year-start question checked on Dev by Basheer. Trial run (D4) passed 19 Dec evening, copy deleted; result in the plan's section 1. Haroon must enter 2027 targets for six brands (Imaging has none for Jan–Mar 2027). Fresh-install check passed 19 Dec evening. **Go given by Basheer, 19 Dec evening.** Next: Sunday 7 am, the plan's section 2 Sunday table from step 1; ask before each UAT step. The day's only UAT backup is the move's step 2, after both Render services are off: if Due today lists a backup, don't offer it separately (Basheer, 19 Dec).
- **18 Dec:** UAT backup done (`cabio_uat_2026-12-18_0513.dump`, 537 entries; 4 Dec dump pruned); Drive copy done (Basheer). My Work "E2E passed" marks in plan and Traceability. Brand year-start question → D88 (ask before first Save), message to Build & Test 11:23 for the 20 Dec move; archive 18 Dec. Oasis duplicate merged on UAT (backup `cabio_uat_2026-12-18_1500.dump`, on Drive; Manager Note added, Basheer). Reusable `scripts/merge_duplicate_hospital.py` written, Dev practice runs passed (rolled back); goes in today's docs batch.
- **17 Dec:** Doc tidy-up done and logged. Retro written. Docs batch committed and pushed (`b2a8d89`). Next session: ask for Haroon's reply on the December meetings. **Waiting:** Basheer's answers to the "waiting on people" questions (sweep log, 17 Dec line; Fahad's is recorded), then show the exact Backlog wording.
- **My Work redesign:** `docs/My-Work-Redesign-Implementation-Plan.md`, approved 17 Dec. The Build session builds and merges it, Build & Test runs the E2E (Basheer, 17 Dec). Both My Work files committed and pushed (`0c60827`). Basheer passed the message to Build himself; it has started building (Basheer, 17 Dec evening). Build & Test's note already has the E2E and the 20 Dec UAT move; no message needed. UAT move Sunday 20 Dec, go on Saturday 19 Dec evening (D16); date changed in both docs.
  - **Parked by Basheer, 17 Dec:** the "behind plan" rule (BR-PL-14). Shown and explained, not approved, not in Business-Rules; wording in the archive, 17 Dec. Raise it again when Basheer is ready.
  - **E2E test plan written 17 Dec** (40 steps): `docs/My-Work-Redesign-Manual-E2E-Test-Plan.md`, with Basheer to look over. Sort order of "All" in My Opportunities agreed 17 Dec (plan D17). Still to be shown: the BR-OP-20 "Where shown" change. Videos 16/16b changed Vivek's and Arun's Dev records after the counts were taken; step P4 re-checks them.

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
