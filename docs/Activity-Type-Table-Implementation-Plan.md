# Activity Type Table — Implementation Plan

**Status:** Built — steps 1–3 `b40f01a`, `caa5f7e`, `4f8d17e`, review fixes `6790b32`, `39872d0`; manual E2E 41 of 41 Pass on Dev 2 Dec. **On UAT 2026-12-20** (`676c2b0`, `docs/UAT-Promotion-2026-12-20-Plan.md`). Build steps below are complete; kept as the original plan. Approved, 2026-10-31 (Basheer; D1–D12 answered; D13 and D14
added 2026-11-30; D15–D18 added 2026-12-01; D19 and the standing rule
added 2026-12-02). Built
from 2026-11-30 by the Build & Test session on `main`, not `/build`
(Basheer). Steps 1–3 built and committed (`b40f01a`, `caa5f7e`, `4f8d17e`);
code-reviewed together 2 Dec, fixes committed (`6790b32`, `39872d0`);
manual E2E finished on Dev 2 Dec (41 of 41 steps have a Pass line); step 4
docs wording written 2 Dec (committed with the docs batch). Line
references in section 6 were read 2026-10-28 and re-checked 2026-11-30:
the design holds, some lines have moved. E2E test plan written
2026-10-31, ahead of the build: `docs/Activity-Type-Table-Manual-E2E-Test-Plan.md`.
**Traceability rows:** none — an internal clean-up, not a signed requirement.
**Design / discussion:** Plan & Chore session, 2026-10-28 (Basheer).

## Decisions

- D1. The facts about each activity type are kept in one table in the
  database, and every screen, report and script reads them from there
  instead of keeping its own copy — Basheer, 2026-10-28.
- D2. The table starts with exactly today's 13 types and today's answers,
  so every screen works as it does now. Changing any type's answers (for
  example, whether a Visit must have an Opportunity) is a separate
  business decision, not part of this plan — Basheer, 2026-10-28.
- D3. Each type has these answers: Counts as a visit; Needs a next
  action; Hospital must be chosen when logging; Opportunity (Must be
  chosen / Optional / Not offered) — Basheer, 2026-10-28.
- D4. One more answer is needed to retire the code's copy of the six
  training and conference types: "Outcome/Learning must be filled in"
  (today asked only for those six) — Basheer, 2026-10-31.
- D5. Admin and GM add new activity types, and rename existing ones, on
  the Reference Data screen
  (`docs/Reference-Data-Management-Screen-Implementation-Plan.md`), which
  is built after this plan. Adding a type means setting its answers
  (D3, D4) there too. The four types with rules of their own in the code
  (section 1) keep working after a rename, because the code knows each
  type by a fixed code that renaming doesn't change — Basheer,
  2026-10-28 (reverses the same day's "developer only").
- D6. Withdrawn 2026-10-28: not a decision. The list doesn't change; the
  safety lock that refuses an unknown type is in section 6.
- D7. Everyone signed in can read the table; no row-level limits, same as
  the lead source list — Basheer, 2026-10-31.
- D8. The database's own check that a hospital is chosen reads the
  table's "Hospital must be chosen" answer instead of its own list of the
  six, so a new type added on the Reference Data screen (D5) is checked
  the same way — Basheer, 2026-10-31.
- D9. The table holds each type's name and its order in the dropdown.
  Icons and colours stay in the app, in one shared function every screen
  calls (today the Log Activity form keeps its own copy) — Basheer,
  2026-10-28. A type with no icon yet (one just added on the Reference
  Data screen) shows the Note icon until a developer gives it one, as an
  unknown type does today — Basheer, 2026-10-31.
- D10. The vendor pipeline report script (run by Claude on request, not
  in the app) keeps counting Visits and Meetings only for its "last
  visit" column; it is left out of this plan so SonoScape's file doesn't
  change — Basheer, 2026-10-31.
- D12. Changing an existing type's answers is not on the Reference Data
  screen: it would change My Work and the Stagnant Opportunities report
  for past activities. That stays a developer change, like Opportunity
  stages on the same screen — Basheer, 2026-10-31.
- D11. Built and tested on Dev; reaches UAT with the next normal move from
  Dev to UAT — Basheer, 2026-10-31.
- D13. On Customer with No Activity, the two sentences that name the
  contact types take the names from the table, so the words follow the
  count when the list changes: the "Never contacted" box reads "No Visit,
  Call, Email or Meeting yet", and the line above the numbers reads "only
  Imaging Visit, Call, Email and Meeting activities count" (or Critical
  Care). Every type that counts as a visit is named, in dropdown order,
  including one later switched off whose past activities still count —
  Basheer, 2026-11-30.
