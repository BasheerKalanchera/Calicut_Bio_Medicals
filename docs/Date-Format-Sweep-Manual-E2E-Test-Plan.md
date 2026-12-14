<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Date Format Sweep — Manual E2E Test Plan

**Covers:** `docs/Date-Format-Sweep-Implementation-Plan.md` (approved 11 Dec 2026, D1–D8).
**Built:** `1c8c794`, `d08e39b`, `804bf07` (pre-E2E review's last fixes: Audit
Log stored dates, refusal wording), pushed 12 Dec 2026; E2E fixes `eaf0acf`,
`c7a43aa`, pushed by 14 Dec 2026. Plan written ahead of the build, 12 Dec 2026
(Plan & Chore 1).
**Where:** Dev only. This is a display change, so nothing saved changes shape.
The saves in this plan are real Dev records (Activity rows can't be deleted):
3 activities logged as Vivek, 1 Demo End Date and 1 Fast-Track on a "zz"
test Opportunity.

## Settled while writing this plan (Basheer, 12 Dec 2026)

- **No leading zero on the day** (plan D10): "1 Dec 2026", never "01 Dec
  2026", in shown dates and in the typing boxes.
- **Reactivation Date on the Opportunity page's On Hold card** is fixed too
  (plan D11), the 9th raw-date place; step 14 checks it.
- **Dev records:** the 3 activities logged as Vivek in steps 3–6 are
  approved, knowing they can't be deleted.

## Checked against live data

Checked read-only on Dev on 12 Dec 2026: logged in as an Admin, with all
three RLS settings (user, role, SBU) set and verified, in one transaction
that was then rolled back.

- **Who sees:** Vivek (Sales Staff, Critical Care) has the only approved
  Oct–Dec 2026 plan with more than one customer: KIMS Hospital Trivandrum,
  Test hospital 2 (last visit 29 Oct 2026) and Test hospital 3. No customer
  on any approved plan has an open next action today, so steps 3–4 create
  some. Fazal received a hand-over from Vivek on 4 Dec 2026 (16:13 India
  time).
- **Who can approve:** n/a — nothing in this plan needs approving. For the
  Fast-Track in step 12, the form offers the owner's manager or a General
  Manager; any of them will do.
- **Who can save:** Basheer K (SBU Manager, Imaging) owns all four records
  saved or opened for editing in section B:
  - "zz First-activity keep E2E" (Aster DM)
  - "New USG m/c" (KIMS Hospital Trivandrum)
  - "Imaging department refresh" (Baby Memorial Hospital), On Hold
  - project "CT Scanner Replacement — Phase 1" (Government Medical College
    Kozhikode)
- **Existing values:** the dates stored today on the records this plan uses:
  - "zz First-activity keep E2E" (Aster DM): Demo Start 2026-12-01, no Demo
    End.
  - "New USG m/c" (KIMS Hospital Trivandrum): Demo 25 Nov–2 Dec 2026.
  - "Imaging department refresh" (Baby Memorial Hospital): Reactivation 17
    Nov 2026.
  - Government Medical College Kozhikode: projects "CT Scanner Replacement —
    Phase 1" (bid 15 Jul 2026) and "MRI Suite Upgrade" (bid 1 Aug 2026);
    assets installed 1 Jun 2022 and 15 Sep 2021.
  - "zz E2E Margin – win" (Baby Memorial Hospital): full payment confirmed
    27 Nov 2026.
  - Latest activity comment: on "critical care icu" (Aster MIMS Calicut), a
    Call, comment dated 18 Sep 2026 15:15 India time.

Button labels, messages and the order of checks are taken from the code,
not the design doc.

## Figures and sources

- All names, dates and roles in "Checked against live data" — Dev query, 12 Dec 2026 (Plan & Chore 1)
- 24 date boxes (4 date-and-time, 20 date), 9 raw-date places — implementation plan "Figures and sources" (8) plus D11, re-counted by code search 12 Dec 2026
- Reactivation Date shown raw (`OpportunityDetailScreen.tsx:243`) — code read, 12 Dec 2026
- Oct–Dec 2026 = 2026-Q3 — `scripts/quarter.py`, 12 Dec 2026
- "10 Sept, 07:56 pm" in Haroon's bell — implementation plan, Basheer's walkthrough 11 Dec 2026
- 390, 768 and 1280 pixel widths — `cabio-e2e-testing` skill
- Next action times 10:00 AM and 06:00 PM, dates "3 days ahead" and "15 Jan 2027", Demo End 5 Dec 2026 — made-up test values
- Expected styles "11 Dec 2026" and "11 Dec 2026, 10:51 AM" — plan D1, D2; boxes "11 Dec 2026 10:51 AM" — plan D4

**Tags:** every step starts with `[Simple]` or `[Complex: <reason>]`; Basheer
runs all of them. Saves to Dev are "Basheer clicks, Claude watches", and
Claude reads the record back in the app. The dates in steps 2–19 assume the
run is on 13 Dec 2026; run steps 3–7 on the same day.

**Phone:** steps 9, 15 and 22.

**Visual date check (plan D9, `cabio-e2e-testing` skill):** every screen
touched has a `[Complex: visual check]` step — 1, 3a, 5, 7, 10, 12a, 13,
16a, 17, 18, 19, 20, 21, 23. Steps 8, 11 and 14 (filters and forms) end with
the same check.

**Opportunities:** every Opportunity named has its hospital in brackets.

## Pre-flight

- P1. [Simple] Dev backend restart — not needed if the fix commit changes no
  backend file (the plan is display only). Check the commit's file list. —
  **Pass** 12 Dec (not needed: no backend file in `1c8c794`, `d08e39b` or the
  uncommitted fixes).
- P2. [Simple] Automatic checks after the build: frontend tests (including
  the new screen-testing tool, D8), type check, and lint with the new date
  rule (D6). — **Pass** 12 Dec: tests 67 of 67, type check clean, lint 0
  errors (134 warnings), build ok.
- P3. [Simple] Dev screens running; logins Vivek, Basheer K, Haroon Sidheeq
  and Fazal available. — **Pass** 14 Dec (all steps run on Dev with these
  logins).

## A — As Vivek (Sales Staff, Critical Care)

1. [Complex: visual check] My Work → "My customers" tab.
   **Expected:** Test hospital 2 shows Last visit "29 Oct 2026 · N days ago"
   (year shown, D3); the other two show "Never"; Next action due is "—" on
   all three; every other date on My Work follows D3. — **Pass** 13 Dec
   (Basheer).
2. [Complex: calendar check] My Work → "My customers" tab → "Log Activity" on
   the Test hospital 3 row, type Visit. On the "Details" tab, open "Date &
   Time *". **Expected:** the box shows today in the D4 style, e.g. "13 Dec
   2026 10:51 AM", not "13/12/2026"; the calendar's week starts on Monday. —
   **Pass** 13 Dec (Basheer).
3. [Complex: save, Basheer clicks, Claude watches] Same window (if closed,
   open it again as in step 2 and set type Visit). "Next Action" tab: type a
   few words in "Next Action *", and set "Next Action Due Date *" = 15 Jan
   2027, 10:00 AM. Press "Log". **Expected:** it saves. Then click "Test
   hospital 3" on the "My customers" tab to open Customer 360, "Activity" tab:
   the new activity shows "13 Dec 2026, <time>" (D2, year shown). — **Pass**
   13 Dec (Basheer).
3a. [Complex: visual check] Customer 360 for Test hospital 3, every tab
   opened. **Expected:** every date shown follows D1/D2 — no "2026-12-12",
   no "12/12/2026", no "Sept", no lowercase am/pm. — **Pass** 13 Dec (Basheer).
4. [Complex: save, Basheer clicks, Claude watches] My Work → "My customers"
   tab → "Log Activity" on the KIMS Hospital Trivandrum row, type Visit. On
   the "Next Action" tab: type a few words in "Next Action *", and set "Next
   Action Due Date *" = 16 Dec 2026, 10:00 AM. Press "Log". **Expected:** it
   saves. — **Pass** 13 Dec (Basheer).
5. [Complex: visual check] My Work → "My customers" tab. **Expected:** Test
   hospital 3 shows Last visit "13 Dec 2026 · 0 days ago" with the year, and
   Next action due "15 Jan 2027" (more than 7 days away, so the full date).
   KIMS Hospital Trivandrum shows Next action due with the weekday, e.g.
   "Wed 16 Dec 2026" (within 7 days). Every other date on My Work follows
   D3. — **Pass** 13 Dec (Basheer).
6. [Complex: save, Basheer clicks, Claude watches] Next Actions → on the Test
   hospital 3 row (due "15 Jan 2027") press "Mark to complete". **Expected:**
   the pop-up's line reads "Closing this next action (due 15 Jan 2027):"
   (year added, D2), and "Date & Time *" on the "Details" tab is in the D4
   style. Fill "What was done? *". On the "Follow-up" tab set "Due Date *" =
   13 Dec 2026, 06:00 PM, and leave "This visit produced a new Opportunity"
   unticked. Press "Complete". — **Pass** 13 Dec (Basheer).
7. [Complex: visual check] My Work. **Expected:** on the "My customers"
   tab, Test hospital 3 shows Next action due "Today 06:00 PM". On the "Next
   actions" tab, "Overdue next actions" shows the same action with 0 under
   "Days overdue", and "Next actions due this week" is empty, as today is
   Sunday. On the "My customers" tab, KIMS Hospital Trivandrum shows Next
   action due
   "Wed 16 Dec 2026", and both KIMS and Test hospital 3 show Last visit
   "13 Dec 2026 · 0 days ago". Every other date on My Work follows D3. —
   **Pass** 13 Dec (Basheer).
8. [Simple] Next Actions → in the "Due from" and "Due to" boxes, pick 13 Dec
   2026 and 31 Dec 2026. **Expected:** the boxes read "13 Dec 2026" and "31
   Dec 2026"; the calendar starts on Monday; rows show the due date only, in
   the D1 style; each box's Clear empties it and the list goes back to showing
   everything. On "Completed", the row closed in step 6 shows "Closed via call
   on 13 Dec 2026, <time>". Every other date on Next Actions follows D1/D2. —
   **Fail** 13 Dec (Basheer): the "Due from" / "Due to" boxes are too narrow,
   the date is cut off. **Pass** 13 Dec (Basheer), re-run after the fix.
9. [Complex: phone layout] At 390, 768 and 1280 px, open: "Log Activity" on
   Test hospital 2 (the date boxes on both tabs; close without saving), the
   close-next-action pop-up by "Mark to complete" (both tabs; cancel), My
   Work's customers card, and Next Actions' filters. **Expected:** as in
   the plan's "On a phone" section — no layout change; the date boxes open
   the app's calendar in the centre of the screen; nothing runs past the
   edge of a card. — **Pass** 13 Dec (Claude in the browser, at Basheer's
   request; nothing saved). Log Activity's date boxes were checked from the
   header "+ Log": on Test hospital 2 the form shows no date box, because
   that customer has an open next action.
10. [Complex: visual check] Reports → Daily Activity Report, "Date" box.
   **Expected:** it reads in the "13 Dec 2026" style; picking yesterday
   changes the list; activity times read in the "10:00 AM" style (AM/PM in
   capitals); every other date on the report follows D1/D2. — **Pass** 13 Dec
   (Basheer); the list for 12 Dec was empty, and Dev has no activity from
   anyone for that day (read-only count, 13 Dec).
11. [Complex: no save] Header "+ Lead" → "New Opportunity". With stage Demo:
   "Demo Start Date" and "Demo End Date" open the app's calendar (not the
   browser's or the phone's own), with the week starting Monday; a picked
   date reads "13 Dec 2026"; Clear empties it. With stage Order: in "PO
   Date", days after today are greyed out. Then go back to
   stage Demo, type only the day in "Demo Start Date" and press "Create": the
   red message reads "Please check Demo Start Date: complete it, pick an
   allowed day, or clear it." Then close the form. **Expected:** as described; every other date on the form follows D1;
   nothing is saved. — **Pass** 14 Dec (run by Claude in Chrome at Basheer's
   request; Name left blank so "Create" could not save).

