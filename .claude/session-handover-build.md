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
- UAT code is at `cc15fab` (pushed 27 Dec), database 0077, since the 27 Dec move
  (Progress-Archive 2026-12, 27 Dec). UAT fixes
  ahead of a full promotion go by the hotfix-branch route
  (`docs/Deployment-Topology.md` "Fix to UAT ahead of a full promotion").
- Server-check method: token read in-page from localStorage, never printed; a
  390 px page frame (iframe) of `/demo`; reload `/demo` to restore the page
  (Chrome won't go below 500 px wide, so the frame is how 390 px is measured).
- `npm install` here needs `--legacy-peer-deps` (old TypeScript 5/6 conflict).

## NOW — Daily Activity 100-entry fix
- Help Pages is complete on Dev (E2E 43 of 43, `f3df2fb`, pushed; Dev database
  0080). Left: its UAT move (help editor plan step 6, needs Basheer's yes);
  section 7 change is in the uncommitted catch-up plan (docs batch).
- **Daily Activity (Basheer "yes", 29 Dec):** screen loads every page and
  shows the count; the two review fixes made. 2146 backend and 142 screen
  tests, tsc, lint pass; not committed. **Next: Basheer checks on Dev**
  (backend restarted), then own `fix:` commit. UAT needs a separate yes.
- **Plan & Chore 2 wording fix (Basheer passed it on 29 Dec), waiting on
  Basheer's yes to the plan:** `TargetPlanDialog.tsx` `save()` two messages
  (~296-309) and label (~519). 1: "Your customers add up to X, but your
  brands add up to Y. Add Z more under Split by Brand so that both match."
  (manager: "Own Plan"); add "You can plan above your target." only when
  total > `teamTargets.compare_to_lakhs` (not loaded/null: leave out; GM:
  SBU target). 2: "Your brands add up to X, but your customers add up to Y.
  Raise your customer amounts by Z, or reduce the brand amounts, so that
  both match." Label: "Raise customer amounts by Z, or reduce the brand
  amounts". Wording builder in `utils/brandPlan.ts` + test; update step 14
  of `docs/Plan-vs-Actuals-Tracking-Manual-E2E-Test-Plan.md`, keep its 13
  Oct pass. Own `fix:` commit.
- Not from Help, not in Backlog: Opportunity page can sit 80 px sideways on a
  1920 px window (`OpportunityDetailScreen.tsx:1860`, `pr: "50vw"`).

## Also open
- iPhone training-video check (27 Dec UAT move): waiting for the team's
  reply (Progress-Archive 29 Dec).
- No UAT connection without Basheer's yes.
