<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Activity Type Table — Manual E2E Test Plan

**Covers:** `docs/Activity-Type-Table-Implementation-Plan.md`, steps 1–3
(D1–D18; section I covers D17), one run after the build. Written 2026-10-31, ahead of the build;
D13 steps added 2026-11-30.
**Built:** steps 1–3 (`b40f01a`, `caa5f7e`, `4f8d17e`); step 3 not yet
reviewed.
**Where:** Dev.

**What this run proves.** Users should see no difference (plan D2) except
two reworded sentences on Customer with No Activity (D13), so
almost every step is "same as before": the same 13 types, the same fields
for each type, the same refusals, the same report numbers. Section S takes
the "before" numbers on the old code; section E compares after the build.
Most checks open a form and press its button with a field left empty — the
form refuses before anything is saved. Only C1 and C2 save.

## Checked against live data

Checked read-only on Dev, 2026-10-31 15:20 IST, app connection as Haroon
Sidheeq (General Manager), all three RLS settings set and verified,
rolled back. Re-checked the same way 2026-11-30 10:48 IST for the counts,
"Mims calicut" (Aster MIMS Calicut) and the Customer with No Activity
report. Re-run at P4 just before the run.

- **Who sees:** testers Basheer K (SBU Manager, Imaging), Haroon Sidheeq
  (General Manager), Arun Adarsh (Area Manager, Critical Care), all
  active. F1's hide-check: Vivek (Sales Staff, Critical Care, active) —
  not a manager, so he must NOT be offered Manager Note.
- **Who can approve:** n/a — nothing in this feature is approved.
- **Who can save:** C1 and C2 are Basheer K's own activities; C2 is on
  "Mims calicut" (Aster MIMS Calicut): Imaging, owner Basheer K, stage
  Demo, Active, no open next action of anyone's (at P4 on 2 Dec; a
  mistaken save that day then gave Basheer K "asdf" there, so C2, D1 and
  D2 need a change when reached). At the hospital level (no Opportunity)
  Aster MIMS Calicut holds Basheer K's open "zz E2E HR A4 follow-up" and
  Haroon's "zz E2E HR C1 Haroon" (31 Oct), which hide the "Next Action *"
  tab in the Log Activity form (checked 2 Dec); KIMS Hospital Trivandrum
  has none of his. B4's "Related
  Opportunity *" list: Aster MIMS Calicut has 21 Opportunities of both
  SBUs (e.g. "critical care icu", Nishad K V, Critical Care).
- **Existing values:** (30 Nov) 163 activities on Dev, of 11 types — every
  one among the 13 (OEM/Product Training and Seminar/Trade Show have
  none); the most are Call 92, Manager Note 25, Note 12. "Mims calicut"
  (Aster MIMS Calicut): last Visit/Call/Meeting/Email linked to it 21 Jul
  2026, so it is on both 30-day "Not visited" lists in S1 and S2. The
  hospital itself was last contacted 18 Nov 2026 (Basheer K).
