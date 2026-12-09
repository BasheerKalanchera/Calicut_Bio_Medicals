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

## DONE 9 Dec — count fix `77fa45a`, pushed (main level with origin)
- Customer 360 "ACTIVITY (N)" updates after Log Activity (`LogActivityModal.tsx`).
  Refresh still reloads only the list (needs `ActivityTimeline.tsx`, stashed).
- Docs batch pending: archive 9 Dec entry (written), this note; 9 Dec retro at wind-up.

## NOW — Guidance experiment (9 Dec, from Plan & Chore 2), UNCOMMITTED
- Five files in the main folder, no branch, not committed:
  `ActivityTimeline.tsx`, `Customer360Screen.tsx`,
  `OpportunityDetailScreen.tsx`, `helpContent.tsx`, and NEW
  `components/HelpVideoLink.tsx`. Empty-state text + buttons (Customer 360
  Activities and Opportunities, Opportunity Stakeholders; the tab's own
  "+ Log" / "+ Add" / "+ Link" hide while empty, 9 Dec, Basheer's call) and a
  "Watch the video" link in the Account Management "?" help that opens a
  phone-shaped pop-up (Drive preview player; Drive link from Basheer).
- Checked on Dev desktop and 390 px, nothing saved; tsc, lint clean. Google's
  player asks "Allow cookies" inside the pop-up (not clicked). Known
  cosmetic point: Customer 360 buttons inherit italics.
- **9 Dec, Plan & Chore 2's message:** the five files are now in
  `stash@{0}` "guidance experiment" (pathspec, so other sessions' files were
  left alone). When Plan & Chore 2 says video 5's capture is finished: run
  `git stash pop`, check the five files are back. Never drop the stash.
  Basheer then decides keep (show files + commit message first) or drop.

## Other open (Hand Over Work finished 5 Dec; detail in the archive, 5 Dec)
- Nothing else queued to build. Server-check method: token read in-page from
  localStorage, never printed; a 390 px page frame (iframe) of `/demo`; reload
  `/demo` to restore the page. Browser tab on localhost:5173/demo, signed in
  as Haroon.
- Not mine, still modified: the Plan & Chore and parallel-build notes,
  `docs/Team-Training-December-Implementation-Plan.md`, the 04 storyboard,
  `.scratch/*`, `scripts/opportunity_quality_check.py`.
- **Open questions for Basheer:** (1) process fix (dependency-based review
  trigger, "Reviewed up to" line, P120): waits for his go; show the plan
  first. (2) Google Meet agent: what he wants it to do in a meeting is
  unanswered; offered a Backlog entry.
- Plan D11 wording (Plan & Chore's batch); fix E2E plan wording at 9b and
  step 21 (Annual Target plan).

## Parked
- Annual Target E2E section L (11 steps, three widths): re-read against the
  new screens; Tabs plan covers its L1–L3 (D11). Detail: Progress-Archive
  28–30 Oct. Dev test data left as found (Maquet ₹100 L; Medion ₹100 L).
