# Progress Archive — December 2026

## 2026-12-01 — UAT backup; Demo Qualification sent to Build (Plan & Chore)

- UAT backup run (Basheer's yes): `cabio_uat_2026-12-01_0602.dump`,
  1,071,224 bytes, 537 entries on read-back; oldest dump (17 Nov) pruned,
  14 kept (18 Nov–1 Dec). Basheer copied it to Google Drive.
- Message to Build, 06:26 (Basheer's yes): build Demo Qualification from
  its approved plan (N1–N16) and E2E plan; step-by-step check-ins; last
  migration on `main` is 0070, re-check before picking a number; no UAT
  connection; feature stays off outside Dev testing.
- Message from Build & Test, 06:25: create the `progress-update` skill
  (content Basheer agreed in Build & Test on 1 Dec). Basheer: take it up
  now. Written word for word to `.claude/skills/progress-update/SKILL.md`.
- Documentation tidy-up (due, last 23 Nov): skipped today (Basheer).
  Docs batch commit held to session end (Basheer).
- `/progress-update` tried on 30 Nov. Basheer's changes: name the session
  only for work in progress, never who will build a plan. A build-queue
  section (approved plans, drafts, suggested session by shared screens) was
  added and then taken out again (Basheer: keep it simple, one step at a
  time) → Backlog "What is pending skill". The 1 Dec plan-header read for
  it found 8 approved and not fully built, 6 drafts. Claude's error: listed
  Product Pricing step 4 as waiting on Haroon. It was loaded on UAT on
  29 Nov. Claude had read only the first part of the plan's status line
  and the Build note's out-of-date line; Haroon's 5 open questions are about
  his newer price sheet.
- The three Product Pricing fixes that correct the error (plan status
  sentence, Backlog margin line, Build note) were parked by Basheer for
  the next documentation tidy-up; listed in the Plan & Chore handover
  "Chores".
- `/progress-update` finished: 30 Nov output approved by Basheer with the
  simplified skill; no message to Build & Test needed (Basheer).
- Plan & Chore handover trimmed from 80 lines: 30 Nov detail (all pushed,
  `f90f86a`) and the out-of-date "Build queue for /build" section
  replaced by a short "Builds" section.
- `/progress-update` reshaped after comparing the 29 Nov output with
  Basheer's own journal entry: grouped by session; "Built" became "App
  work" (each item says built, tested or moved to UAT; "Moved to UAT" as a
  heading refused by Basheer — a task, not a heading); about 20 lines, no
  item twice. Run for 27–30 Nov.
- Miss in the 27 Nov run: Basheer's two answers (header name kept for
  good; training Sessions 2a/2b to the second half of December, committed
  `eeef91b`) were left out, and my next reply wrongly said they were in
  the entry. Cause: lines picked to keep it short, the weekly-review line
  taken as covering the whole section. Skill now lists key decisions
  (approve a plan, change what goes to UAT, or change a date the team
  will notice; Basheer: "Only key decisions are required").