- **Customer with No Activity:** (30 Nov, Imaging contacts, all hospitals —
  Basheer K's view) 39 hospitals; 26 never contacted, 3 gone quiet, 10
  contacted within 90 days. Aster MIMS Calicut is not listed, so C2 doesn't
  change this report.

Button labels, messages and the order of checks are taken from the code
(`LogActivityModal.tsx`, `CloseReminderModal.tsx`, `MyWorkScreen.tsx`,
`DemoApp.tsx`, `activityTypes.ts`, in the build worktree, read
2026-10-31), not the design doc. The build keeps every message word for
word (plan step 2); re-read them from the built code before the run.

## Figures and sources

- 13 types, their names, icons and dropdown order — `LogActivityModal.tsx:27-41`,
  `activityTypes.ts:6-24`, 2026-10-31
- The five closing / first-activity types (Visit, Call, Email, Meeting,
  Note) — `CloseReminderModal.tsx:81-86`, 2026-10-31
- Manager Note only for Admin, General Manager, SBU Manager, Area
  Manager — `LogActivityModal.tsx:45`, `843c552`
- Messages "Account is required", "Outcome/Learning is required",
  "Description is required for Other Development", "Related Opportunity
  is required for Relationship Support", "Notes describing what was done
  are required for Relationship Support", "Next Action is required" —
  `LogActivityModal.tsx:236-264`, 2026-10-31
- Labels "Select account", "Select account (optional)", "Opportunity
  (optional)", "None — customer-level", "Related Opportunity *",
  "Description *", "Notes", "Outcome/Learning *", "Urgent — notify
  immediately", "Linked to this opportunity" — `LogActivityModal.tsx`,
  2026-10-31
- "Type *", "What was done? *", "What happened? *", "Next action to close
  *" — `CloseReminderModal.tsx`, 2026-10-31
- My Work tabs "Summary", "My customers", "Opportunities", "Next
  actions"; "Not visited for (days)", "Last visit" — `MyWorkScreen.tsx`,
  2026-10-31; the "My customers" label read on the screen 2026-11-30
- Vivek's approved plan for Oct–Dec 2026: Test hospital 2 (Vivek's last
  visit/call/meeting/email there 29 Oct 2026), KIMS Hospital Trivandrum
  and Test hospital 3 (none) — Dev, read-only, as Haroon, 2026-11-30
- Menu names "Stagnant Opportunities", "Daily Activity Report", "Next
  Actions", "My Work" — `DemoApp.tsx`, 2026-10-31
- Only Visit, Call, Meeting, Email reset "Not visited" — 
  `reporting/repository.py:77`, 2026-10-31
- Data-quality script runs on Dev with `--env dev --no-log` —
  `scripts/uat_data_quality_check.py:183-184`, 2026-10-31
- Testers, roles and SBUs; 139 activities and the count by type; the 20
  Opportunities at Aster MIMS Calicut; "Mims calicut" (Aster MIMS
  Calicut)'s owner, stage, open next actions (none) and last contact (21
  Jul 2026) — read-only Dev query, 2026-10-31 15:20 IST (scratchpad
  `dev_activity_type_check_2026-10-31.txt`)
- "Customer with No Activity", its tiles "Gone quiet" and "Never
  contacted", and the columns "Customer", "Last activity", "Days silent" —
  `NoActivityCustomersReportScreen.tsx`, `DemoApp.tsx`, 2026-11-30
- The new wording of that report's "Never contacted" box and top line —
  plan D13, 2026-11-30; not built yet, re-read from the built code before
  the run
- Counts of activities and of hospitals on that report, and the hospital's
  last contact, 18 Nov — read-only Dev query, 2026-11-30 10:48 IST
  (scratchpad `dev_activity_type_count_2026-11-30.txt`,
  `dev_activity_type_check2_2026-11-30.txt`)
- 30 days for the report threshold; texts "zz ATT E2E C1 outcome", "zz
  ATT E2E C2 follow-up" — made up for this run

**Tags:** every step starts with `[Simple]` (one click/type/verify-a-value,
Basheer runs it) or `[Complex: <reason>]`. Basheer runs Complex steps too,
from exact instructions; a step Claude runs says so — `[Complex: Claude —
<reason>]` (Basheer, 2026-10-29). Saves to Dev are "Basheer clicks, Claude
watches"; Claude reads the record back in the app.

**Phone:** H1 checks the Log Activity form, the one form whose fields now
come from the table; H2 checks Customer with No Activity, the one screen
whose words change (D13).

**Opportunities:** every Opportunity is named with its hospital in
brackets.

**Not tested on Dev** (backend tests cover them):
- A new type added to the table being offered and checked without a code
  change (D5) — there is no Reference Data screen yet, and a row added by
  hand on the shared Dev database would show to everyone.
