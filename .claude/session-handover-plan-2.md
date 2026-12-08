# Handover — Plan & Chore 2 session
_Only the task actively in progress and its immediate next step. Limit 75
lines. This is the note for the second Plan & Chore session running at the
same time (`docs/Parallel-Plan-and-Chore-Sessions-Implementation-Plan.md`);
session 1 keeps `.claude/session-handover-plan.md`. Only Plan & Chore 2 edits
this note. Its Progress-Archive headings end "(Plan & Chore 2)"; its docs
batch stages with `stage_docs.py plan2`. When it ends with lines still open, the next Plan & Chore 2 picks
them up, or session 1 is offered to merge them._

## In progress
- Onboarding research paper
  `docs/Discussion-Onboarding-Adoption-AI-Helper-2026-12.md` (uncommitted):
  now Basheer's revised edition with fact fixes (8 Dec); review history in
  section 13. Open: was the shift to a leadership proposal intended (status
  line kept as his)? Next: more reviewers' comments, then a formal PDF.
  Videos: Drive for now, app's address later (Explainer D2).
- Strategy for leadership `docs/Onboarding-and-Adoption-Strategy-2026-12.md`
  (Basheer's, uncommitted): reviewed and fixed 8 Dec; links to the paper as
  its research basis. Goes in the same docs batch.
- Offered, not yet answered: a Backlog entry for in-app guidance (empty-screen
  buttons, remaining "?" help, video links). Show to Basheer first.
- 8 Dec retro written by this session (23 corrections, both sessions);
  session 1 adds an addendum if it finds more. Docs batch proposed at
  wind-up 8 Dec: the paper, the strategy, Explainer D2, the retro, this
  note and archive entry "Onboarding research paper … (Plan & Chore 2)"
  only. Session 1's "Plan & Chore 2's leftover note cleared (Plan &
  Chore)" names both sessions, so `stage_docs.py plan2` picks it up:
  unstage it by hand before committing.
- Weekly usage check (due 8 Dec) sent to Plan & Chore 1's mailbox, 8 Dec,
  Basheer's yes. Nothing more here.
- Video 4 script edits: if Basheer sends any, rebuild the changed scenes
  (`python scripts/build_explainer_video.py docs/explainer-storyboards/04-add-customer --only <ids>`)
  and check the result before handing over.