- D14. A refusal from one of the checks moved to the server's table-reading
  part shows the sentence alone (before, the app showed a block of computer
  text with the sentence inside); the sentences stay word for word, except
  that a type is named as before. Two sentences are new: "This activity
  type does not exist." (a type not in the table) and "This activity type
  cannot be the first activity of a new lead." — Basheer, 2026-11-30.
- D15. The UAT data-quality script reads the types from the table where the
  database has it, and uses its old list where it doesn't (UAT, until the
  next move from Dev to UAT), so its UAT run keeps working. The old list is
  removed after that move (Backlog) — Basheer, 2026-12-01 (changed the same
  day from leaving the script unchanged).
- D16. The server sends the type's name along with each activity, so the
  activity timeline, the Daily Activity Report and next-action rows show the
  right name for a type that is switched off, or added while the app is
  open; the screens don't look names up in their own copy of the list —
  Basheer, 2026-12-01.
- D17. The app loads the type list at sign-in and keeps it, and refreshes it
  quietly when a form that uses it opens. If it can't be loaded, the form
  says so and doesn't save, and tries again when reopened — Basheer,
  2026-12-01.
- D18. The server refuses to save an activity without an Opportunity when
  its type's answer is "Must be chosen", both from the Log Activity form
  and when closing a next action that has no Opportunity. Before, the
  server checked this for Relationship Support only — Basheer, 2026-12-01.
- D19. The server refuses a new activity of a type that is switched off in
  the table ("This activity type is no longer available."), on all four
  routes: Log Activity, a new lead's first activity, a stage or status
  change note, and closing a next action. Past activities of that type stay
  and still count. Found in the 2 Dec code review: before, the server
  checked only that the type exists — Basheer, 2026-12-02.
- Standing rule for this table (Basheer, 2026-12-02): a rule that belongs
  to one type alone (Manager Note's privacy, writers and notification;
  Relationship Support's Opportunity picker; Other Development's
  Description; Note as the type the system writes itself) stays in the code
  under that type's fixed `code`, which is never renamed or deleted. A new
  column is added to the table only when a second type would share the
  behaviour, or when Basheer wants to change it himself from the Reference
  Data screen. The one report that still names Manager Note in code is in
  the Backlog ("Team Activity count: Manager Note named in code").

## Figures and sources

- 13 activity types — `backend/app/domains/activity/schemas.py:9`, read
  2026-10-28.
- 11 places that list types or groups of types — code search
  (`activity_type`, the type names) over `backend/app`, `sales-os-app/src`,
  `scripts` and `docs/Physical-Schema.sql`, 2026-10-28; listed in
  section 6.
- Today's answers for each type (the table in section 1) — read from
  `schemas.py:20-37`, `:101-156`, `reporting/repository.py:77`,
  `LogActivityModal.tsx:46`, `:106`, `:146`, `:205`, 2026-10-28.
- Vendor pipeline script counts Visit and Meeting only —
  `scripts/vendor_pipeline_report.py:135`, read 2026-10-28.
- Lead source list: a flag set only by database update, read through the
  master-data list, no row-level limits — migration 0033,
  `backend/app/api/routers/master_data.py:51`, `docs/Physical-Schema.sql:591`,
  searched 2026-10-28.