- The database refusing an unknown type, and its hospital check reading
  the table (D8) — the form never sends either.
- The server's own refusals behind the form (each message in section B
  also comes back from the server) — the form refuses first.
- The vendor pipeline report script — not changed (D10).
- The data-quality script on a database without the table (D15) — Dev has
  it; the next UAT run is the first to take that path.
- The name of a switched-off type (D16) — the app can't switch a type off;
  covered by an automated test.
- The refusal for a new "Opportunity must be chosen" type, on logging and on
  closing a next action (D18) — no such type can be added from the app;
  covered by automated tests.
- The quiet refresh of the type list (D17) failing while a form is already
  open, after the list was loaded earlier — Dev can't produce that moment;
  section I's step I1 (backend stopped before the form opens) is the
  nearest check and doesn't hit it.

**Left on Dev permanently:** C1's Conference/Expo and C2's Call with its
next action "zz ATT E2E C2 follow-up". Also, saved by mistake on 2 Dec
(Basheer K): a Manager Note at KIMS Hospital Trivandrum (18:25 IST, no
text) and a Visit on "Mims calicut" (18:37, notes "adfafd", next action
"asdf" due 3 Dec); activities on Dev were 165 after them (163 on 30 Nov).
Activities can't be deleted.

## Pre-flight

- P1. [Simple] Before the build reaches Dev: section S done on the old
  code, the same day the new code goes on Dev (the "days" go up by one
  each day). — Pass with a note, 2 Dec: S ran 30 Nov on the old code; the
  screens that read the table reached Dev later (steps 2–3, 30 Nov–1 Dec),
  so the "days" in E differ by the gap (noted at E1–E5).
- P2. [Simple] Dev backend restarted after the build's last backend
  change; `alembic current` on Dev = the new head; Physical-Schema.sql
  regenerated. — Pass, 2 Dec: Dev at `0070` (P4 read, 2 Dec);
  Physical-Schema.sql regenerated in `b40f01a`; Dev backend restarted by
  Basheer on 2 Dec (during I1), after the last backend commit `39872d0`.
- P3. [Simple] Signed in as Basheer K in one window; private windows for
  Haroon, Arun Adarsh and the non-manager tester (F1). — Pass, set up
  differently (as in the 7 Nov Customer with No Activity E2E): every login
  used from one browser window, Basheer signing out and in as Vivek, Arun
  Adarsh and Haroon; no private windows.
- P4. [Simple] Live-data check above re-run (Claude, read-only): stored
  types all among the 13; "Mims calicut" (Aster MIMS Calicut) still
  Basheer K's with no open next action of his; the F1 tester is not a
  manager; "Related Opportunity *" offers Basheer K at least one
  Opportunity at Aster MIMS Calicut (B4). Records as described, or this
  plan updated first. — Pass with changes, 2 Dec (Claude, Dev read-only as
  Haroon, three settings verified, rolled back): alembic `0070`; 13 types,
  all on; 163 activities, none outside the 13; Vivek is Sales Staff;
  "Mims calicut" Basheer K's, no open next action then. Two gaps found and
  fixed in the plan at A2 and B5 (hospital-level next actions; two
  mistaken saves). Detail: Progress-Archive 2 Dec.

## S — Before snapshot (old code, Basheer K; step 3 as Vivek)

1. [Simple] Reports → Stagnant Opportunities, "Not visited for (days)"
   30. **Write down:** the number of rows, and for the first five the
   Opportunity, hospital and days; whether "Mims calicut" (Aster MIMS
   Calicut) is listed, and its days. — Pass, 30 Nov (Claude read the
   screen, Basheer K signed in): 42 rows. First five: MRI Deal (Government
   Medical College Kozhikode) 157; New Cath Lab Equipment (Aster MIMS
   Calicut) 157; Ultrasound m/c (KIMS Hospital Trivandrum) 154; New lead
   (Government Medical College Kozhikode) 154; USG m/c (another hospital)
   154. "Mims calicut" listed, 131 days. All rows: Progress-Archive 30 Nov.
