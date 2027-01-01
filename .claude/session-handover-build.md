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

## NOW — nothing being built; ask Basheer what is next
- Territory Map "No level" fix done: `7527d67`, pushed 31 Dec, Dev check
  passed. Left: its UAT move, with the two below (needs Basheer's yes).
- Asked, 30 Dec: Won/Lost Overview Edit is refused for Admin/GM too (only
  products can be changed by them); what should be editable is undecided.
  Sales Loss Owner box 100-user limit: later (Basheer).
- Build & Test docs batch of 30 Dec, with the retro: `a3c313a`, pushed.
- Plan pop-up mismatch wording (`f856ee7`) and Daily Activity Prev/Next
  (`8963bfa`) are pushed, 30 Dec. Left for both: the UAT move (needs
  Basheer's yes).
- Help Pages is complete on Dev (E2E 43 of 43, `f3df2fb`, pushed; Dev database
  0080). Left: its UAT move (help editor plan step 6, needs Basheer's yes);
  section 7 change committed (`708c07f`). Build & Test docs batch `280e01c`
  pushed 29 Dec.
- Not from Help, not in Backlog: Opportunity page can sit 80 px sideways on a
  1920 px window (`OpportunityDetailScreen.tsx:1860`, `pr: "50vw"`).

## Also open
- iPhone training-video check (27 Dec UAT move): waiting for the team's
  reply (Progress-Archive 29 Dec).
- No UAT connection without Basheer's yes.
