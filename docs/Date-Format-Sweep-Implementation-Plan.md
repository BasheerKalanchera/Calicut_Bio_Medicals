# Date Format Sweep — Implementation Plan

**Status:** Built and tested on Dev, 2026-12-14 (approved 2026-12-11, Basheer): `1c8c794`, `d08e39b`, `804bf07`, `eaf0acf`, `c7a43aa`; manual E2E all 29 steps Pass. **On UAT 2026-12-20** (`676c2b0`, `docs/UAT-Promotion-2026-12-20-Plan.md`).
**Traceability rows:** none (a quality fix, not a signed requirement).
**Design / discussion:** found while making explainer video 8 (Dev screenshots, 11 Dec).

## Decisions

- D1. One style for a date: "11 Dec 2026" (day, short month name, year). It can't be misread, whichever country a phone is set to. — Basheer, 2026-12-11
- D2. One style for a date with a time: "11 Dec 2026, 10:51 AM" (AM/PM in capitals — Basheer, 11 Dec). The year is always shown, including on comments and notifications (today these show "11 Dec, 10:51 am"). — Basheer, 2026-12-11
- D3. The My Work screen (the rep's home screen): every date shows its year. "My customers this quarter": Last visit "29 Oct 2026 · 43 days ago" (year added); Next action due "Today 10:51 AM" when due today, "Fri 11 Dec 2026" when due within 7 days, otherwise "15 Feb 2027". "Next actions due this week": "Fri 11 Dec 2026". "Overdue next actions": a days-overdue count, no date. The word "Today" stays in place of today's date, with the D2 time style ("Today 09:05 AM", not "Today 9:05 AM"). — Basheer, 2026-12-11; 2026-12-13, during the E2E (the year was added to the weekday label, "Fri 11 Dec" before: an exception defeats the point of one date style)
- D4. The 9 date-and-time typing boxes (Log Activity, the close-next-action / "Why this change?" pop-up, Next Actions, Daily Activity Report, Audit Log) show the same style as D1/D2, i.e. "11 Dec 2026 10:51 AM", instead of "12/11/2026 10:51 AM". Their calendar pop-up starts the week on Monday (the Indian setting) instead of Sunday. — Basheer, 2026-12-11
- D5. All 24 date boxes are fixed, written once and used everywhere: one shared date box (20 places: the 15 built-in boxes on Edit Opportunity, "+ Lead", Customer 360 and Project Directory, which today follow the phone's or laptop's own setting, plus the 5 date filters on Next Actions, Daily Activity Report and Audit Log) and one shared date-and-time box (4 places: Log Activity, close next action / "Why this change?"). The shared date box has a Clear button, keeps the existing limits (PO Date not in the future, Reactivation Date in the future) and greys out the days not allowed. On a phone the 15 boxes open the app's calendar (as Log Activity does) instead of the phone's own. — Basheer, 2026-12-11 (option B, after the impact analysis)
- D8. Automatic checks on the shared boxes and the shared date display, run with every code change: shows "12 Dec 2026"; picking 12 Dec saves 12 Dec with the clock on India time; Clear empties the box; PO Date greys out future days; the date-and-time box shows the D2 style; My Work's "Today" and weekday labels appear only within 7 days, and Last visit carries the year. Adds a small standard screen-testing tool (the screens have none today). The browser check then needs one box per screen, not every action on all 24. — Basheer, 2026-12-11
- D6. Stop it happening again: all date display goes through one shared place in the code, and an automatic check refuses any new screen that formats dates its own way. — Basheer, 2026-12-11
- D7. Timing: build on Dev now, before the remaining explainer videos are recorded (all recorded on Dev, so later videos show the fixed dates). It goes to UAT with the next UAT move that "Adoption first" allows. It changes no saved data. — Basheer, 2026-12-11 (after the 1–1½ day estimate in section 2)

- D9. Going forward, every date added or changed anywhere in the app must follow D1–D2 — a standing rule, not only for this sweep. It is held in two ways. (1) The automatic check (D6) also refuses a field whose name ends in `_date` (or `_at`) being shown without the shared date display, so a raw stored date like "2026-12-12" can't slip in. (2) No automatic screen-reading scan is built; instead a manual E2E test plan checks by eye each full date that a screen under test shows, inside the step that opens that screen and naming the line; a screen that shows no full date gets no check, and there is no separate date step (changed 2026-12-15, Basheer: the first wording put date checks on screens with no dates). The `cabio-e2e-testing` skill carries the rule. — Basheer, 2026-12-12 (chose the code check plus E2E visual check over a screen-reading test; the code check catches most mistakes, not all, so the E2E check is the safety net)
- D10. No leading zero on the day, everywhere (shown dates and the typing boxes): "1 Dec 2026", "1 Dec 2026, 10:51 AM", never "01 Dec 2026". The hour keeps its leading zero ("09:05 AM", D3). — Basheer, 2026-12-12 (the plan said "11 Dec 2026" but its technical addendum gave the boxes `DD MMM YYYY`; the app does both today)
- D11. The Opportunity page's On Hold card shows "Reactivation Date" as the raw stored date ("2026-11-17") too; it is fixed with the others, making 9 raw-date places, not 8. — Basheer, 2026-12-12 (found while writing the E2E test plan)
- D12. The calendar of a date box has no header, like the date-and-time boxes: no "Select date" line and no large date (it read month first, "Wed, Nov 25"). Users already know the date-and-time boxes this way. — Basheer, 2026-12-14

## Figures and sources

- 9 date-and-time typing boxes in 5 files; 15 plain date boxes in 4 files — code search, `sales-os-app/src`, 11 Dec (Plan & Chore 1).
- 8 places that show the raw stored date ("2026-12-12") — same code search, 11 Dec: Opportunity Overview (Demo Start, Demo End, Expected Closure, PO Date), Customer 360 (Bid Date, Installation Date), Project Directory (Bid Submission Date), Stagnant Opportunities report ("last touched"). A 9th, the On Hold card's Reactivation Date (`OpportunityDetailScreen.tsx:243`), was found by code read on 12 Dec (D11).
- 18 browser-locale date calls in 14 files, 8 display formats via dayjs in 3 files — same code search, 11 Dec.
- "2026-12-12", "11 Dec 2026, 10:51 am", "12/11/2026 10:51 AM" — Dev screenshots for video 8, 11 Dec (Backlog entry).
- Log Activity "Date & Time" box showing "12/09/2026 06:58 PM" for 9 Dec — Dev screenshot for video 5 (`Desktop\Cabio\Explainers\screenshots\05-log-activity-customer\02_details.png`, 9 Dec).
- Edit Opportunity "Demo Start Date" built-in box showing "12-12-2026" — Dev screenshot for video 8 (`...\08-move-lead-to-demo\05_edit_demo.png`, 11 Dec).
- September shown as "Sept" (other months three letters) in the notification bell, e.g. "10 Sept, 07:56 pm" — seen on Dev as Haroon, 11 Dec (Basheer's walkthrough). The browser's Indian-English setting does this; the shared display (dayjs "MMM") gives "Sep".
- No date formatting on the server side or in exports (no Excel/CSV export in the app) — code search of `backend/app` and `sales-os-app/src`, 11 Dec.
- The Indian-English date setting starts the week on Monday and defaults to 24-hour time — `dayjs/locale/en-in.js` in the installed packages, 11 Dec.

## 1. In plain terms

Today the app shows the same date in up to six different ways, depending on the screen: "2026-12-11", "11 Dec 2026", "05 Dec 2026", "11 Dec, 10:51 am", "Fri 11 Dec", and, in the boxes where a rep types a date and time, "12/11/2026 10:51 AM". That last one is the real danger: it puts the month first (the American way), so an Indian reader sees 12 November when it is 11 December. It happens because the app never told its date boxes that it is used in India, so they fall back to the American setting.

After the fix:
- Every date reads "11 Dec 2026", and every date with a time reads "11 Dec 2026, 10:51 AM", on every screen, in every report.
- The date-and-time boxes show the same style, so what a rep types matches what they later read.
- My Work shows the year too ("29 Oct 2026 · 43 days ago"); a Next Action due today reads "Today 10:51 AM", and one due within the next 7 days has the weekday in front ("Fri 11 Dec 2026").
- Nothing saved changes. Only how dates are shown.
- A check in the code refuses any new screen that shows dates its own way, so the mess can't creep back.

Where: on Dev first, then UAT with the next allowed move (D7).

### On a phone

No layout changes. "11 Dec 2026, 10:51 AM" is about as long as today's "12/11/2026 10:51 AM", so cards and boxes keep their width. The date-and-time boxes still open in the centre of the screen. The only visible differences are the date style and a calendar week that starts on Monday.

## 2. Build order

One `fix:` commit (display only, nothing on Dev stops working part-way). Time per step is an estimate, not counted:
1. Screen-testing tool set up (D8) — about 1 hour.
2. One shared date display (date, date-with-time, time) with its automatic checks; replace the 18 locale calls, the dayjs display formats outside My Work and the 9 raw-date places (D11) — about 2–3 hours.
3. Indian-English setting; the shared date box and date-and-time box with their automatic checks; swap all 24 boxes — about 3–4 hours.
4. The check that refuses dates or date boxes made outside the shared ones (D6), including the `_date` field-name rule (D9) — about 1 hour, plus a little for the field-name rule (estimate, not counted).
5. Type check, lint, automatic checks; then the browser check in section 3 — about 1–2 hours.

In all about 1–1½ working days of Build & Test time (estimate, not counted), then Basheer's browser check.

## 3. What could be affected

Display only; no data is fetched or saved differently. What a typing box sends to the server stays the same (the stored date), but the style of what the rep types changes, so each box gets a browser check. Each item below gets a before and after look on Dev:
- (a) Date boxes, one per screen (the automatic checks cover how the shared box behaves): Log Activity, close next action / "Why this change?", Next Actions filter, Daily Activity Report, Audit Log filter, Edit Opportunity (including Gate Override still emptying the Demo dates), "+ Lead", Customer 360 Projects and Assets, Project Directory. Pick, save, reopen: same day. At laptop and phone width.
- (b) Raw dates: Opportunity Overview (4 fields, plus the On Hold card's Reactivation Date, D11), Customer 360 Projects and Assets cards, Project Directory, Stagnant Opportunities report.
- (c) Date displays: Activity timeline, activity and lead comments, notification bell, next-action rows, received hand-over, Audit Log, On Hold and Sales Loss reports, No-Activity Customers report, Opportunity created and payment dates, Target vs Actuals Year note.
- (d) Visual date check (D9): on every screen above, Basheer looks at every date shown and confirms it reads "11 Dec 2026" or "11 Dec 2026, 10:51 AM" (My Work: D3), with no "2026-12-12", no "12/11/2026", no "Sept", no lowercase am/pm. This is the safety net for what the code check can't see.
- My Work (D3): My customers — Last visit shows the year; Next action due shows "Today …" or a weekday only within 7 days, a full date after that. Next actions due this week — unchanged apart from the leading zero ("09:05 AM").

## 4. Not in this plan (with reasons)

- Number and money styles (lakhs): a separate subject, not reported as a problem.
- Dates inside help text and the user manual: updated by the manual catch-up plan if a screenshot or example shows the old style.

## 5. Business rules and records to update

- Frontend standards: a new rule, "Dates and times", stating D1–D4 and naming the shared helper.
- Backlog: close "Date format sweep across the app". The older line "9 date-only `type=\"date\"` fields left unconverted" becomes part of D5 (and counts 15 today, not 9).
- Explainer videos plan (owned by Plan & Chore 2): note that videos recorded before this fix show the old date style. Sent as a message, shown to Basheer first.

## 6. Technical addendum

- Root cause: `main.tsx:50` sets `LocalizationProvider dateAdapter={AdapterDayjs}` with no `adapterLocale`, and no `dayjs/locale/*` import anywhere, so MUI pickers use en-US (`MM/DD/YYYY hh:mm A`).
- Pickers: `MobileDateTimePicker` in `LogActivityModal.tsx:394,548` and `CloseReminderModal.tsx:700,762`; `DatePicker` in `NextActionsScreen.tsx:83,90`, `DailyActivityReportScreen.tsx:155`, `AuditLogScreen.tsx:330,337`. Fix: `import "dayjs/locale/en-in"`, `adapterLocale="en-in"`, and an explicit `format` (`D MMM YYYY` / `D MMM YYYY hh:mm A`, no leading zero on the day, D10) via a shared constant next to `DATE_TIME_TOOLBAR` in `utils/datePicker.ts`. Explicit 12-hour format overrides en-in's 24-hour default.
- Raw ISO shown: `OpportunityDetailScreen.tsx:230-234` (`Field` values), `Customer360Screen.tsx:459,603`, `ProjectDirectoryScreen.tsx:78`, `StagnantOpportunitiesReportScreen.tsx:110`.
- Local helpers to fold into one `utils/dates.ts` (`formatDate`, `formatDateTime`, `formatTime`): `ActivityCommentThread.tsx:6`, `ActivityTimeline.tsx:42`, `MarketingLeadCommentThread.tsx:6`, `NotificationBell.tsx:10`, `ReceivedHandoverDialog.tsx:6,13`, `ReminderRow.tsx:6,13`, `AuditLogScreen.tsx:61,74`, `OpportunitiesOnHoldReportScreen.tsx:6`, `NoActivityCustomersReportScreen.tsx:21`, `SalesLossReportScreen.tsx:46`, `DailyActivityReportScreen.tsx:15`, `LogActivityModal.tsx:461`, `OpportunityDetailScreen.tsx:265,275`, `utils/marketingLeadMilestone.ts:34`; dayjs display in `CloseReminderModal.tsx:598,612,639,792`, `TargetVsActualsYear.tsx:19`. Date-only strings (`YYYY-MM-DD`) parse as local, not UTC (as `NoActivityCustomersReportScreen` already does), so a date can't shift by a day.
- My Work (D3): `MyWorkScreen.tsx:639` Last visit `"D MMM"` → shared date display (with year) plus the existing "· N days ago"; `:642` Next action due — weekday label (`"ddd D MMM"`) only when due 1–7 days ahead, shared date display beyond 7 days, `"[Today] h:mm A"` → "Today " + shared time display; `:708` (due-this-week list, always within 7 days) — only the "Today" time part changes. The weekday label goes into `utils/dates.ts` too, so the lint check needs no My Work exception. From 13 Dec the label is `"ddd D MMM YYYY"` (D3).
- Kept as is: `YYYY-MM-DD` formats used for API keys and comparisons; `toISOString().slice` in `LogActivityModal`/`CloseReminderModal` (box values, not display).
- Lint (D6): extend `sales-os-app/scripts/` with a check that refuses `toLocaleDateString`/`toLocaleString`/`toLocaleTimeString` on dates and display `dayjs().format` outside `utils/dates.ts` (allow-list `YYYY-MM-DD`). D9 adds a rule: a property named `*_date` or `*_at` passed to a display component without `formatDate`/`formatDateTime` is refused (e.g. `OpportunityDetailScreen.tsx:230-234` today); it needs an allow-list for false positives, and it can't see a date held in a field with another name (e.g. "last touched"). No screen-reading scan test (D9); the E2E visual check covers that.
- Tests: unit tests for `utils/dates.ts` (date-only string stays the same day; 12-hour upper-case AM/PM); update snapshot/text assertions that expect the old styles.
