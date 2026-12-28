# Handover — Plan & Chore 2 session
_Only the task actively in progress and its immediate next step. Limit 75
lines. This is the note for the second Plan & Chore session running at the
same time (`docs/Parallel-Plan-and-Chore-Sessions-Implementation-Plan.md`);
session 1 keeps `.claude/session-handover-plan.md`. Only Plan & Chore 2 edits
this note. Its Progress-Archive headings end "(Plan & Chore 2)"; its docs
batch stages with `stage_docs.py plan2`. When it ends with lines still open, the next Plan & Chore 2 picks
them up, or session 1 is offered to merge them._

_28 Dec: wound up for the day; docs batch shown to Basheer (check `git log` for it). `scripts/rename_brand.py` left out: not
run yet, commit it after its Dev dry run. 6341b4b is recorded in the help editor plan, so Plan & Chore 1 need not send that message.
Waiting on Basheer: Render bandwidth and card on file (Billing page); Ravi's last working day; Supabase active users recheck._

## In progress
- **NOW — Help Pages screen before the remaining help texts (Basheer, 28 Dec; archive 28 Dec).** Help editor plan
  (D5, D8, D9, D13–D15), its test plan (34 steps) and the help catch-up plan (D23–D25) changed, not committed. Plan reviewer's
  points approved and corrected 28 Dec. Build message given to Build & Test by Basheer himself, 28 Dec (not through the
  mailbox). Built 28 Dec; E2E under way (Build & Test). **Next:** Basheer's trial after the E2E (test plan section F); copy the corrected texts into section 7.
  After the trial: the other 9 texts (Help Pages included); Insights Dashboard's can point to the two "Review your quarter" videos. First load = 19 of 28 texts: 15 agreed, 2 drafts (Product Catalog, User Directory), 2 video pointers (My Work, Target & Coverage Planning; D24).
- **Training Videos page:** on UAT since 27 Dec; only the iPhone check is open (Build & Test).
- **Plan visibility fix:** parked 26 Dec (Basheer); `docs/Plan-Visibility-Implementation-Plan.md` stays Draft.
- **NOW — plan reviewer trial (Basheer's yes, 20 Dec; archive 20 Dec).** `.claude/agents/architect-reviewer.md`
  saved and pushed (`e51aa00`). Trial 1 done (Duplicate Opportunity plan): 5 findings, all real;
  plan, test plan and BR-OP-23 corrected with Basheer's yes. Trial 2 (Demo Qualification): 5 findings, all real,
  in the archive. **21 Dec: standing step, enforced by `plan_decisions_guard.py`** (tests 7/7; archive 21 Dec; committed `22fc4e7`;
  Plan & Chore 1 told). **Next:** Basheer's answer on point 1 (asked 21 Dec: demo date boxes from Qualified, start date required before sending), then 2–4; then correct.
- **Video 10 (split to Fahad): approved and copied to `Desktop\Cabio\Explainers` 28 Dec** (archive 28 Dec).
  Storyboard goes in the evening docs batch. **NOW:** video 11, Order → mark Won (D33): draft built 28 Dec
  (`11-move-order-to-won`, 25 scenes, tabs added). **Decided 28 Dec: the Opportunity is NOT marked Won on Dev**; it stays at
  Payment Pending, Active. The key points card opens with "The Opportunity is now Won." instead; `15_overview_won` stays
  in `held_scenes`. **Next:** his final yes on the draft, then copy the MP4 to `Desktop\Cabio\Explainers`; storyboard in the docs batch.
- **Target and Plan meetings: held** (Bangalore 23 Dec, Kozhikode 24 Dec; archive 25 Dec). Briefing page
  https://claude.ai/artifact/T8GvHV65jJ858Gm3XXmMwZ (private): its proposed fixes were never agreed; the meetings are
  over, so drop them unless Basheer wants to reuse the page. Meeting decisions (archive 15 Dec) still to go into
  `docs/Team-Training-December-Implementation-Plan.md` (Plan & Chore 1's file; check who owns it).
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
- **Brand ELECTROSCIENCE → ELECTROGENICS** (confirmed 28 Dec; archive 28 Dec): four product questions sent to
  Haroon 28 Dec, awaited. `scripts/rename_brand.py` written, not run, not committed. **Next, on his reply:** dry run on
  Dev (question must name the script), then Dev, then UAT, each on Basheer's yes; then Murk's, SUT and Orchid.
- **Progress entries:** 18, 19, 20 and 21 Dec were shown to Basheer (saved conversations, checked 26 Dec); 25 and 22 Dec
  shown 26 Dec. 23 and 24 Dec: trainings only, no entry made.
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
  leadership team. Video 3 (D20): the My Work changes it waited for
  are on UAT since 20 Dec; ask Basheer whether to resume.
- Onboarding research paper and leadership strategy: committed `4283ac3`.
  Open: was the paper's shift to a leadership proposal intended? Next: more
  reviewers' comments, then a formal PDF.
- Offered, unanswered: builder fix for a draft locked by the player (archive 9 Dec).
