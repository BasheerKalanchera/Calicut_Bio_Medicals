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
  approved 16 Dec and on `main`** (Stage 3 merged 17 Dec, `0b5da3f`). E2E: Stages 1
  and 2 passed; Stage 3's last steps, 39 and 40, passed 17 Dec:
  `docs/Brand-Targets-Per-Person-Manual-E2E-Test-Plan.md`.
  **Next, in order:** (1) videos (paused, below). (2) UAT move is Sunday 20 Dec (plan already updated, 17 Dec). Kozhikode probably
  after Christmas, Bangalore perhaps 22 or 23 Dec (Basheer, 17 Dec); not fixed.
  (3) Yes to a read-only UAT check that Jan–Mar 2027 brand figures exist there.
- **NOW — Target and Plan meetings, 19–23 Dec; briefing call 16 Dec.** Page
  https://claude.ai/artifact/T8GvHV65jJ858Gm3XXmMwZ (slug
  `d3919f2d-d3fa-44f7-8706-fb64566f7a2c`, private). Page not changed as of
  16 Dec wind-up; ask whether the call happened. **Fixes proposed, not yet agreed:** item 3 drop "Brand(s)"; 5 best estimate by brand;
  9, 10, 12 add the split by brand; 13 have the split ready; 14 SBU brand targets set on
  Brand Target Tracking before 13.
  Call time needed for the WhatsApp date poll. Meeting decisions (archive
  15 Dec) still to go into `docs/Team-Training-December-Implementation-Plan.md`
  (Plan & Chore 1's file; check who owns it).
- **PAUSED 18 Dec for a few days (Basheer: low on usage credits)**: all video
  work below; ask before resuming. Dev video records stay meanwhile.
- **Target and plan videos 14, 14b, 15, 15b** (Explainer D23–D28; archive
  17 Dec). 14 (draft 5, Haroon only) and 14b (draft 3) approved 17 Dec and copied
  up to `Desktop\Cabio\Explainers`. **15b draft 2** (1 min 56 s) and **15 draft 2**
  (2 min 18 s), built after his reviews, are with Basheer, NOT approved. Both stay in `Desktop\Cabio\Explainers\drafts\` until he says
  "approved" ("looks good" is not approval). **Next:** his tweaks to both, later
  (17 Dec: "good as first cut").
  **Videos 15c (Haroon only), 16 (managers), 16b (Sales Staff; his word, not "Reps"):** started 17 Dec. Dev read
  (read-only); draft 1 scripts in `docs/explainer-storyboards/15c-…`, `16-…`, `16b-…`,
  readable copy `Desktop\Cabio\Explainers\drafts\Scripts-15c-16-16b-draft-1.txt`.
  **15c (script agreed):** draft 1 (1 min 52 s) built 17 Dec, with Basheer, NOT approved; D29. Highlights:
  `rings15c.py` (helper folder below), capture steps in its `v15c\`.
  **16, 16b (scripts agreed 17 Dec, with the new Kottayam line in 16 scene 8; split is D30):** all Dev
  records saved and both plans approved; log under "Progress" in `PLAN-video-16-records.md` (helper folder below; read it first).
  16 draft 1 (2 min 23 s) built, with Basheer, NOT approved. **Next:** (a) his answer on the KIMS line (16 scene 6,
  16b scene 5: voice says "did well", screen shows 13 of 20; suggested: "Kollam did well. KIMS Hospital Trivandrum is
  seven lakh rupees short."); (b) capture tool is stopped: `start` again, he clicks Allow and signs in as Vivek,
  capture 16b (pattern `rings16.py`, steps in `v16\`).
  Helper steps: `Desktop\Cabio\Explainers\source\capture-steps-17-dec\`
  (`rings15_draft2.py`, `rings15b_draft2.py`: the draft 2 changes). Dev records for 14–15c stay until
  all seven videos are recorded and approved; then clean up (dry run, his yes). The earlier clean-up is done.
- **Duplicate Opportunity warning:** plan Approved, pushed `244cf75`.
  **Next:** Basheer reviews the 22-step test plan; message Build when he
  says. Fahad's answer received 17 Dec (archive, Plan & Chore 1): no "Case C".
- **Parked until after the Target Plan Fixes E2E** (Basheer, 12 Dec): (1) the manual rewrite
  (A2–A4, "Target & Coverage Planning"), re-drafted from the screen code;
  its "warning still calls it short" line changes with fix 1.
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
- Offered, unanswered: builder fix for a draft locked by the player
  (archive 9 Dec "explainer videos 4 and 5").