- Newest migration on main: `0064_brand_quarter_set_by_hand.py` —
  `backend/alembic/versions`, listed 2026-10-28; the number is re-checked
  at build (a parallel session may have taken the next one).
- Activities on Dev: 163, of 11 types, every one among the 13; none without
  a hospital where its type needs one — read-only Dev query as General
  Manager, 2026-11-30 10:48 IST. UAT: not counted.
- The Customer with No Activity report (built after this plan was written)
  also uses the "counts as a visit" list — `reporting/repository.py:1010`,
  read 2026-11-30; added to this plan the same day (Basheer).

## 1. In plain terms

**What happens today.** Every activity has a type, picked from 13 in the
Log Activity form. The app needs to know things about each type — does it
count as visiting the hospital, must a next action be set after it, must a
hospital be chosen. These answers are written out separately in 11 places:
the Log Activity form, the form for closing a next action, the server, the
reports, the database and two scripts. When a type is added or changed,
any place left out quietly disagrees with the rest. This has already
happened once: the vendor pipeline report script (run by Claude on
request, not in the app) counts only Visits and Meetings as contact,
while My Work and the Stagnant Opportunities report also count Calls and
Emails.

**What changes.** One table in the database holds the answers for every
type (D1). Every place above except the vendor pipeline report script
(D10) reads the table instead of its own copy (the UAT data-quality
script keeps its old list for a database without the table, D15).
Changing how a type behaves then means changing one line in the table.

**The table, starting with today's answers (D2):**

| Activity type | Counts as a visit | Needs a next action | Hospital must be chosen | Opportunity | Outcome/Learning must be filled in |
|---|---|---|---|---|---|
| Visit | Yes | Yes | Yes | Optional | No |
| Call | Yes | Yes | Yes | Optional | No |
| Meeting | Yes | Yes | Yes | Optional | No |
| Email | Yes | Yes | Yes | Optional | No |
| Note | No | Yes | Yes | Optional | No |
| Manager Note | No | No | Yes | Optional | No |
| Relationship Support | No | No | Yes | Must be chosen | No |
| Conference/Expo | No | No | No | Not offered | Yes |
| OEM/Product Training | No | No | No | Not offered | Yes |
| Certification | No | No | No | Not offered | Yes |
| Sales Training | No | No | No | Not offered | Yes |
| Seminar/Trade Show | No | No | No | Not offered | Yes |
| Other Development | No | No | No | Not offered | Yes |

What each answer controls today:
- **Counts as a visit** — resets an Opportunity's "Not visited" days on My
  Work and the Stagnant Opportunities report, sets a hospital's "last
  visit" on My Work's hospital list, and decides which hospitals the
  Customer with No Activity report lists. Only an activity linked to the
  Opportunity resets that Opportunity's days.
- **Needs a next action** — the Log Activity form asks for a next action;
  only these types can be picked when closing a next action, or as the
  first activity of a new lead; and a new activity of this type is
  refused while the person has an open next action on that Opportunity
  (they close it instead).
- **Hospital must be chosen** — the Log Activity form won't save without a
  hospital.
- **Opportunity** — "Must be chosen": the form won't save without one, and
  the server refuses it too, including when closing a next action that has
  no Opportunity (D18); "Not offered": the form doesn't show the
  Opportunity picker.
- **Outcome/Learning must be filled in** — the form shows the
  Outcome/Learning box and won't save it empty (D4).

**Rules that stay in the code** — they belong to one type only, so a
yes/no column would add nothing (section 6):
- a Manager Note can be marked urgent, and is shown as a note for the
  person it is for;
- a Manager Note can be logged only by Admin, General Manager, SBU
  Manager and Area Manager (BR-ACT-02, `843c552`, 2026-10-31);
- a Manager Note is seen only by the person it is about, its writer and
  that person's managers, within the limits in
  `docs/Manager-Note-Privacy-Implementation-Plan.md`;
- Manager Notes are not counted in the Activity Levels report;
- Relationship Support needs a description and picks from a different
  Opportunity list;
