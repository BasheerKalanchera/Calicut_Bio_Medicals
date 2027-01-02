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

## NOW — "How do I…?" step 4 built and reviewed, NOT committed (2 Jan)
- `/code-review` (with `7a703f2`) done, its 6 points fixed (2 Jan),
  including one server line (`help/service.py`: a common task now creates
  its screen's help row). pytest 2230 passed, 10 skipped; vitest 161 of 162
  (Daily Activity timeout, passes alone); tsc, lint, MUI, ruff pass. Not
  checked in a browser. BR-ACT-12, matrix, Training Videos plan updated.
- Next: show the commit; then (ask first, Dev DB) enter the 7d/7c answers.

## Earlier — step 3 committed and pushed, `0f794c7` (1 Jan)
- Partial by design: step 4 (the page itself) is next; check in before it.
- Second `/code-review` (up to `0f794c7`) done; its 6 points fixed,
  committed and pushed, `ee0809b` (1 Jan). Third review (`ee0809b`) done,
  its 4 points fixed, pushed `7a703f2` (1 Jan), itself not reviewed
  (vitest 155, lint 0 errors). "Reviewed up to `ee0809b`" not yet in the
  plan's table. Next: check in for step 4 (review `7a703f2` with step 4's code unless
  Basheer says otherwise). Help Pages' own help is Plan & Chore 2's to
  enter (plan section 7c); this session saved none of it.
  `DailyActivityReportScreen.test.tsx` times out (5 s) in the full run,
  passes alone. (Basheer sent the step 3
  message to Plan & Chore 2, 1 Jan.) Not checked in a
  browser. pytest 2230 passed, 10 skipped; vitest 151; lint 0 errors.

- Step 2 `3b09d0e`, Dev database `0081 (head)`.
- Step 4 can reuse `utils/helpSearch.ts` (search box added to the FAQs tab,
  Basheer 1 Jan; not in the plan).

## Also done or waiting
- Territory Map "No level" fix done: `7527d67`, pushed 31 Dec, Dev check
  passed. Left: its UAT move, with the two below (needs Basheer's yes).
- Asked, 30 Dec: Won/Lost Overview Edit is refused for Admin/GM too (only
  products can be changed by them); what should be editable is undecided.
  Sales Loss Owner box 100-user limit: later (Basheer).
- Build & Test docs batches, with retros: 30 Dec `a3c313a`, 31 Dec
  `dccd69d`, both pushed.
- Plan pop-up mismatch wording (`f856ee7`) and Daily Activity Prev/Next
  (`8963bfa`) are pushed, 30 Dec. Left for both: the UAT move (needs
  Basheer's yes).
- Help Pages is complete on Dev (E2E 43 of 43, `f3df2fb`, pushed; Dev database
  0080). Goes to UAT only together with the "How do I…?" page (D19, on
  Basheer's yes). Section 7 change committed (`708c07f`). Build & Test docs batch `280e01c`
  pushed 29 Dec.
- Not from Help, not in Backlog: Opportunity page can sit 80 px sideways on a
  1920 px window (`OpportunityDetailScreen.tsx:1860`, `pr: "50vw"`).

## Also open
- iPhone training-video check (27 Dec UAT move): waiting for the team's
  reply (Progress-Archive 29 Dec).
- No UAT connection without Basheer's yes.