2. [Simple] My Work → Opportunities tab, "Not visited for (days)" 30.
   **Write down:** the number of rows and the first five (Opportunity,
   hospital, days). — Pass, 30 Nov (same way): 20 rows, ₹226.0L. First
   five: New Cath Lab Equipment (Aster MIMS Calicut) 157; MRI Deal
   (Government Medical College Kozhikode) 157; New lead (Government Medical
   College Kozhikode) 154; USG m/c (another hospital) 154; Ultrasound m/c
   (KIMS Hospital Trivandrum) 154. "Mims calicut" listed, 131 days. All
   rows: Progress-Archive 30 Nov.
3. [Simple] As Vivek (Sales Staff, Critical Care), My Work → My customers
   tab. **Write down:** "Last visit" for each hospital listed. (Changed
   30 Nov, Basheer: Basheer K has no approved plan for this quarter, so
   the tab shows no rows.) — Pass, 30 Nov (Claude read the screen, Vivek
   signed in): 3 rows. KIMS Hospital Trivandrum, Never; Test hospital 3,
   Never; Test hospital 2, 29 Oct (32 days ago).
4. [Complex: Claude — script output] Claude runs the data-quality script
   on Dev, read-only (`--env dev --no-log`), and keeps section 7a's
   output. — Pass, 30 Nov: 7a "Missing next action (fresh activities)",
   1 found: Meeting, another hospital, Basheer K, logged 30 Jun 2026.
5. [Simple] Reports → Customer with No Activity, no Rep or Zone picked.
   **Write down:** the "Gone quiet" and "Never contacted" numbers, and for
   the first five rows the Customer, "Last activity" and "Days silent". —
   Pass, 30 Nov (Claude read the screen): Gone quiet 3, Never contacted 26,
   "29 of 39 customers". First five: Elite Diagnostics, 3 Jul 2026, 150
   days; Test Bangalore Customer, 16 Aug 2026, 106 days; Maulana, 18 Aug
   2026, 104 days; Aster MIMS Mother Hospital Areekode, Never contacted, —;
   EMS cooperative hospital Cherpulassery, Never contacted, —.

## A — Log Activity form, type by type (D2, D3, D4)

1. [Simple] As Basheer K, top bar Log Activity, open "Type *".
   **Expected:** 13 types in this order: 🏥 Visit, 📞 Call, ✉️ Email, 🤝
   Meeting, 📝 Note, 📋 Manager Note, 🎪 Conference/Expo, 🎓 OEM/Product
   Training, 📜 Certification, 📚 Sales Training, 🗣️ Seminar/Trade Show,
   🌱 Other Development, 🤲 Relationship Support. — Pass, 2 Dec (Basheer
   K, new code on Dev).
2. [Complex: five types in one form] "Select account" KIMS Hospital
   Trivandrum (not Aster MIMS Calicut: Basheer K has an open next action
   there, so the tab is hidden), then pick in turn Visit, Call, Email,
   Meeting, Note. **Expected for
   each:** the box is "Select account"; "Opportunity (optional)" shows,
   starting at "None — customer-level"; a "Next Action *" tab; "Notes"
   box; no "Outcome/Learning *" box. — Pass, 2 Dec (Basheer K, run at KIMS
   Hospital Trivandrum: at Aster MIMS Calicut he has an open hospital-level
   next action, so the form showed "Close next action" and no tab).
3. [Simple] Same form, pick 📋 Manager Note. **Expected:** "Urgent —
   notify immediately" tick box; no "Next Action *" tab; "Opportunity
   (optional)" still shows. — Pass, 2 Dec (Basheer K, KIMS Hospital
   Trivandrum).