- Other Development needs a description;
- a note written with a stage or status change is always a Note.

**What users see.** The same types, names, order, icons and rules as
today. One difference: the two sentences on Customer with No Activity are
worded from the table's names (D13). Once the Reference Data screen is
built, an Admin or GM can add a new type there and set its answers (D5).

**Where it lands.** Dev first; UAT with the next normal move (D11).

### On a phone

Customer with No Activity only (D13): the "Never contacted" box and the
line above the numbers wrap within their space; checked at 390, 768 and
1280 px. A long list of types would make the box taller. No other screen
changes.

## 2. Build order

1. **Database** (one migration). Before writing it: a read-only Dev count
   of activities by type, shown first, to confirm every stored type is one
   of the 13. Create the table with the 13 types and today's answers; the
   database refuses an activity whose type isn't in it, and its hospital
   check reads the table (D8). Basheer runs
   `alembic upgrade head` on Dev; regenerate `docs/Physical-Schema.sql`;
   full backend tests; checkpoint commit. *Stops working on Dev:* nothing
   — the code still uses its own lists until step 2.
2. **Server.** The server reads the table for every check and report in
   section 6; error messages stay word for word (display and two new
   sentences: D14). The table is sent to the
   app with the other fixed lists. The Customer with No Activity report
   also sends the names of the types it counts (D13). Full backend tests;
   checkpoint commit. *Stops working:* nothing.
3. **Screens and script.** First, the server sends each activity's type
   name with it (D16) and refuses a missing Opportunity for a "Must be
   chosen" type (D18; full backend tests). The Log Activity form, the
   close-next-action form and the new-lead form read the table; every screen takes icons
   and colours from the one shared function (D9); Customer with No
   Activity builds its two sentences from the names sent (D13); the UAT
   data-quality script reads the table too (D15). Type check, lint,
   checkpoint commit. *Stops working:* nothing.
4. **Docs and test.** Business rules (D19, the switched-off refusal, goes
   into the activity rules' wording; the rule to carry it is picked when
   this step is written), the rule matrix, the data model docs;
   manual E2E on Dev. (The code review of steps 1–3 was done 2 Dec, before
   this step.) *Done 2 Dec:* D19 is a bullet in BR-ACT-01; BR-OP-20, BR-ACC-06,
   BR-ACT-01 to 05, 09, 10 and 11, the rule matrix, both data model docs,
   the API catalogue and the Exception Report plan (D16 and its scope note)
   now name the table instead of the old lists.

## 3. What could be affected

Found by a code search on 2026-10-28:
- (a) **Screens that log an activity:** the Log Activity form (opened from
  an Opportunity, a hospital, My Work and the activity lists); closing a
  next action; the first activity on a new lead (Quick Lead); the note
  written with a stage or status change. Each must offer the same types
  and refuse the same entries as today.
