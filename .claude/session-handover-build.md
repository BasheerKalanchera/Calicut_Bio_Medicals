# Handover — Build & Test session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
keeps its own note: `.claude/session-handover-plan.md`. Only the Build & Test
session edits this note._

## Reminders
- api.ts guard is on (`5ca17aa`): a backend fix commit must carry the
  matching api.ts (`sh .githooks/check-api-types.sh --write` stages it) —
  stage the backend files first, or it regenerates from HEAD and drops the
  new field (happened 5 Dec, caught before the commit).
- UAT code is at `0b36a75` since the 29 Nov move (`origin/uat`, checked 16:13;
  Basheer: move happened; database version not checked by this session). UAT fixes
  ahead of a full promotion go by the hotfix-branch route
  (`docs/Deployment-Topology.md` "Fix to UAT ahead of a full promotion").
- Server-check method: token read in-page from localStorage, never printed; a
  390 px page frame (iframe) of `/demo`; reload `/demo` to restore the page.
- `npm install` here needs `--legacy-peer-deps` (old TypeScript 5/6 conflict).

## NOW — Target Plan Fixes E2E: 42 of 44 passed; G8 and J left (wound up 15 Dec)
- **Code is on `main` and pushed:** `6a571b4` (D15) and `98450de` (D16 and the
  wording fixes). Reviewed 15 Dec, warning change included. Checks: pytest
  1997 passed, 10 skipped; ruff, tsc, lint, 71 npm tests. The docs batch
  (commit 3) was written 15 Dec evening; check `git log` for whether it landed.
- **16 Dec morning, in this order (G8 first, because J removes its data):**
  1. **Restart the Dev backend** (Basheer; I did not start it). The warning
     code has not run on Dev yet.
  2. **G8, the amber warning on a draft plan** (test plan G8): Haroon, Critical
     Care, Jan–Mar 2027: Arun ₹60 L → ₹50 L; Haroon saves a draft ₹10 L; Arun
     back to ₹60 L; open the draft, amber line shows. Dev has no draft or
     rejected plan for Haroon in that quarter today (read-only check, 15 Dec).
     Basheer clicks, Claude watches. Record Pass/Fail in the test plan.
  3. **J (Dev clean-up): dry run done 15 Dec, apply NOT done.** Needs his
     explicit yes. Script `dev_remove_jan_mar_2027_e2e.py` in the 15 Dec
     scratchpad (`.../claude/s/850526916017/scratchpad/`), `--apply` to write
     (rolls back without it); expected 3 plans, 3 person targets, 1 seasonal
     pattern, 2 brand-annual, 8 brand-quarter rows (plus G8's draft). Read
     back as Haroon. If the scratchpad is gone, rebuild from
     `scripts/dev_remove_jan_mar_2027_test_plans.py`'s model. Keeps: 2026
     data, Medion ₹10 L, Fahad's Imaging plan, three Apr–Jun 2027 plans of 13 Oct.
- **Then:** close the E2E (Pass/Fail in the plan; Traceability only if a
  requirement closes); videos 14/14b (his call whether to wait, D12); rollout
  planning (Backlog "Rollout: when planning starts to count"; Jan–Mar 2027 may
  be the learning quarter, not decided).
- **Backlog, written 15 Dec:** "Cap the General Manager's plan at the part of
  the target not passed on". The brand-targets-per-person plan is Plan & Chore
  2's (`docs/Brand-Targets-Per-Person-Implementation-Plan.md`), not this session's.
- Chrome: Basheer keeps Haroon in the normal window, others in a private one.
  Merged to main and Dev (`cdf2537`); Dev database at 0072 (checked 15 Dec).