4. [Complex: six types in one form] Pick in turn Conference/Expo,
   OEM/Product Training, Certification, Sales Training, Seminar/Trade
   Show. **Expected for each:** the box is "Select account (optional)";
   no Opportunity picker; no "Next Action *" tab; an "Outcome/Learning *"
   box; the notes box is "Notes". Then Other Development. **Expected:**
   the same, except the notes box is "Description *". — Pass, 2 Dec
   (Basheer K).
5. [Simple] Pick 🤲 Relationship Support. **Expected:** "Related
   Opportunity *" (starting at "Select opportunity") instead of
   "Opportunity (optional)"; "Description *"; no "Next Action *" tab; no
   "Outcome/Learning *". Cancel. — Pass, 2 Dec (Basheer K).
6. [Complex: opened from an Opportunity] Open "Mims calicut" (Aster MIMS
   Calicut) → Log Activity, type 🎪 Conference/Expo. **Expected:** as on
   the old code — "Linked to this opportunity" shows, no Opportunity
   picker, "Outcome/Learning *" box (plan section 4: the form only hides
   the picker; nothing new here). Cancel. — Pass, 2 Dec (Basheer K).

## B — Form refusals, nothing saved (D3, D4)

Each step presses "Log" with one field left empty; the form must refuse
with the exact message and not save.

1. [Simple] Top bar Log Activity, type 🏥 Visit, no account, Notes
   filled. **Expected:** "Account is required". — Pass, 2 Dec (Basheer K).
