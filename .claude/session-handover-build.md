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
  390 px page frame (iframe) of `/demo`; reload `/demo` to restore the page
  (Chrome won't go below 500 px wide, so the frame is how 390 px is measured).
- `npm install` here needs `--legacy-peer-deps` (old TypeScript 5/6 conflict).

## NOW — Target Plan Fixes E2E: 43 of 44 passed; only J left, deferred (16 Dec)
- **G8 passed 16 Dec** (Haroon, then Arun's pop-up). It first failed: Haroon's
  Plan pop-up showed a "My team" box and Save draft was refused. Fixed in
  `c055236` (`fix:`): role checked first in `utils/teamAmountBox.ts`;
  reviewed (medium, one gap fixed); 79 npm tests, tsc, lint clean; backend
  untouched. D2 stays (Plan & Chore): no "My team" for the General Manager
  or Admin. Pushed 16 Dec with docs commit `b9f49c8`; `main` = `origin/main`.
  Plan/test-plan "Built" lines and the D16 note updated after the push
  (post-commit checklist), **not committed yet**.
- Earlier code on `main` and pushed: `6a571b4` (D15), `98450de` (D16 and
  wording fixes), docs batch `d2c23a8`. Scorecard check OK 16 Dec (42 Done,
  6 Partial, 1 Not started); no requirement closes with this fix.
- **J WAITS (Basheer, 16 Dec; Brand Targets plan D6).** The Jan–Mar 2027 data
  stays on Dev for the Brand Targets E2E (Stage 1 needs Arun, Nishad and
  Vivek's targets without a brand split). J runs after the last Brand Targets
  stage is tested, extended to the new brand figures. Dev now holds, for
  Critical Care Jan–Mar 2027: Arun ₹60 L (plan Rejected ₹65 L), Nishad ₹40 L,
  Vivek ₹45 L, and Haroon's G8 draft of ₹10 L (Needs Brand Split).
  **J (Dev clean-up): dry run done 15 Dec, apply NOT done.** Needs his explicit
  yes. Script `dev_remove_jan_mar_2027_e2e.py` in the 15 Dec scratchpad
  (`.../claude/s/850526916017/scratchpad/`), `--apply` to write (rolls back
  without it); expected 3 plans, 3 person targets, 1 seasonal pattern,
  2 brand-annual, 8 brand-quarter rows, plus G8's draft. Read back as Haroon.
  If the scratchpad is gone, rebuild from
  `scripts/dev_remove_jan_mar_2027_test_plans.py`'s model. Keeps: 2026 data,
  Medion ₹10 L, Fahad's Imaging plan, three Apr–Jun 2027 plans of 13 Oct.
- **Next:** (1) Basheer's yes to a small docs commit for the post-push
  paperwork (plan, test plan, this note). (2) Videos 14/14b wait for the last
  Brand Targets stage (D12 / D6). (3) Brand Targets Stage 1 starts only when
  Plan & Chore 2 says the plan is Approved. The "left for you" line is not
  built here: it is Stage 2 (D25). (4) The daily retro is written at wind-up.
- **Backlog, written 15 Dec:** "Cap the General Manager's plan at the part of
  the target not passed on". The brand-targets-per-person plan is Plan & Chore
  2's (`docs/Brand-Targets-Per-Person-Implementation-Plan.md`), not this session's.
- Chrome: Basheer keeps Haroon in the normal window, others in a private one.
  Merged to main and Dev (`cdf2537`); Dev database at 0072 (checked 16 Dec).
  My test tab is signed in as Arun Adarsh (16 Dec, after the Area Manager check).
