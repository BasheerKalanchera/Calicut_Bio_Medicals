# Handover — Build & Test session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
keeps its own note: `.claude/session-handover-plan.md`. Only the Build & Test
session edits this note._

## Reminders
- api.ts guard is on (`5ca17aa`): a backend fix commit must carry the
  matching api.ts (`sh .githooks/check-api-types.sh --write` stages it).
- UAT code is at `0b36a75` since the 29 Nov move (`origin/uat`, checked 16:13;
  Basheer: move happened; database version not checked by this session). UAT fixes
  ahead of a full promotion go by the hotfix-branch route
  (`docs/Deployment-Topology.md` "Fix to UAT ahead of a full promotion").

## NEXT — nothing to build (29 Nov, session shut down for the day)
- UAT move done 29 Nov; this session was on standby, no help asked for. The
  after-move items are Plan & Chore's.
- **One-time trial on the next screen build** (Basheer, 29 Nov): after the
  pre-E2E review and before his E2E, tell him first, then one measurement per
  width (390, 768, 1280 px) of whether anything runs past the screen edge. No
  screenshots, no clicking around, nothing saved. Report findings, rough time
  and browser steps so he can decide on a rule. Don't edit
  `cabio-e2e-testing` until he does.
- 29 Nov retro written (1 correction, P118).
- This session's docs (Backlog "A software development crew of agents", three
  questions open; archive lines; retro; P118; this note) committed here at
  Basheer's request, 29 Nov evening; check `git log`.
- Message to Plan & Chore 18:55 (his yes): four `/doctor` findings; taken up
  (`8dbafc4`).
- Google Meet agent question: feasibility answered; what he wants it to do in
  a meeting is unanswered; offered a Backlog entry.
- Don't edit `docs/Trim-CLAUDE-md-Implementation-Plan.md` (Plan & Chore's).
- `b`/`bt`/`pc` no longer set `MSYS_NO_PATHCONV` (seen in the files, 27 Nov); a
  session started before that still needs `env -u MSYS_NO_PATHCONV git commit`.
- Leave `scripts/uat_case_study_scan.py` and the Plan & Chore note alone.

**Other open:** (a) plan D11 wording (Plan & Chore's batch; the rolled-back test was
his 21 Nov choice); (b) fix E2E plan wording at 9b and step 21.

## Parked
- Annual Target E2E section L (11 steps, three widths): re-read against the
  new screens; Tabs plan covers its L1–L3 (D11). Detail: Progress-Archive
  28–30 Oct. Dev test data left as found (Maquet ₹100 L; Medion ₹100 L).
- Other deferred items live in the Backlog.
