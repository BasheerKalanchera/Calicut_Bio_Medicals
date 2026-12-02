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
- Step 1 `b40f01a` (0070 applied to Dev, `alembic current` = `0070 (head)`);
  step 2 `caa5f7e` (pytest 1850 passed, 10 skipped; not yet tried against
  the Dev database). Detail: Progress-Archive 30 Nov.
- Marketing User Access: plans on `main` (`2d25b8b`; message 30 Nov 10:50);
  Basheer: after this work. UAT half of its step 0 needs his yes; fill the
  E2E "not allowed" wording at P3.
- E2E S1–S5 Pass on old code, 30 Nov (5 of 38; lists in Progress-Archive).
  If E runs later, days differ by the gap.
- Step 3: D15–D18 in plan; data-quality script not run.
- **Open, asked 1 Dec:** Reference Data Add form to refuse "Needs a next
  action" together with "Outcome/Learning must be filled in" (the close form
  and a new lead's first activity save no Outcome/Learning)? Changes that
  screen's plan, not this one.
- **Step 3 committed `4f8d17e` (1 Dec 21:50, Basheer yes); pushed 1 Dec 22:00
  with the docs batch `9251b0e`** (23 files; pytest 1857 passed, 10 skipped; ruff, tsc pass; lint 0 errors).
  Not tried on Dev.
- **2 Dec: `/code-review high` of steps 1–3 done** (`b40f01a^..4f8d17e`; step 1
  clean). **D19 committed and pushed `6790b32`** (server refuses a switched-off
  type; also the stale comment). **Review fixes committed `39872d0`** (close
  form fallback + empty-list guard, `is_active` model, no silent skip in
  `opportunity/service.py`); both pushed 2 Dec. pytest 1862 passed, 10 skipped;
  ruff, tsc, lint 0 errors. Plan D19 + standing rule and the Team Activity
  Backlog entry are edited, **not committed** (docs batch). Basheer dropped the
  length-limit edit. The 23-file explanation was given 2 Dec; no files reverted.
- Next: docs batch (plan, Backlog via `stage_docs.py`, archive, handover; own
  yes), then restart Dev backend, add the D17 E2E step, E2E. Process fix
  (dependency-based review trigger, "Reviewed up to" line, P120) still waits
  for his go; show the plan first.
- Pre-E2E review item: a real save on Dev returns the type name.
- Backlog holds another session's "People changes SOP"; stage docs with
  `.claude/tools/stage_docs.py`.
- Step 4: BR-ACC-06 heading still says "not built".
  Check in before each build step; stop and ask if the plan's shape changes.
- **One-time trial on the next screen build** (Basheer, 29 Nov): after the
  pre-E2E review and before his E2E, tell him first, then one measurement per
  width (390, 768, 1280 px) of whether anything runs past the screen edge. No
  screenshots, no clicking around, nothing saved. Report findings, rough time
  and browser steps so he can decide on a rule. Don't edit
  `cabio-e2e-testing` until he does.
- Google Meet agent question: feasibility answered; what he wants it to do in
  a meeting is unanswered; offered a Backlog entry.
- `b`/`bt`/`pc` no longer set `MSYS_NO_PATHCONV` (seen in the files, 27 Nov); a
  session started before that still needs `env -u MSYS_NO_PATHCONV git commit`.
- Leave `scripts/uat_case_study_scan.py`, the Trim-CLAUDE-md plan (Plan &
  Chore's) and the Plan & Chore note alone.

**Other open:** (a) plan D11 wording (Plan & Chore's batch; the rolled-back test was
his 21 Nov choice); (b) fix E2E plan wording at 9b and step 21.

## Parked
- Annual Target E2E section L (11 steps, three widths): re-read against the
  new screens; Tabs plan covers its L1–L3 (D11). Detail: Progress-Archive
  28–30 Oct. Dev test data left as found (Maquet ₹100 L; Medion ₹100 L).
- Other deferred items live in the Backlog.
