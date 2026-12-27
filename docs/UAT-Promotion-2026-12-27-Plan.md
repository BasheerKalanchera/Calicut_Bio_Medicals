# UAT Promotion — 27 December 2026 — Plan

**Status:** Approved, 2026-12-26. Done 27 Dec: steps 1-7 and 9 passed; UAT on `e79968b`, database 0077; 11,621 records unchanged; six videos uploaded; refused-video check passed. Step 8 (iPhone) open: the team was told before it, unlike D8 (Basheer has no iPhone).
**Plan review:** architect-reviewer, 2026-12-26, 4 findings (1 high, 2 medium, 1 low) and 1 minor point, all corrected here.
**Traceability rows:** none change status by the move itself.
**Design / discussion:** chat with Basheer, 26 Dec 2026 (Build & Test); model
`docs/UAT-Promotion-2026-12-20-Plan.md`; procedure
`docs/Deployment-Topology.md`; `docs/Training-Videos-Page-Implementation-Plan.md`.

## Decisions

- D1. UAT move on Sunday 27 Dec for Training Videos, with the removal of direct logins' rights — Basheer, 2026-12-26 (the exception itself: Training Videos plan D15, D17; functions: Direct-Login plan D3)
- D2. Same care as the earlier moves, though the change is small — Basheer, 2026-12-26
- D3. Both Render services are switched off for the database changes, as before — Basheer, 2026-12-26
- D4. App off 06:30–07:30 IST on 27 Dec; Basheer tells the whole team tonight — Basheer, 2026-12-26
- D5. UAT moves to commit `e79968b`; anything committed after it waits — Basheer, 2026-12-26
- D6. Trial run tonight on a local copy of a fresh UAT backup, with the three Supabase logins created in the copy so that 0076 and 0077 really run — Basheer, 2026-12-26
- D7. Checks on UAT are look-only (nothing saved); that the app can still save is shown by the read-only rights check — Basheer, 2026-12-26
- D8. The team is told only after an iPhone has played a video; the User Manual section waits for next week — Basheer, 2026-12-26

## Figures and sources

- UAT code `676c2b0`, database 0074 — `origin/uat` 26 Dec; Progress-Archive 2026-12, 20 Dec
- 9 commits change the app or server since then: `8a1cae1`, `642bf49`, `98ba3ad`, `651eb71`, `6a37745`, `8f1192a`, `39728fb`, `d31f009`, `e79968b` — git log, 26 Dec
- Three database changes, 0075–0077 — `backend/alembic/versions`, read 26 Dec
- Six videos, about 30 MB — Training Videos plan, Figures
- E2E on Dev: 20 of 21 steps, iPhone pending — Training Videos test plan, 26 Dec
- Tests 119 (screens), fresh-install check passed on `e79968b`: health 200, screens build — run 26 Dec
- 20 Dec move ran 06:30 to 07:01 — the 20 Dec plan
- UAT direct logins can read and change all 44 tables; Data API off — Training Videos plan, Figures (25 Dec)
- UAT's function permissions — not looked at yet
- Trial run, 26 Dec, on the 26 Dec 06:23 backup: 0074 to 0077 ran; 43 tables, 11,564 records, unchanged; direct logins open tables 45 to 0, functions 19 to 0; app login missing nothing; a new table and function stay closed to direct logins and usable by the app
- The app has no number sequences (same trial). The app login gets no automatic right on a future one

## 1. In plain terms

| What moves | What people notice |
|---|---|
| **Training Videos** page and six videos | A new menu entry (not for the Marketing User) |
| Direct Supabase logins lose their rights on tables and database functions | Nothing, if it works |
| Updated screen libraries | Nothing |

No existing record is changed. No table or column is added or removed.

**Main risk:** the app's own login must keep its rights. If it loses one,
screens fail. The fix is to give the right back, which changes no records.

### On a phone

No screen changes beyond what the Training Videos plan approved.

## 2. Build order

**B** = Basheer, **C** = Claude. Every step of Claude's that connects to UAT is
asked and answered on its own.

Tonight, Saturday 26 Dec:

| # | Who | Step | Passes when |
|---|---|---|---|
| T1 | C | Done, `f5c0702`: UAT added to the video upload script | Dry run on Dev still lists six videos |
| T2 | C | Done, 26 Dec: check `backend/.env.uat` has the storage key (file only, not shown), then a dry run of the upload against UAT (reads UAT storage, uploads nothing) | Lists six videos, no refusal |
| T3 | C | Done: the 26 Dec 06:23 UAT backup is reused (Basheer, 26 Dec) | — |
| T4 | C | Trial run on a local copy (D6): create the logins, note row counts, run 0075–0077, check | Version 0077; counts unchanged; rights checks in section 6 pass, new items included; 0075 prints "skipped" |
| T5 | B | Send the team the "app off" time | Sent |

Already done: fresh-install check (26 Dec).

Sunday 27 Dec:

