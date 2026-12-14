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

## NOW — Target Plan Fixes E2E (waiting for Build's merge)
- Date Format Sweep shipped to Dev; post-commit checklist done (14 Dec).
- **Next: Target Plan Fixes E2E** (Plan & Chore 2, 12 Dec; section J clean-up
  as a dry run first, no UAT). Needs Build's merge to main first: not merged
  (checked 14 Dec, `git log main..worktree-build`).
- Before the merge: Build is fixing two findings from the 14 Dec review of
  `c031968`, `473bc89` (Annual Team Plans load/error handling; Save draft
  storing an unreadable customer amount as ₹0). Check they are committed on
  `worktree-build`. Main's documents that blocked the merge went in Build &
  Test's 14 Dec docs commit.
- Still to do: Dev data check (test plan P3); date and phone check steps for
  the Year view.
- `npm install` here needs `--legacy-peer-deps` (old TypeScript 5/6 conflict).
