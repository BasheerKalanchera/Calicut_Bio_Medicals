# Explainer Videos for Reps and Managers — Implementation Plan

**Status:** Approved 2026-12-03 (Basheer).
**Traceability rows:** none (training material, not an app feature).
**Design / discussion:** chat with Basheer, 3 Dec 2026; supports
`docs/User-Manual-And-Help-Catchup-Implementation-Plan.md` and the
"Adoption first" training (Backlog "Adoption first").

## Decisions

- Short explainer videos (MP4) and clickable step-by-step pages for the
  everyday workflows, for onboarding new Reps and Managers and for the
  current team; supporting material for the User Manual — Basheer, 2026-12-03
- Start with the basics, not the newer features — Basheer, 2026-12-03
- English on screen; a voice-over in another language can be added to the
  same videos later — Basheer, 2026-12-03
- Stored on a server where the sales team can refer to them — Basheer, 2026-12-03
- One trial video first: "Using the My Work screen"; the rest only after
  Basheer reviews it — Basheer, 2026-12-03
- D1. The 12 videos in section 1's list (Basheer's 8, with "lead to Won"
  split into three, a Manager version of My Work, and "close a next action
  and set the next one" added) — Basheer, 2026-12-03
- D2. Where they are stored: MP4s in a shared Google Drive folder now
  (plays on any phone, no app login); the clickable pages later from the
  app's own address, next to in-app help (Google Drive shows an HTML page
  as text, not as a page), so until then the clickable pages are used in
  training sessions only — Basheer, 2026-12-03. The "?" help panels link
  to the Drive copies (folder shared "anyone with the link can view") while
  the videos are still being made; the finished set moves to the app's own
  address on Render at the first UAT move after the adoption hold lifts,
  and the links switch then — Basheer, 2026-12-08. **Replaced 2026-12-25:**
  the team watches videos on the app's Training Videos page, from private
  Supabase storage; Google Drive is Basheer's private master copy
  (`docs/Training-Videos-Page-Implementation-Plan.md` D2, D6) — Basheer