## B — As Basheer K (SBU Manager, Imaging)

12. [Complex: save, Basheer clicks, Claude watches] Opportunity "zz
   First-activity keep E2E" (Aster DM). **Check first:** the Overview shows
   Demo Start "1 Dec 2026" and Created in the D1 style. Press "Edit":
   "Demo Start Date" reads "1 Dec 2026". Set "Demo End Date" = 5 Dec 2026
   and save. **Expected:** the Overview shows Demo End "5 Dec 2026";
   reopening Edit shows 1 Dec and 5 Dec 2026 (the same days, not shifted by
   one). Then press "Edit" again, tick "Fast-Track this Opportunity", choose
   any "Approved By" and "Reason *", and save. **Expected:** Demo Start and
   Demo End are both empty on the Overview (Fast-Track still empties
   them). **Pass** 14 Dec (Basheer saved both; Claude read each back after a
   reload).
12a. [Complex: visual check] Same Opportunity, every tab opened (Overview,
   Activity and the rest). **Expected:** every date shown follows D1/D2 — no
   "2026-12-12", no "12/12/2026", no "Sept", no lowercase am/pm. **Pass**
   14 Dec (run by Claude in Chrome at Basheer's request: all seven tabs, plus
   Next Actions "Completed"; dates seen: "24 Nov 2026", "24 Nov 2026,
   02:55 PM", "Due: 25 Nov 2026").
13. [Complex: visual check] Opportunity "New USG m/c" (KIMS Hospital
   Trivandrum), Overview. **Expected:** Demo Start "25 Nov 2026", Demo End
   "2 Dec 2026" (not "2026-11-25"); every other date on the page follows
   D1/D2. **Pass** 14 Dec (Basheer).
14. [Complex: no save] Opportunity "Imaging department refresh" (Baby
   Memorial Hospital), Overview. **Expected:** the On Hold card shows
   Reactivation Date "17 Nov 2026" (D11). Press "Edit":
   "Reactivation Date *" reads "17 Nov 2026", and today and earlier days are
   greyed out; every other date on the form follows D1. Press "Save" without
   changing anything: because 17 Nov 2026 is already past, the red message
   reads "Please check Reactivation Date: complete it or pick an allowed
   day." Close without saving. **Pass** 14 Dec (Basheer).
15. [Complex: phone layout] At 390, 768 and 1280 px: Edit Opportunity with
   the date boxes showing, and the "New Opportunity" form at stage Order.
   **Expected:** the date boxes open the app's calendar, not the phone's own
   (D5); nothing runs past the edge of the form. **Pass** 14 Dec (run by Claude
   in Chrome at Basheer's request, in a 390/768/1280 px frame on a laptop that
   reports a touch screen, not a real phone). Seen: the calendar's top line
   reads "Wed, Nov 25" (month before day) — header hidden on date boxes
   (plan D12, Basheer 14 Dec).
16. [Complex: save, Basheer clicks, Claude watches] Customer 360 for
   Government Medical College Kozhikode. **Check first:** Projects show "Bid
   Date: 15 Jul 2026" and "1 Aug 2026"; Assets show "Installed: 1 Jun 2022"
   and "15 Sep 2021". Edit project "CT Scanner Replacement — Phase 1":
   "Bid Submission Date" reads "15 Jul 2026". Pick 15 Jul 2026 again, save,
   and reopen. **Expected:** still 15 Jul 2026. Edit an asset:
   "Installation Date" reads "1 Jun 2022"; close without saving. **Pass** 14
   Dec (run by Claude in Chrome at Basheer's request, including "Save"; a
   third project, "CT Scanner Tender", has no bid date and shows none; the
   calendar showed no large date line).
16a. [Complex: visual check] Customer 360 for Government Medical College
   Kozhikode, every tab opened (Projects, Assets and the rest).
   **Expected:** every date shown follows D1/D2. **Pass** 14 Dec (run by
   Claude in Chrome at Basheer's request: all seven tabs. Dates appear only on
   Projects and Installed Base; this customer has no activities or next
   actions).
17. [Complex: visual check] Account Management → "Projects" → "CT Scanner
   Replacement — Phase 1". **Expected:** Bid Submission Date "15 Jul 2026"; its Edit box
   reads the same; every other date on the screen follows D1; close
   without saving. **Pass** 14 Dec (run by Claude in Chrome at Basheer's
   request: all four tabs and the Edit box; the only date is the Bid
   Submission Date).
18. [Complex: visual check] Reports → Stagnant Opportunities, Customer with No Activity,
   Opportunities On Hold, Sales Loss Report. **Expected:** every date is in
   the D1 style (e.g. "last touched 18 Sep 2026", not "2026-09-18"); no
   "Sept" anywhere. One look per report, every date on it. **Pass** 14 Dec
   (run by Claude in Chrome at Basheer's request: all four reports, Sales
   Loss on both tabs). Seen, not from the sweep: at desktop width some dates
   in the Customer with No Activity and Sales Loss tables break onto two
   lines.

## C — As Haroon Sidheeq (General Manager)

19. [Complex: visual check] Audit Log → in the "From" and "To" boxes, pick
   1 Dec and 13 Dec 2026. **Expected:** the boxes are in the D1 style, the week
   starts Monday, and Clear works; row times are in the "13 Dec 2026, 10:51
   AM" style; step 12's changes are listed (activities and next actions are
   not recorded in the Audit Log); on step 12's cards the
   Demo End Date change reads "5 Dec 2026", not "2026-12-05"; every other
   date on the screen, old and new values included, follows D1/D2. **Pass**
   14 Dec (Basheer; double-checked by Claude in Chrome at phone width, both
   step 12 changes listed).