- (b) **Reports that use the type:** My Work ("Not visited for", My
  hospitals' last visit), the Stagnant Opportunities report and the
  Customer with No Activity report — the same Opportunities, hospitals and
  days as before (Customer with No Activity's two sentences are reworded,
  D13). The activity count at
  `reporting/repository.py:334` counts every type on purpose — no change.
- (c) **Screens that show a type:** the activity timeline, next-action
  rows, the Daily Activity Report and the Log Activity dropdown show its
  icon and name — unchanged (D9). Script: the UAT data-quality check
  (same results, D15). The vendor pipeline report is not touched (D10).

Each gets a check before and after, in the E2E test plan.

## 4. Not in this plan (with reasons)

- **The Reference Data screen itself** (D5): built under its own plan,
  after this one.
- **Changing any existing type's answers** (D2, D12): e.g. making an
  Opportunity required for a Visit is a business decision for later.
- **The server refusing an Opportunity on the six training types:** today
  only the form hides it; keeping today's behaviour (D2).
- **Moving icons and colours into the table** (D9).
- **The vendor pipeline report script** (D10).
- **A lighter option — one shared list in the server's code instead of a
  table:** Basheer asked for a table (D1).

## 5. Business rules and records to update

- Business-Rules: BR-ACT-01, BR-ACT-02, BR-ACT-04, BR-ACT-05, BR-ACT-09,
  BR-ACT-10, BR-ACT-11, BR-OP-20 and BR-ACC-06 point to the activity type
  table for their lists of types instead of naming them. Matrix rows in the
  same commit.
- `docs/Physical-Schema.sql` (regenerated), `docs/Enterprise-Data-Model.md`,
  `docs/physical-data-model.md`, `docs/API-Catalog.md` (the new list).
- The UAT data-quality script's own notes.
- `docs/Exception-Report-Implementation-Plan.md` D16: its quoted wording
  gets a pointer to D13.
- `docs/Reference-Data-Management-Screen-Implementation-Plan.md`: activity
  types join its lists (D5, D12) — written 2026-10-28.

## 6. Technical addendum

**The 11 places today (code search, 2026-10-28):**

| # | Where | What it lists |
|---|---|---|
| 1 | `backend/app/domains/activity/schemas.py:9` `ActivityType` | all 13 (Pydantic `Literal`; feeds the generated `sales-os-app/src/types/api.ts`) |
| 2 | `schemas.py:20` `SALES_DEVELOPMENT_ACTIVITY_TYPES` | the six: hospital optional (`:137`), Outcome required (`:145`) |
| 3 | `schemas.py:35` `NOT_CUSTOMER_FACING_TYPES` | eight: no next action (`:107`), can't close a reminder (`:288`); also `activity/service.py:170` (BR-ACT-11) and `opportunity/schemas.py:316` |
| 4 | `opportunity/schemas.py:226` `FirstActivityType` | five: first activity on a new lead |
| 5 | `reporting/repository.py:77` `_CONTACT_ACTIVITY_TYPES` | four: "Not visited" (`:93`), hospital last visit (`:464`) and Customer with No Activity (`:1010` on 2026-11-30, passed to the database function `cabio_app_account_last_contact`, migration 0065) |
| 6 | `docs/Physical-Schema.sql:412` `chk_activity_account_required` | the six (migration 0028) |
| 7 | `sales-os-app/src/components/LogActivityModal.tsx:26` | all 13, names and order for the dropdown |
| 8 | `LogActivityModal.tsx:46` | the six (`:101`, `:106`, `:146`, `:205`, `:212`, `:351`, `:361`) |
| 9 | `sales-os-app/src/components/CloseReminderModal.tsx:80` | five: closing a next action |
| 10 | `scripts/uat_data_quality_check.py:389` | eight (section 7a) |
| 11 | `scripts/vendor_pipeline_report.py:135` | Visit and Meeting only (D10) |

`sales-os-app/src/utils/activityTypes.ts:6` (icons, colours, names for the
timeline, `ReminderRow.tsx` and `DailyActivityReportScreen.tsx`) becomes
the one shared function, e.g. `getActivityTypeStyle(code)` (D9): icon
and colour from the app, name sent with the activity (D16); an unknown
code gets the Note style, as `ActivityTimeline.tsx:57` and
`DailyActivityReportScreen.tsx:26` do today. `LogActivityModal.tsx:26`'s
own emoji labels and `ReminderRow.tsx:54,154`'s inline fallbacks switch
to it.

**Single-type rules that stay in code:** `schemas.py:101` (urgent,
Manager Note), `:128` (Relationship Support's description; its Opportunity
check at `:119` moved to the service, D18), `:154` (Other
Development), `activity/router.py:153`, `activity/service.py:204`, `:237`,
`opportunity/schemas.py:314`, `LogActivityModal.tsx:100-102`, `:217`,
`:495`. Added 2026-11-30: the Manager Note privacy policy
`activity_select` (migration 0067) and `reporting/repository.py:488`
(left out of Activity Levels). The table's code column is the stable key
these refer to.

**Migration (next free number at build):**
- `activity_type_ref` (`code` varchar(50) PK, `label` varchar(100) NOT
  NULL, `sort_order` smallint NOT NULL, `counts_as_contact` bool,
  `needs_next_action` bool, `needs_account` bool, `opportunity_rule`
  varchar(20) CHECK in ('REQUIRED', 'OPTIONAL', 'NOT_OFFERED'),
  `needs_outcome_notes` bool, all NOT NULL; `is_active` bool DEFAULT
  true). Seeded with the 13 rows above.
- `activity.activity_type` gains an FK to `activity_type_ref.code` (the
  safety lock); existing rows unchanged.
- No RLS policy (D7), like `lead_source`.
- `chk_activity_account_required` is dropped and replaced by a
  `BEFORE INSERT OR UPDATE` trigger on `activity` that refuses a NULL
  `account_id` when the type's `needs_account` is true (D8; a CHECK can't
  read another table).