- D3. One made-up demo customer followed through all 12 videos, set up on
  Dev under a test Rep login: a made-up hospital (e.g. "Demo Hospital,
  Kozhikode") with SonoScape Opportunities. Activities can't be deleted, so
  these rows stay on Dev; the exact list of records is shown to Basheer
  before anything is saved — Basheer, 2026-12-03
- D4. Screens captured in the app's phone layout: reps mostly use the app
  on a phone — Basheer, 2026-12-03. Width 500 px, Chrome's narrowest
  window, which still shows the phone layout (was 390 px) — Basheer,
  2026-12-06
- D5. Each video: 5–8 screens, a one-line caption each, the button to
  press highlighted — Basheer, 2026-12-03. About 2 minutes each (was
  30–60 s; the accepted trial ran 3 min 22 s with the voice-over) —
  Basheer, 2026-12-06
- D6. When a screen changes, the videos that show it are redone in the
  same catch-up as the User Manual (User Manual plan D15) — Basheer, 2026-12-03.
  **Changed 2026-12-06:** redone as the last step of the UAT move that
  brings the change, together with the manual (User Manual plan D21) —
  Basheer, 2026-12-06. **Replaced by D21 (2026-12-11).**
- D7. The trial video uses an existing Dev login and its existing data,
  with no demo setup and no saves; the demo Rep, customer and plan (D3)
  are set up only if the trial is accepted — Basheer, 2026-12-03
- D8. Trial accepted (version 8); its layout is the template for all 12
  videos: a title card, a "Why" card, "What it shows", numbered "How"
  screens (real screens, a finger that taps, orange rings on what the
  voice is talking about, one ring at a time when there are several),
  and an "Outcome" card with a short checklist; a voice-over on every
  screen, each screen held until the voice ends, plain cuts; the
  clickable page has the same screens and voice, with a dot to tap to go
  on — Basheer, 2026-12-03
- D9. Voice-over: the Indian English voice "Neerja Expressive"
  (Microsoft's online Edge voices, through the free edge-tts tool). Known
  and accepted: the script text goes to Microsoft's service, the tool is
  unofficial and could stop working (fallback: the Windows voice used in
  versions 3–7), and commercial terms are unclear (move to Microsoft's
  paid Azure speech service if the videos go outside Cabio) — Basheer,
  2026-12-03
- D10. Videos made in the customer's story order: 4, 5, 6, 7, 3, 8, 9, 10,
  11, 12, 2, then 1 remade (My Work needs the demo customer's activity
  and Opportunities to show anything) — Basheer, 2026-12-06
- D11. The demo customer (D3) is set up on Dev now, before video 4, and
  video 1 is remade with it at the end (D10) — Basheer, 2026-12-06
- D12. Demo logins: the switched-off "Test - Sales Rep" (Imaging,
  Mangalore) switched on and renamed "Demo Rep"; "Test - Area Manager"
  switched on, moved to Imaging and Mangalore, renamed "Demo Manager" and
  made Demo Rep's manager; Fahad is the colleague given the split in
  video 10 (11 until D33). The demo customer is "Demo Hospital, Mangaluru" (made-up; in
  the Rep's zone), not Kozhikode. Basheer makes the login changes on the
  Users screen and signs in himself for each capture — Basheer, 2026-12-06
- D13. Reusable production tooling (script + skill): extract the rendering
  mechanics into a generic, JSON-driven script
  (`scripts/build_explainer_video.py` taking a per-video `storyboard.json`
  and screenshots folder, running `edge-tts`, `Pillow`, `OpenCV`, and
  `ffmpeg` with `--only` partial rebuilds), and wrap the creative,
  browser-capture, and QA steps (`docs/Explainer-Video-Production-Workflow.md`)
  into a reusable `explainer-video` skill instead of keeping hardcoded
  one-off scripts in a session scratchpad — Basheer, 2026-12-06
- D14. Each video's script is built from its task section in Part A of
  the User Manual (same steps, same order, reworded for speaking, plus
  the Why and Outcome cards); the manual section is the source (User
  Manual plan D18, D19) — Basheer, 2026-12-06
- D15. The demo customer saved in video 4: "Demo Hospital, Mangaluru",
  zone Mangalore, Customer Type Multispeciality Hospital, Payer Behavior
  Unknown, no Parent Customer (made-up). The "Did you mean …?" screen is
  shown by starting a second, similar name and cancelling — nothing else
  saved — Basheer, 2026-12-07
- D16. The other tool's 3 Dec video is the template (replaces D8's v8
  layout; same parts), built with its `scripts/build_explainer_video.py`
  — reviewed 7 Dec: rebuilding video 1 from its storyboard matched the
  3 Dec video. Phone screenshots 390 px wide at 2× (replaces D4's 500 px).
  Only each video's `storyboard.json` goes in the repo; drafts (voice
  clips, working files, draft MP4) go to `Desktop\Cabio\Explainers\drafts`,
  screenshots to their own folder under `Desktop\Cabio\Explainers`, and a
  video moves to `Desktop\Cabio\Explainers` only once Basheer is happy
  with it. "Deals" in video 1's script becomes "Opportunities" when it is
  remade (D10) — Basheer, 2026-12-07
- D17. Exceptions in a workflow (a box that appears only from a later
  stage, Repeat Order, a referral, Fast-Track, trade-ins and the like):
  each video shows the common path only; an exception appears in a later
  video where the story reaches it naturally (e.g. the Indicative Value
  box at Qualified in video 8); other ways of doing a task get their own
  short video only when trainers or reps ask for one, linked from the "?"
  beside the main video; until then the User Manual covers them —
  Basheer, 2026-12-10
- D18. Help inside forms: when this was decided, the "?" was per screen
  only and pop-up forms such as New Opportunity had none. Since 28 Dec
  2026 (`2e46fcd`, Dev only, E2E pending) pop-up forms can have their own
  "?", and all help is edited on the **Help Pages** screen.
  A "Watch the video" link on the New Opportunity form, and later other
  forms, joins the in-app guidance list on hold until the guidance trial
  decision (Progress-Archive 9 Dec, Plan & Chore 2); until then video 6
  is linked from the Customer 360 and Opportunity Pipeline help (D2) —
  Basheer, 2026-12-10
- D19. Videos 3 and 7 both kept; they share the Close Next Action scenes
  (the yellow box's "Close next action" opens the same form as "Mark to
  complete"). Video 13 added: the top bar's + Log for every kind of
  activity (customer, Opportunity, training and events, Relationship
  Support, Manager Note, logging for a colleague), built later; it does
  not depend on video 3 (Basheer, 10 Dec, with D20) — Basheer, 2026-12-10
- D20. Video 3 waits for Haroon's answer on the My Work screen changes
  (since built: `docs/My-Work-Redesign-Implementation-Plan.md`, 17 Dec; videos
  1–3 are to be taken from the new screen), because it closes a next
  action from My Work and would need redoing if the screen changes. The
  other videos go ahead in the D10 order — Basheer, 2026-12-10
- D21. The current set of explainer videos are just trial runs of each
  workflow. The full set of explainer videos waits until Phase 1 settles.
  After that, the videos get periodic refreshes, with screenshots captured
  on Dev. They are no longer redone at every UAT move. Videos 8–13 go
  ahead as planned, as trial runs to see how each workflow looks from the
  user's point of view. The User Manual is still updated with every UAT
  move (User Manual plan D21). Replaces D6 — Basheer, 2026-12-11
- D22. The current versions of videos 4, 5, 6, 7 and 8 are approved as trial
  runs (6 on 10 Dec; 4, 5, 7 and 8 on 11 Dec). They will change until
  Phase 1 settles (D21) — Basheer, 2026-12-11
- D23. Three quarter-cycle videos (14–16) are made next, to see how
  user-friendly the Target → Plan → Approval workflow is in the app and
  to prepare for the managers' Sessions 2a and 2b in the second half of
  December (Team Training plan D3). The rough spots found while making
  them are the main result; the videos come second. One video per step of
  the cycle: 14 "Targets go down", 15 "Plans come up", 16 "Quarter-end
  review → next quarter's plan". Partly replaces section 4's "newer
  features later" for target plan approval — Basheer, 2026-12-11.
  Changed: a step is split into separate videos wherever its audiences may
  see different things in the app. A video shows each person only what
  the app shows them; brands' own figures, the stretch and the SBU target
  appear only in a video for Haroon (Annual Target plan D26), never shared
  with the team. Step 14 is split into 14 "Set the quarter's targets"
  (Haroon) and 14b "Your target for the quarter" (managers and reps);
  15 and 16 get the same check before scripting — Basheer, 2026-12-11
- D24. Video 16 covers only what feeds the next plan: Target vs Actuals
  for the quarter just ending, person by person and brand by brand, then
  next quarter's targets and plans. The manager's Monday check (overdue,
  visits, stuck Opportunities) moves to video 2, the manager's day-to-day
  review in My Work — Basheer, 2026-12-11
- D25. Videos 14–16 (trial runs) are captured on Dev with real logins, as
  in the Target Plan training dry run of 6 Nov: Critical Care, Haroon →
  Arun Adarsh → Vivek, so real names show on screen. The figures are
  made up — Basheer, 2026-12-11
- D26. Videos 14 and 15 use Jan–Mar 2027, the quarter the managers plan
  next. Its three old Critical Care test plans (30 Sep) were deleted from
  Dev first, with their two notifications (Progress-Archive 11 Dec) —
  Basheer, 2026-12-11. Kept over Apr–Jun 2027 after the Medion split was
  seen (its April year puts its Jan–Mar 2027 target on the 2026 page of
  Brand Target Tracking): it is the real next quarter, and video 14 says
  so in one sentence — Basheer, 2026-12-11
- D27. Videos 14 and 14b are recorded only after the Target Plan Fixes
  (`docs/Target-Plan-Fixes-Implementation-Plan.md`) are built and pass
  their E2E (`docs/Target-Plan-Fixes-Manual-E2E-Test-Plan.md`, reviewed
  12 Dec). Build & Test runs that E2E after it has finished building and
  testing the Date Format Sweep. The E2E's sections A and B follow the
  storyboards, so it rehearses the recording. The test data is removed
  after the Brand Targets per Person E2E, before recording (that plan's D6,
  16 Dec; was: in section J). After the E2E, and before recording, the
  storyboards are re-checked against the built screens: 14b scene 03
  (the warning about being short becomes the line "The other ₹15 L isn't
  passed on yet: include it in your target plan.", fix 1) and its voice
  line for that ₹15 L. Videos 15 and 16 also
  wait for the fixes. Made-up figures: Maquet ₹100 L for 2027, no
  stretch (Jan–Mar ₹15 L); Critical Care Jan–Mar ₹100 L; Arun Adarsh
  ₹60 L, Nishad K V ₹40 L, Vivek ₹45 L — Basheer, 2026-12-12
- D28. Step 15 is split into 15 "Plan your quarter" (the rep's plan and its
  approval; managers and reps) and 15b "The manager's own plan" (managers
  only, as a rep can't see it in the app; Haroon's screen is not shown).
  The intros of 14, 14b, 15 and 15b all open on "targets go down and plans
  come up". The scripts of 14 and 14b were re-checked against the built
  screens (D27) and now set and show targets brand by brand — Basheer,
  2026-12-17
- D29. A short video 15c, "Your own plan", shows Haroon how to plan the part
  of the SBU target he sells himself, and how Latheef Bhai approves it. For
  Haroon only, so 15b still leaves his screen out. New scripts say "Sales
  Staff", not "Reps" — Basheer, 2026-12-17
- D30. Step 16 is split into 16 "Review your team's quarter" (managers) and
  16b "Review your quarter" (Sales Staff), as Sales Staff can't see the
  team's figures in the app — Basheer, 2026-12-17
- D31. The updated versions of videos 14, 14b, 15, 15b, 15c, 16 and 16b
  (MP4s of 18 Dec, in `Desktop\Cabio\Explainers`) are approved. 14 and 15c
  stay for Haroon only (D23, D29) — Basheer, 2026-12-19
- D32. Videos are built in parallel by Claude and Antigravity, split so
  they never touch the same Dev records: Antigravity works in Critical
  Care (videos 2, and 3 if released); Claude works in Imaging with other
  logins and made-up customers (videos 9 and 10; 11–13 decided later).
  Every new Dev record is shown to Basheer first, named after its video.
  Each edits only its own storyboard folders; neither changes the shared
  building script without telling Basheer first. Tried first with one
  pair (Claude video 9, Antigravity video 2) to see how much usage credit
  it uses, then the rest decided. Antigravity takes its screenshots in
  Edge and Claude in Chrome, so their sign-ins stay separate (the app keeps
  its sign-in per browser) — Basheer, 2026-12-21
- D33. The split video comes before the Won video, on the same
  Opportunity as videos 8 and 9, because once it is Won only the General
  Manager can change its split (BR-FIN-08). They swap numbers: video 10 is
  now "Give a colleague a split" and video 11 "Order → … → mark Won"; Claude
  builds both (D32). Filmed as the app works today: a new Opportunity gets
  no automatic 100 % split (Backlog, BR-FIN-05), so the rep taps + Add,
  adds themselves at 60 % and Fahad (D12) at 40 % — Basheer, 2026-12-21
- D34. New video 17, "How our quarter works", on how targets, plans and
  Opportunities fit together. It is drawn, not made from app screens, and
  told with made-up hospitals. The hospital version of 30 Dec (3 min 55 s,
  `17-How-Our-Quarter-Works-Hospital-enIN.mp4`) is approved; the school
  version stays a draft — Basheer, 2026-12-30

## Figures and sources

- 21 videos — counted from the list in section 1 (12 until D19 added video 13, 10 Dec; 16 since D23, 11 Dec; 17 with 14b, D23 changed the same day; 18 with 15b, D28, 17 Dec; 19 with 15c, D29, 17 Dec; 20 with 16b, D30, 17 Dec; 21 with 17, D34, 30 Dec)
- 8 workflows — Basheer, 3 Dec 2026
- 88 next actions closed or changed vs 31 activities logged directly, one
  week — UAT server log, 24 Nov–1 Dec (Progress-Archive 1 Dec)
- 8 stages from Lead to Payment Pending; Won only after Payment Pending —
  `docs/Business-Rules.md` BR-OP-01, BR-OP-17
- Every stage change needs a note — BR-OP-22
- A new Opportunity is saved with its first activity, also when a
  marketing lead is converted — BR-OP-21
- Only the owner, their managers or Admin/General Manager change a split —
  BR-FIN-08
- My Work sections (My customers this quarter, High priority, Closing date
  passed, Not visited, Overdue next actions, Next actions due this week;
  "Showing" person picker) — `sales-os-app/src/screens/MyWorkScreen.tsx`,
  read 3 Dec 2026
- "Demo Hospital, Kozhikode" — made-up example
- Reps mostly use the app on a phone — Basheer, 3 Dec 2026

## 1. In plain terms

Each workflow gets two things: a short video the team can watch on a
phone, and a clickable page that walks through the same steps one screen
at a time. Both use real screenshots of the app with a short caption and
the button to press highlighted. One made-up customer runs through all
the videos, so watched in order they tell the whole sales cycle: the
customer is added, an Opportunity is created, visits are logged, a
colleague gets a split, and it is Won.

The screenshots come from Dev, the test copy of the app, not UAT, so no
real customer appears.

| # | Video | For |
|---|---|---|
| 1 | Using the My Work screen (**trial**) | Rep |
| 2 | Using My Work as a Manager, including the Monday check of the team (D24) | Manager |
| 3 | Close a next action and set the next one | Both |
| 4 | Add a new customer | Both |
| 5 | Log an activity at a customer | Both |
| 6 | Add a new Opportunity for a customer (with its first activity) | Both |
| 7 | Log an activity on an Opportunity | Both |
| 8 | Move an Opportunity: Lead → Qualified → Demo | Both |
| 9 | Move an Opportunity: Demo → Clinical Evaluation → Negotiation → Order | Both |
| 10 | Give a colleague a split (D33) | Owner or their manager |
| 11 | Move an Opportunity: Order → Delivery & Installation → Payment Pending → mark Won (D33) | Both |
| 12 | Convert a marketing lead into an Opportunity | Whoever works the Marketing Lead Queue (role confirmed from the code at that video) |
| 13 | The + Log button: log anything from one place (D19) | Both (Manager Note scene for managers) |
| 14 | Set the quarter's targets: seasonal pattern, brand figures and stretch, the SBU target divided among the managers (D23; not shared with the team; recorded after the Target Plan Fixes E2E, D27) | Haroon |
| 14b | Your target for the quarter: the manager's My Targets and Team Targets, the rep's My Targets (D23; recorded after the Target Plan Fixes E2E, D27) | Managers, Reps |
| 15 | Plan your quarter: the rep builds and submits the plan, the manager approves or rejects it, the reply in the bell (D23, D28) | Managers, Reps |
| 15b | The manager's own plan: Own Plan, My Team and the whole plan, submitted and approved; Team Plans (D28) | Managers |
| 15c | The General Manager's own plan: the part Haroon keeps and sells himself, approved by Latheef Bhai (D29; not shared with the team) | Haroon |
| 16 | Review your team's quarter, then check next quarter's targets and plans (D23, D24, D30) | Managers |
| 16b | Review your quarter, then revise the next plan (D24, D30) | Sales Staff |
| 17 | How our quarter works: target, plan, Opportunities and the review, as an animated story (D34) | Everyone |

**The trial video (My Work, Rep):** what the screen shows when a Rep signs
in — the summary tiles (my customers this quarter, high priority, closing
date passed, not visited, overdue next actions, next actions due this
week), tapping a tile to open its list, and opening a customer or
Opportunity from a list. Captions say what each tile means and when to
act on it. Exact steps are written from the screen's code before capture.

### On a phone

No screen changes in the app. The videos are captured at phone width (D4), so they show the screens as reps see them, and play on a phone (MP4).

## 2. Build order

1. **Demo data on Dev** (D3): list the made-up records for the trial
   (one test Rep, the demo customer and a few Opportunities and next
   actions so every My Work tile has something), show the list to
   Basheer, save only on his yes.
2. **Trial video:** write the steps and captions from `MyWorkScreen.tsx`,
   capture the screens on Dev in the browser, build the MP4 and the
   clickable page. Basheer reviews both (look, length, caption wording).
   Done 3 Dec: eight versions; version 8 accepted (D7, D8), files in
   `Desktop\Cabio\Explainers`, build script `source\build_video1_v8.py`.
3. **Adjust the method** from his review; record what changed in the
   Decisions. Done 3 Dec: D8 (template) and D9 (voice).
4. **Standardize tooling (D13):** Extract the trial renderer into
   `scripts/build_explainer_video.py` (driven by `storyboard.json`) and
   convert `docs/Explainer-Video-Production-Workflow.md` into the
   `explainer-video` skill so videos 2–12 reuse one shared pipeline.
5. **Videos 2–12 and video 1 remade**, in the order of D10, each
   reviewed before the next; the Drive folder set up (D2) once the first batch is
   accepted.

Nothing in the app changes, so nothing stops working on Dev at any step.

## 3. What could be affected

None in the app — no app code, data fetching or saving changes. Tooling
additions (`scripts/build_explainer_video.py` and the `explainer-video`
skill) sit outside the application runtime; the only writes are the demo
records on Dev in step 1, shown first.

## 4. Not in this plan (with reasons)

- Newer features (bell, comments, Sales Loss Report): Basheer chose the
  basics first (3 Dec). Target plan approval is now in, as videos 14–16
  (D23, 11 Dec).
- Voice-overs in Malayalam or Kannada: later, on the same videos
  (Basheer, 3 Dec); needs someone at Cabio to record them.
- Showing the videos inside the app: its own plan, approved 2026-12-25,
  `docs/Training-Videos-Page-Implementation-Plan.md`. It starts with six of
  the trial-run videos (D21) as they are; the rest are added later.

## 5. Business rules and records to update

- None in Business-Rules. User Manual plan: a pointer to the videos once
  the first batch is accepted.

## 6. Technical addendum

- Capture: Claude in Chrome on Dev (`localhost` frontend, Dev backend),
  signed in as the demo test Rep; screenshots at 500 px wide (D4).
- MP4: `scripts/build_explainer_video.py` (JSON-driven `storyboard.json`
  + screenshots → `edge-tts` `en-IN-NeerjaExpressiveNeural` at
  `+12%`, `Pillow` + `OpenCV` for slides/highlights/tap animations, `ffmpeg`
  to mux and concatenate with `--only` partial rebuild support),
  orchestrated via the `explainer-video` skill per
  `docs/Explainer-Video-Production-Workflow.md`; finished files in
  `Desktop\Cabio\Explainers`.
- Clickable page: one self-contained HTML file per video (images
  embedded, Next/Back), like the 2 Dec probe-sets page.
- Demo data: entered through the app's own screens (so every rule
  applies), not by script; names start with "Demo" so they are easy to
  find on Dev.