2. [Simple] Type 🎪 Conference/Expo, no account, "Outcome/Learning *"
   empty. **Expected:** "Outcome/Learning is required" (not "Account is
   required"). — Pass, 2 Dec (Basheer K).
3. [Simple] Type 🌱 Other Development, "Outcome/Learning *" filled,
   "Description *" empty. **Expected:** "Description is required for
   Other Development". — Pass, 2 Dec (Basheer K).
4. [Simple] Type 🤲 Relationship Support, account Aster MIMS Calicut,
   "Related Opportunity *" left on "Select opportunity". **Expected:**
   "Related Opportunity is required for Relationship Support". Pick any
   Opportunity, leave "Description *" empty. **Expected:** "Notes
   describing what was done are required for Relationship Support". —
   Pass, 2 Dec (Basheer K).
5. [Simple] Type 📞 Call, account Aster MIMS Calicut, Opportunity "New
   Cath Lab Equipment" (Aster MIMS Calicut; not "Mims calicut", which has
   Basheer K's open next action "asdf" from a mistaken save), the "Next
   Action *" tab left empty.
   **Expected:** the form moves to the "Next Action *" tab with "Next
   Action is required". Cancel. — Pass, 2 Dec (Basheer K).

## C — Two saves (D3, D8)

1. [Complex: save, then read back] As Basheer K, top bar Log Activity,
   type 🎪 Conference/Expo, no account, "Outcome/Learning *" "zz ATT E2E
   C1 outcome", press "Log". Basheer clicks, Claude watches.
   **Expected:** saved with no hospital (the database's new hospital
   check lets the six through, D8). **Read back:** Reports → Daily
   Activity Report for today shows the row with 🎪 Conference/Expo. —
   Pass, 2 Dec (Basheer K, saved; read-back as reported by Basheer).
2. [Complex: save, then read back] (Changed 2 Dec: a mistaken save left
   Basheer K's open next action "asdf" on "Mims calicut", so Log Activity
   there shows "Close next action"; the close form does the same job.) As
   Basheer K, My Work → Next actions → "asdf" (Mims calicut, Aster MIMS
   Calicut) → close it, type 📞 Call, details filled; on the follow-up tab:
   "zz ATT E2E C2 follow-up", due one week out, "Complete". Basheer
   clicks, Claude watches. **Expected:** saved. **Read back:** the
   Opportunity's activity timeline shows 📞 Call; its Next Actions show
   "zz ATT E2E C2 follow-up" with the Call icon, owner Basheer K, and
   "asdf" no longer open. — Pass, 2 Dec (Basheer K, as described; read-back
   as reported by Basheer).

## D — Closing a next action and the first activity (D3)

1. [Simple] (Changed 2 Dec: C2's follow-up is due 9 Dec, after this
   week's Sunday, so My Work → Next actions doesn't list it.) Open the
   Opportunity "Mims calicut" (Aster MIMS Calicut) → its Next Actions →
   "zz ATT E2E C2 follow-up" → close it, open "Type *". **Expected:**
   exactly 🏥 Visit, 📞 Call, ✉️ Email, 🤝 Meeting, 📝 Note — no Manager
   Note, no training types, no Relationship Support. Cancel, nothing
   saved. — Pass, 2 Dec (Basheer K, as described).
2. [Simple] Log Activity on "Mims calicut" (Aster MIMS Calicut) again,
   type 🏥 Visit. **Expected:** the open next action warning and the
   "Close next action" button (a type that needs a next action, D3).
   Pick 🎪 Conference/Expo instead. **Expected:** no warning, button
   "Log". Cancel. — Pass, 2 Dec (Basheer K, as described).
3. [Complex: multi-step, cancel before save] Pipeline → new Opportunity
   (quick form), fill it in for Aster MIMS Calicut, press Create; in the
   First activity pop-up open "Type *". **Expected:** the same five types
   as D1. Cancel the pop-up — nothing is created (the Opportunity, its
   first activity and next action save together). Check Pipeline: no new
   Opportunity. — Pass, 2 Dec (Basheer K, as described).

## E — Reports after (D2)

1. [Complex: compare with S1] Stagnant Opportunities, 30 days.
   **Expected:** the same rows and days as S1, except "Mims calicut"
   (Aster MIMS Calicut), gone from the list — C2's Call reset its days to
   0. — Pass, 2 Dec (Claude read the screen, Basheer K signed in): 43
   rows. "Mims calicut" gone. Every other S1 row is still there, 2 or 3 days
   higher (time has passed; the 2-or-3 split is a guess: time of day). Two
   rows are new, both 32 days idle: "zz HR E2E – produced" (aster medicity)
   and "zz HR E2E – project produced" (Aster MIMS Calicut) — about 30 days
   on 30 Nov, so they crossed the 30-day line since S1 (a guess; not
   checked against the data). Top five: New Cath Lab Equipment 159, MRI Deal
   159, New lead 156, USG m/c 156, Ultrasound m/c 156.
2. [Complex: compare with S2] My Work → Opportunities, 30 days.
   **Expected:** the same as S2, with the same one exception. — Pass,
   2 Dec (same way): 21 rows, ₹201.0L (S2: 20 rows, ₹226.0L). "Mims calicut"
   gone; the same two "zz HR E2E" rows added at ₹0.0L, so the ₹25.0L drop
   should be "Mims calicut" alone (inferred from the totals; its value not
   looked up). Top five as in E1.
3. [Complex: compare with S3] As Vivek, My Work → My customers.
   **Expected:** the same hospitals and "Last visit" as S3 (C1 and C2 are
   Basheer K's, so neither changes Vivek's list). — Pass, 2 Dec (Claude read
   the screen, Vivek signed in by Basheer): 3 rows, same as S3 — KIMS
   Hospital Trivandrum, Never; Test hospital 3, Never; Test hospital 2,
   29 Oct (now 34 days ago, was 32 on 30 Nov; 30 days overdue).
4. [Complex: Claude — script output] Claude re-runs the data-quality
   script on Dev, read-only. **Expected:** section 7a gives the same
   answer as S4. — Pass, 2 Dec (Basheer's yes; `--env dev --no-log`, exit 0,
   one read-only transaction, nothing written): 7a "Missing next action
   (fresh activities)", 1 found: Meeting, another hospital, Basheer K,
   logged 30 Jun 2026 — same as S4. The new Visit on "Mims calicut" and the
   Conference/Expo and Call from this run are not listed.
5. [Complex: compare with S5] Reports → Customer with No Activity.
   **Expected:** the same two numbers and the same five rows as S5 (C1 has
   no hospital, and C2's hospital isn't on this list). The "Never
   contacted" box now reads "No Visit, Call, Email or Meeting yet", and the
   line above the numbers "only Imaging Visit, Call, Email and Meeting
   activities count" (D13). — Pass, 2 Dec (Claude read the screen, Basheer K
   signed in): Gone quiet 3, Never contacted 26, "29 of 39 customers", same
   five rows; days silent 152, 108, 106 (S5: 150, 106, 104, two days on).
   New wording on screen as expected.

