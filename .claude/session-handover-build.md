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

## NOW — Help Pages (`docs/In-App-Help-Editor-Implementation-Plan.md`), step 3 (28 Dec)
- Steps 1-2 and the review fixes are pushed (`9272503`, `2e46fcd`, `6341b4b`);
  bullet fix `5c624d5`. Dev database at 0078.
- E2E on Dev: 27 of 34 passed, 10 and 11 dropped; results in the test plan,
  summary in Progress-Archive 2026-12 (28 Dec).
- Next: step 30, Basheer's judgement on the 19 help texts (layout fixes come
  here; wording they edit on Help Pages, copied into section 7 of the help
  catch-up plan). Steps 31-34 after all 28 texts load (plan step 5, not yet
  to be done). Nothing to UAT.
- P1, P2 not recorded (ask if the Dev backend was restarted).
- Not from Help, not in Backlog: Opportunity page can sit 80 px sideways on a
  1920 px window (`OpportunityDetailScreen.tsx:1860`, `pr: "50vw"`).

## UAT move done 27 Dec (plan steps 1-7 and 9); iPhone check open
Plan: `docs/UAT-Promotion-2026-12-27-Plan.md`. Next: (1) a team member with an
iPhone plays a training video (step 8 / test step 15: full screen, else drop
`playsInline` there; a stalled connection spins, left as is). Basheer sent
the team WhatsApp message 27 Dec (archived); waiting for a reply.
(2) Records written, `038733c`, pushed. Next week: User
Manual "Training Videos" section. Before UAT is ever restored: re-run video
rule (Backlog).
**"Plan your quarter for Managers" video** (`cc15fab`): on UAT and checked by
Basheer 27 Dec; records committed and pushed (`5416e67`). Nothing more to do
on the video; only the iPhone check above is open. Wound up 27 Dec: retro and
this note pushed (`997b082`).

- No UAT connection without Basheer's yes.

