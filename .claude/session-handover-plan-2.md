# Handover — Plan & Chore 2 session
_Only the task actively in progress and its immediate next step. Limit 75
lines. This is the note for the second Plan & Chore session running at the
same time (`docs/Parallel-Plan-and-Chore-Sessions-Implementation-Plan.md`);
session 1 keeps `.claude/session-handover-plan.md`. Only Plan & Chore 2 edits
this note. Its Progress-Archive headings end "(Plan & Chore 2)"; its docs
batch stages with `stage_docs.py plan2`. When it ends with lines still open, the next Plan & Chore 2 picks
them up, or session 1 is offered to merge them._

## In progress
- **NOW — Brand Targets per Person plan (archive 15 Dec, Plan & Chore 2).**
  `docs/Brand-Targets-Per-Person-Implementation-Plan.md`: **all three stages
  approved 16 Dec.** Test plan written for all three, not run (Stage 3: P6,
  P7, steps 33–40; its Won step uses SonoScape, as Critical Care has no Won on Dev):
  `docs/Brand-Targets-Per-Person-Manual-E2E-Test-Plan.md`.
  Basheer passed Stage 1 to Build & Test 16 Dec; it has started.
  **Agreed 16 Dec:** Build builds Stage 2 during Stage 1's E2E, from when
  Stage 1 is on `main`; Basheer starts Build then, and decides on Stage 3 separately. D32 (top line) is in the plan and
  step 22b. **Next, in order:**
  (1) Basheer's go on Stage 3, when he chooses.
  (2) Two messages, shown 16 Dec, not sent, no answer yet on who passes them on;
  show again first. *Build:* start only when all 7 steps of Stage 1 are on `main` (it lands step by step), the docs are
  committed and Basheer types `/build`; plan section 2, Stage 2 and 3 decisions,
  addendum; labels from test steps 20–40; Stage 3 after Stage 2's last commit, never mixed in one; show build steps first; no merge or
  0074 until Stage 1's E2E passes and Basheer's go; then take the E2E fixes, rebuild
  `api.ts`, re-run tests. *Build & Test:* Stage 1 reviewed and on `main`
  before its E2E; report fixes to shared code, push all before Build merges;
  Stage 2's and 3's E2E are theirs; no plan removal (P4) without Basheer's yes.
  (3) Stage 1 steps 1–6 are on `main` (`fa27125`); step 7 (0073 on Dev) is Build & Test's.
  The plan and test plan go in with this note's docs commit (16 Dec).
  (4) Yes to a read-only UAT check that Jan–Mar 2027 brand
  figures exist there. Ready by 18 Dec evening → UAT 19 Dec.
- **NOW — Target and Plan meetings, 19–23 Dec; briefing call 16 Dec.** Page
  https://claude.ai/artifact/T8GvHV65jJ858Gm3XXmMwZ (slug
  `d3919f2d-d3fa-44f7-8706-fb64566f7a2c`, private). **Fix before the call,
  proposed, not yet agreed:** item 3 drop "Brand(s)"; 5 best estimate by brand;
  9, 10, 12 add the split by brand; 13 have the split ready; 14 SBU brand targets set on
  Brand Target Tracking before 13. Kozhikode on 21 Dec suggested (update reaches UAT 19 Dec).
  Call time needed for the WhatsApp date poll. Meeting decisions (archive
  15 Dec) still to go into `docs/Team-Training-December-Implementation-Plan.md`
  (Plan & Chore 1's file; check who owns it).
- **Target Plan Fixes and videos 14/14b** (Explainer D23–D27). E2E
  complete 16 Dec; section J not needed (Basheer): one clean-up after the last
  Brand Targets stage, then the videos (D6). Build & Test's note has this.
- **Duplicate Opportunity warning:** plan Approved, pushed `244cf75`.
  **Next:** Basheer reviews the 22-step test plan; message Build when he
  says. Fahad's answer (did they know the old Hitha one existed?) awaited:
  decides an anonymised "Case C" (archive 13 and 14 Dec).
- **Parked until after the Target Plan Fixes E2E** (Basheer, 12 Dec): (1) the manual rewrite
  (A2–A4, "Target & Coverage Planning"), re-drafted from the screen code;
  its "warning still calls it short" line changes with fix 1; (2) 14b
  scene 03 voice line (Arun's ₹15 L own share); (3) EDAN/Maquet voice
  sample; made-up figures removed afterwards? Videos 15/16 wait for the
  fixes.
- **In-app guidance experiment (9 Dec):** 4 small changes (Customer 360
  Activities and Opportunities empty boxes with buttons; Opportunity page
  Stakeholders empty box; "Watch the video" in Account Management help).
  Parked 12 Dec: Basheer isn't sure the hints help, so no `git stash pop`
  (`stash@{0}` "guidance experiment"; Build & Test archive 12 Dec). On
  hold until he decides: help editor D12 (video-link box; wording in the
  9 Dec archive entry), upgrading the help catch-up plan into an in-app
  help plan, the empty-screen list, next-step nudges, a "Watch the video"
  link inside forms (Explainer D18). Detail: Progress-Archive 9 Dec
  (Plan & Chore 2). Don't add a separate Backlog entry for in-app guidance.
- Videos 4–8 approved as trial runs, MP4s copied up (D22; archive 11 Dec).
  Open: offer to add "land before the full explainer set" to the Backlog
  date sweep entry; tell Plan & Chore 1 the WhatsApp note went to the
  leadership team. Video 3 waits for Haroon (D20).
- Onboarding research paper and leadership strategy: committed `4283ac3`.
  Open: was the paper's shift to a leadership proposal intended? Next: more
  reviewers' comments, then a formal PDF.
- Offered, unanswered: builder fix for a draft locked by the player (the
  stale "ACTIVITY (n)" count: fixed by Build & Test, `77fa45a`).
  Detail: archive 9 Dec "explainer videos 4 and 5".
