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

## NEXT — Activity Type table (Basheer yes, 30 Nov)
- Plan `docs/Activity-Type-Table-Implementation-Plan.md` (Approved 31 Oct,
  D1–D14); E2E plan `docs/Activity-Type-Table-Manual-E2E-Test-Plan.md` (38
  steps). Built here on `main`, not by `/build`.
- 30 Nov: plan and E2E plan now include Customer with No Activity. Step 1: `0070_activity_type_ref.py` applied to Dev 30 Nov
  (Basheer ran it), `alembic current` = `0070 (head)`; schema regenerated;
  pytest 1818 passed, 10 skipped; table access checked; three rolled-back
  trial saves behaved as expected. Committed and pushed `b40f01a` (step 1
  of 4). Next: step 2, after S1–S5 and his yes. Docs wait for the docs
  batch.
- D13 (his yes, 30 Nov): No Activity report's two sentences take the type
  names from the table — plan steps 2–3, E2E E5 and H2 updated.
- Marketing User Access: plans on `main` (`2d25b8b`; message 30 Nov 10:50);
  Basheer: after this work. UAT half of its step 0 needs his yes; fill the
  E2E "not allowed" wording at P3.
- Section S done on old code, 30 Nov: S1–S5 Pass (5 of 38; S3 as Vivek;
  recorded in the plan; full lists in Progress-Archive; S4 output also in
  scratchpad `s4_dev_dq_before.txt`). If E runs later, days differ by the
  gap.
- Step 2 (server, with D14) committed and pushed `caa5f7e`, 30 Nov: pytest
  1850 passed, 10 skipped; ruff, `tsc`, lint 0 errors. Nothing expected to
  stop working on Dev; not yet tried against the Dev database.
- **Next: step 3 (screens) — check in with Basheer first.** Per the plan,
  with D13's screen sentences and `scripts/uat_data_quality_check.py`; also
  change "deal" in a comment in `activityTypes.ts`.
- Reference Data screen plan updated 30 Nov (his yes): Decision 6 (ID), Add
  form's five answers, D12 line.
- Step 4: BR-ACC-06 heading still says "not built".
  Check in before each build step; stop and ask if the plan's shape changes.
- **One-time trial on the next screen build** (Basheer, 29 Nov): after the
  pre-E2E review and before his E2E, tell him first, then one measurement per
  width (390, 768, 1280 px) of whether anything runs past the screen edge. No
  screenshots, no clicking around, nothing saved. Report findings, rough time
  and browser steps so he can decide on a rule. Don't edit
  `cabio-e2e-testing` until he does.
- Retros written: 29 Nov (1 correction, P118); 30 Nov (9 corrections, at
  shutdown).
- This session's docs (Backlog "A software development crew of agents", three
  questions open; archive lines; retro; P118; this note) committed here at
  Basheer's request and pushed: `5316cf5`, 29 Nov evening.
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