| # | Who | Step | Passes when |
|---|---|---|---|
| 1 | B | Switch off both Render services | Both show suspended |
| 2 | C | Fresh UAT backup, then a read-only look: version, row counts, rights of the three logins, owners of our functions, default rights | Version 0074; the app's login has its own rights on every table |
| 3 | B | Check the address is UAT's, then run the three database changes | Shows 0074 to 0077 running; version 0077; no "skipped", "nothing to remove" or "nothing changed" line |
| 4 | C | Read-only after-check | Counts unchanged; section 6 rights checks pass |
| 5 | B | Push the code; switch both services on; deploy the server by hand if it does not start itself | Both Live on `e79968b` |
| 6 | C | Upload the six videos (dry run, then upload) | Six uploaded to a private bucket |
| 7 | B, C | Look-only check (section 3) and the refused-video check | All pass |
| 8 | B | Try a video on an iPhone | Plays full screen |
| 9 | B | Copy the backup to Google Drive; tell the team | Sent |

**If something goes wrong**

| When | What we do |
|---|---|
| Step 2 finds something unexpected | Stop. Switch the old app back on. Nothing has changed |
| Step 3 fails | The three changes are undone together. Switch the old app on |
| Step 4: the app's login lacks a right | Give it back (the block in Deployment-Topology). If screens still fail, read the exact error. These changes alter no records, so we do not restore the backup |
| Step 4: a direct login still has a right | No harm to the app. Fix, or carry on and fix the same day; B decides |
| Step 5 or 7: app does not start or screens fail | Check the app login's rights first: the old app uses the same login. If they are right, push `676c2b0` back and keep the database |
| Step 6 to 8: only videos fail | Keep the move, do not tell the team, fix the same day or later |

## 3. What could be affected

- (a) Every screen, because the app's login reads all tables and runs the functions. (b) Dashboard reports, the same way. (c) Saves and Opportunity documents.

Look-only check (step 7): open and **Cancel**, never save.

- **Basheer K (Admin):** User Directory, Audit Log, Training Videos (6 videos, one plays).
- **Haroon Sidheeq (GM):** Team Targets, Team Plans, Target vs Actuals.
- **An Area Manager:** My Work, a customer page, Training Videos (6, one managers' video plays).
- **A rep:** My Work, My Pipeline, an Opportunity and one of its documents, Training Videos (4, one plays).
- **A Marketing User:** menu has no Training Videos; New Marketing Lead form opens and its lists fill.
- **Refused-video check:** after the rep's own video has played, C asks Supabase, as the rep, for the managers' video that played for the Area Manager and for a document directly; both must be refused.

## 4. Not in this plan (with reasons)

- User Manual section: next week (D8).
- Plan visibility: waits for Haroon's approval.
- The other nine videos: Training Videos plan D8.
- Saving a test record on UAT: D7.

## 5. Business rules and records to update

After the move, same day: this plan's outcome; Training Videos and
Direct-Login plans' Status "on UAT"; iPhone step 15 in the test plan;
`docs/Deployment-Topology.md` (second exception used); Progress-Archive;
Backlog (remove the library-update entry).

## 6. Technical addendum

| Rev | What | Touches existing rows? |
|---|---|---|
| 0075 | `cabio_can_watch_training_video`, policy `training_videos_read` on `storage.objects` | No |
| 0076 | Revoke tables and sequences from `anon`, `authenticated`, and default privileges | No |
| 0077 | Grant functions to `cabio_app`, revoke from `PUBLIC`, `anon`, `authenticated`; defaults | No |

- T1: `"uat": backend/.env.uat` in `ENV_FILES`, `scripts/upload_training_videos.py`.
- T3 and step 2: `scripts/backup_uat.ps1`.
- T4: `scripts/restore_uat.ps1 -Keep` (localhost:5433). The restore uses
  `--no-privileges` and the copy has no Supabase logins, so first create
  `anon`, `authenticated`, `cabio_app`; give `cabio_app` its 0008 rights and
  give `anon`, `authenticated` all rights on tables, as UAT has. Then
  give the two logins default rights on new tables and functions. Then
  `alembic upgrade head` against that address only. Afterwards create a
  throwaway table and function: the two logins get nothing, `cabio_app` can
  use both. Remove the copy. Not covered by the trial: the video rule and
  0077's exception for it (Dev covers them).
- Rights checks: `anon`, `authenticated` hold nothing on any table or
  sequence; `anon` runs none of our functions; `authenticated` only the video
  check; `cabio_app` has SELECT, INSERT, UPDATE, DELETE on every table and
  runs every function of ours; default rights give the two logins nothing on
  new tables or functions; on UAT also the policy exists. Step 2 also looks
  for anything outside the app that runs our functions.
- Step 3 (Git Bash): load `backend/.env.uat`, unset `CORS_ORIGINS`,
  `alembic upgrade head`, then `alembic current` = `0077 (head)`.
- Step 5: `git push origin e79968b:uat`. Code rollback:
  `git push --force origin 676c2b0:uat`.
- Step 6: `scripts/upload_training_videos.py --env uat`, then `--apply`.