**Server:**
- `ActivityType` becomes `str` in the schemas; the Pydantic validators
  that test type groups (`schemas.py:107`, `:137`, `:145`, `:288`;
  `opportunity/schemas.py:226`, `:316`) move to the services, which read
  the table through a small repository (one query per request; the table
  has 13 rows). Error messages unchanged apart from D14 (raised as
  `BusinessRuleViolation`; two new sentences). Single-type validators stay
  in the schemas.
- `reporting/repository.py`: `_CONTACT_ACTIVITY_TYPES` becomes a subquery
  on `counts_as_contact`; Customer with No Activity reads the same codes
  and passes them to `cabio_app_account_last_contact`, which already takes
  the list (no change to the function).
  `tests/domains/reporting/test_no_activity_customers.py:145` checks the
  same four codes against the table instead of the constant.
- `master_data.py`: new `ACTIVITY_TYPES = "activity-types"` entity, active
  rows by `sort_order`.
- D13: `NoActivityCustomersResponse` gains the labels of the types with
  `counts_as_contact`, ordered by `sort_order`, not filtered on
  `is_active` — the same rows the count reads.
- D16 (built in step 3): `ActivityResponse`, `ActivityReportRow` and
  `ActivityContextNested` (`activity/schemas.py`) gain the type's label,
  read from `activity_type_ref` whether or not the row is active. `api.ts`
  regenerated.
- D18 (built in step 3): `_require_opportunity_for_type` in
  `activity/service.py`, called from `log_activity`'s field checks and from
  `patch_reminder` before anything changes (not when
  `produced_opportunity_id` is given: no closing activity is saved then).

**Frontend:** `services` call for `/master-data/activity-types` (fetched at
sign-in, kept for the session, re-fetched in the background when a form
opens; D17);
`LogActivityModal.tsx`, `CloseReminderModal.tsx` and `QuickLeadModal.tsx`
build their lists and show/hide fields from it; `activityTypes.ts` keeps
icons and colours. `NoActivityCustomersReportScreen.tsx` (`:47`, `:205`
on 2026-11-30) joins the labels sent: "A, B, C or D" in the box, "A, B, C
and D" in the line (D13). `api.ts` regenerated.

**Scripts:** `uat_data_quality_check.py` joins `activity_type_ref`
instead of naming types, and keeps the named list for a database without
the table (D15). `vendor_pipeline_report.py` unchanged (D10).

**Tests:**
- every group the old lists held equals the table's answers (13 rows,
  same yes/no as section 1);
- the hospital trigger refuses a missing hospital for the 7 types that
  need one and allows it for the six (D8);
- a type added to the table with its answers is offered and checked
  without a code change (D5);
- the No Activity report's names follow `counts_as_contact`: a counting
  type added to the table is named, and a switched-off counting type stays
  named (D13);
- an activity of a switched-off type is still sent with its name (D16);
- a "Must be chosen" type is refused without an Opportunity, on logging and
  on closing a next action, and saved with one (D18);
- existing activity, reminder, opportunity and reporting tests pass
  unchanged in what they assert; frontend type check and lint.