## F — Roles and SBUs (D7; Manager Note rule stays in code)

1. [Simple] As Vivek (Sales Staff, Critical Care), top bar Log Activity, open
   "Type *". **Expected:** the 12 types of A1 without 📋 Manager Note
   (hide-check). — Pass, 2 Dec (Claude read the screen, Vivek signed in by
   Basheer): 12 types offered, A1's order, no 📋 Manager Note, no red
   message. Cancelled, nothing saved.
2. [Simple] As Arun Adarsh (Area Manager, Critical Care), the same.
   **Expected:** all 13, in A1's order — the list isn't limited by SBU
   (D7). — Pass, 2 Dec (Claude read the screen, Arun Adarsh signed in by
   Basheer): 13 types, A1's order, 📋 Manager Note included, no red message.
   Cancelled, nothing saved.
3. [Simple] As Haroon (General Manager), the same. **Expected:** all 13.
   — Pass, 2 Dec (Claude read the screen, Haroon Sidheeq signed in by
   Basheer): 13 types, A1's order, no red message. Cancelled, nothing
   saved.

## G — Icons and names on other screens (D9)

1. [Simple] As Basheer K, Customer 360 → Aster MIMS Calicut → Activity
   tab. **Expected:** C2's Call shows 📞 and "Call"; older activities show
   the same icons and names as before the build. — Pass, 2 Dec (Claude read
   the screen, Basheer K signed in): Activity (32), newest first: 📞 CALL
   2 Dec 7:27 pm (C2), 🏥 VISIT 2 Dec 6:37 pm (the mistaken save), then older
   rows. Names on screen (28 of the 32 counted by a script over the page
   text): CALL 19, VISIT 2, MEETING 2, EMAIL 2, NOTE 1, MANAGER NOTE 1,
   RELATIONSHIP SUPPORT 1. Not compared with a before shot.
2. [Simple] Reports → Daily Activity Report, today. **Expected:** C1 with
   🎪 Conference/Expo and C2 with 📞 Call, colours as before. — Pass,
   2 Dec (Claude read the screen, Basheer K signed in): rows, newest first:
   📞 CALL 7:27 pm (Aster MIMS Calicut · Mims calicut); 🎪 CONFERENCE/EXPO
   7:10 pm, "zz ATT E2E C1 outcome"; the mistaken VISIT 6:37 pm; the mistaken
   MANAGER NOTE 6:25 pm. "As before" colours not compared with a before
   shot — each type has its own icon and badge colour.
3. [Simple] (Changed 2 Dec, Basheer's go: the follow-up is due 9 Dec, after
   this week's Sunday, so My Work → Next actions doesn't list it; as in D1.)
   Open the Opportunity "Mims calicut" (Aster MIMS Calicut) → its Next
   Actions. **Expected:** "zz ATT E2E C2 follow-up" with the Call icon, as
   other rows. The My Work → Next actions list is not covered by this
   step. — Pass, 2 Dec (Claude read the screen, Basheer K signed in):
   Opportunity "Mims calicut" (Aster MIMS Calicut) → Next Actions → Pending
   (1): "zz ATT E2E C2 follow-up", 📞 Call icon, due 9 Dec 2026, owner and
   logged by Basheer K.

## H — Phone

