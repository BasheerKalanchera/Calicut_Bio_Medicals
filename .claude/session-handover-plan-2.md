# Handover — Plan & Chore 2 session
_Only the task actively in progress and its immediate next step. Limit 75
lines. This is the note for the second Plan & Chore session running at the
same time (`docs/Parallel-Plan-and-Chore-Sessions-Implementation-Plan.md`);
session 1 keeps `.claude/session-handover-plan.md`. Only Plan & Chore 2 edits
this note. Its Progress-Archive headings end "(Plan & Chore 2)"; its docs
batch stages with `stage_docs.py plan2`. When it ends with lines still open, the next Plan & Chore 2 picks
them up, or session 1 is offered to merge them._

_Refreshed 25 Dec, evening; nothing committed today: docs batch due at the end of the day (`stage_docs.py plan2`, his yes).
Next: that batch, then video 10 final review, Demo Qualification point 1, video 11 (Dev records shown first, as Demo Rep).
Waiting on Basheer: Render bandwidth and card on file (Billing page); Ravi's last working day. 27 Dec: recheck Supabase active users._

## In progress
- **NOW — Training Videos page (plan Approved 25 Dec; archive 25 Dec).** `docs/Training-Videos-Page-Implementation-Plan.md`;
  its section 5 documents updated, not committed. Basheer reviewed it; Dev trial message sent to Build & Test 25 Dec. **Next:** the trial's result (Build & Test).
- **NOW — SECURITY, UAT table rights (25 Dec; archive).** Check run: direct logins can read and change all 44 tables,
  19 without row security. UAT's Data API is off (Basheer, 25 Dec). Removal agreed: the plan's D17, in its UAT move.
  In the docs batch: the plan, `scripts/uat_signin_check.py`.
- **NOW — plan reviewer trial (Basheer's yes, 20 Dec; archive 20 Dec).** `.claude/agents/architect-reviewer.md`
  saved and pushed (`e51aa00`). Trial 1 done (Duplicate Opportunity plan): 5 findings, all real;
  plan, test plan and BR-OP-23 corrected with Basheer's yes. Trial 2 (Demo Qualification): 5 findings, all real,
  in the archive. **21 Dec: standing step, enforced by `plan_decisions_guard.py`** (tests 7/7; archive 21 Dec; committed `22fc4e7`;
  Plan & Chore 1 told). **Next:** Basheer's answer on point 1 (asked 21 Dec: demo date boxes from Qualified, start date required before sending), then 2–4; then correct.
- **NOW — video 10, split to Fahad (D33: renumbered, split before Won; archive 21 Dec).**
  Draft MP4 (119.5 s, with "Fa-had", new scene 7 from Fahad's bell) in `drafts\10-...`; capture stopped.
  **Next:** Basheer's final review 22 Dec (open: "Once Won" vs "After that"; "team mate" wording); then video 11.
- **NOW — Target and Plan meetings, 19–23 Dec; briefing call 16 Dec.** Page
  https://claude.ai/artifact/T8GvHV65jJ858Gm3XXmMwZ (slug
  `d3919f2d-d3fa-44f7-8706-fb64566f7a2c`, private). Page not changed as of
  16 Dec wind-up; ask whether the call happened. **Fixes proposed, not yet agreed:** item 3 drop "Brand(s)"; 5 best estimate by brand;
  9, 10, 12 add the split by brand; 13 have the split ready; 14 SBU brand targets set on
  Brand Target Tracking before 13.
  Call time needed for the WhatsApp date poll. Meeting decisions (archive
  15 Dec) still to go into `docs/Team-Training-December-Implementation-Plan.md`
  (Plan & Chore 1's file; check who owns it).
- **Quarter cycle page** (private, https://claude.ai/artifact/5YkvLjdpPY3h7oLshsmydW;
  archive 19 Dec): Target, Planning, Execution (Sales Staff / Managers buttons),
  Review. Done 19 Dec; show it to the team only after the 20 Dec UAT move.
- **Target and plan videos 14–16b** (Explainer D23–D31; archive 17 and 19 Dec):
  all seven approved 19 Dec (D31). MP4s of 18 Dec in `Desktop\Cabio\Explainers`.
  **Next:** clean up the made-up Dev records (list and dry run first, his yes). Records of
  16 and 16b: "Progress" in `PLAN-video-16-records.md`, in
  `Desktop\Cabio\Explainers\source\capture-steps-17-dec\`; activities can't be deleted.
  Scripts of 4–8 and 14 changed 19 Dec, not by this session; Basheer committed them
  (`59c67b8`). Not checked: whether the MP4s of 4–8 match the changed scripts.
- **Duplicate Opportunity warning:** plan Approved, pushed `244cf75`.
  **Next:** Basheer reviews the test plan (25 steps); message Build when he
  says. Fahad's answer received 17 Dec (archive, Plan & Chore 1): no "Case C".
- **User Manual** (A2–A4, "Target & Coverage Planning"): after the UAT move, not
  urgent; the videos help the team more (Basheer, 19 Dec, to Plan & Chore 1). Re-draft
  from the screen code; its "warning still calls it short" line changes with fix 1.
- **Brand name ELECTROSCIENCE → "Electrogenics"?** (20 Dec; archive 20 Dec, Plan & Chore 2): message
  sent to Haroon by Basheer; awaiting the name and spelling, and whether "Murkz" is a different
  product. Nothing changed. **Next, on Haroon's yes:** rename script (brand and its one product),
  Dev first, then UAT, each on Basheer's yes.
- **18 Dec progress entry:** 19 and 20 Dec entries done; 18 Dec's not confirmed finished. Offer it.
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
- Offered, unanswered: builder fix for a draft locked by the player (archive 9 Dec).