20. [Complex: visual check] Notification bell. **Expected:** every line is dated with the
   year in the D2 style, e.g. "10 Sep 2026, 07:56 PM" (not "10 Sept, 07:56
   pm"). **Pass** 14 Dec (Basheer).
21. [Complex: visual check] Opportunity "zz E2E Margin – win" (Baby Memorial Hospital),
   Overview. **Expected:** Confirmed On "27 Nov 2026"; Created in the D1
   style. Then Opportunity "critical care icu" (Aster MIMS Calicut) →
   Activity tab, the Call's comments. **Expected:** "18 Sep 2026, 03:15 PM".
   Then Marketing Lead Queue: dates in the D2 style. Then Insights → Target
   vs Actuals, Year view, a year not yet started (if one is offered):
   "starts in Apr 2027". On each of these four screens, every other date
   shown follows D1/D2. **Fail** 14 Dec (run by Claude in Chrome at
   Basheer's request): Target vs Actuals shows "as of 2026-12-14", in both
   Quarter and Year views. Everything else on the four screens passed.
   Fixed the same day (small-fixes batch); re-run **Pass** 14 Dec (Claude in
   Chrome): "as of 14 Dec 2026" in both views.
22. [Complex: phone layout] At 390, 768 and 1280 px: the Audit Log filters
   and the bell list. **Expected:** nothing runs past the edge of the card;
   no date is split across two lines. — Run 14 Dec (Claude in Chrome; 390 and
   1280 as a page frame, 768 as the window).
   Filters fit at all three, dates filled; nothing past a card edge. Bell list:
   each message's own date on one line, but "Oct–Dec 2026" inside one message
   wraps at all three (Basheer: ignore). Outside the two named parts: at 390,
   date-and-time values in the Audit Log change rows break before "AM"/"PM".
   Re-measured without the desktop scrollbar, as a phone shows it: 4 values
   still break at 390 (not the top card's), 9 at 360; the bell message fits on
   a 390 phone. Basheer approved three fixes (plan cards' quarter in month
   names; wider bell list; date-and-time kept together). Re-run **Pass** 14 Dec
   (Claude in Chrome, 390, 768, 1280, also 360): no split date on the Audit Log
   or bell list at 390, 768, 1280; nothing past a card edge; Plan cards read
   "Jan–Mar 2027". Where a date-and-time does not fit beside the field name it
   moves under it. At 360 only, "Oct–Dec 2026" wraps in one bell message.

## D — As Fazal (Area Manager)

23. [Complex: visual check] Bell → the hand-over notification → "What was
   handed to you". **Expected:** "From Vivek · 4 Dec 2026, 04:13 PM"; every
   other date in the box follows D1/D2. — **Pass** 14 Dec (Basheer).