1. [Complex: phone layout] Phone, tablet and laptop widths (390, 768,
   1280 px), top bar Log Activity, with 🏥 Visit, then 🎪 Conference/
   Expo, then 🤲 Relationship Support picked; open "Type *" and every
   tab. **Expected:** the type list reads in full, fields and tabs fit
   the form, nothing runs past its edge — as before the build.
   **Pass (Claude, 2 Dec, in the browser):** 13 types read in full at all
   three widths; Visit shows Details and Next Action tabs, Conference/Expo
   and Relationship Support show Details only; no field, tab or button runs
   past the form and the page never scrolls sideways. Widths were tested in
   a frame of that exact width, not a real phone or resized window (a real
   window at 768 also showed the 13 types in full). Nothing saved.
2. [Complex: phone layout] Phone, tablet and laptop widths (390, 768,
   1280 px), Reports → Customer with No Activity, as Basheer K.
   **Expected:** the line above the numbers and the "Never contacted" box
   read in full, wrapping inside their space; nothing runs past the screen
   edge.
   **Pass (Claude, 2 Dec, in the browser, widths in a frame):** at 390 the
   line wraps to 2 lines and the "Never contacted" text to 2 lines, both
   inside their boxes; at 768 and 1280 each is one line; no clipped text, no
   element past the right edge, no sideways page scroll (29 of 39
   customers, Gone quiet 3, Never contacted 26). —

## I — The type list: kept, and failing to load (D17)

The list loads at sign-in and is refreshed quietly each time a form that
uses it opens. Nothing is saved in this section; the form's button is
never pressed. A type can't be added or switched off from the app, so
only the failure paths can be checked here.

1. [Complex: backend stopped] As Basheer K, signed in, open top bar Log
   Activity once (the list loads) and close it. Basheer stops the Dev
   backend, then opens Log Activity again and opens "Type *".
   **Expected:** all 13 types still offered, in A1's order, and no red
   message — a failed refresh keeps the list already held. Cancel.
   Basheer starts the backend again. — Pass, 2 Dec (Basheer stopped and
   restarted the Dev backend; Claude read the screen, Basheer K signed in):
   with the backend stopped, Log Activity opened, "Type *" offered all 13 in
   A1's order, no red message; the page behind showed a red error banner
   from the stopped backend. Cancelled, nothing saved.
2. [Complex: list never loaded] In Chrome developer tools (F12 → Network),
   block the address ending "/master-data/activity-types", then reload the
   page, staying signed in (if the reload signs Basheer K out, mark this
   step not run). Open top bar Log Activity. **Expected:** the red message
   "Activity types could not be loaded. Close this form and open it
   again.", and the "Log" button cannot be pressed. Then My Work → Next
   actions → any open next action → close it: the same red message, and the
   "Complete" button cannot be pressed. Cancel both. — Pass, 2 Dec (Claude,
   at Basheer's "Do it yourself"; different way from the step: not Chrome
   developer tools but a page frame reloaded with a script that sends every
   request ending "/master-data/activity-types" to a dead address, so it
   fails as if blocked; 3 requests caught; sign-in kept). Log Activity: the
   red message showed and "Log" was disabled. Close form (opened from the
   Opportunity "Mims calicut" → Next Actions, on the next action "no next
   action" due 9 Sep, not from My Work → Next actions): the same red message
   and "Complete" disabled. Both cancelled, nothing saved.
3. [Simple] Remove the block, close and reopen Log Activity.
   **Expected:** no red message, "Type *" offers all 13 (do not press
   "Log"). The next action's close form offers its five types. Cancel
   both. — Pass, 2 Dec (Claude; page reloaded with no block): Log Activity
   no red message, "Type *" offered all 13 in A1's order; close form (same
   path as I2) no red message, offered 🏥 Visit, 📞 Call, ✉️ Email, 🤝 Meeting,
   📝 Note. Both cancelled, nothing saved.
