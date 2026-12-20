# Duplicate Opportunity Warning — Implementation Plan

**Status:** Approved 2026-12-14 (Basheer).
**Traceability rows:** none today. When built, a new "Commitment beyond
contract" row, next to row 3 (the hospital duplicate warning).
**Design / discussion:** Progress-Archive 2026-12-13 "Duplicate Opportunity
at Hitha Multi-speciality Hospital" and 2026-12-14 "Fahad closed the
duplicate Hitha Opportunity" (both Plan & Chore 2). Mirrors the hospital
duplicate warning (BR-ACC-03, `docs/Duplicate-Hospital-Prevention-Implementation-Plan.md`).

## Decisions

- Warn when a new Opportunity is created at a customer that already has an
  open Opportunity in the same SBU, whatever its products — Basheer, 2026-12-13
- The warning offers "Open it" and "Create anyway"; every warning and every
  "Create anyway" is logged — Basheer, 2026-12-13
- No manager report in the app; managers review their reps' customers,
  Opportunities and activities weekly as a working practice — Basheer, 2026-12-13
- On Hold counts as open, as well as Active; Won and Lost don't — Basheer, 2026-12-14
- When a colleague owns the open Opportunity, the warning shows its name,
  owner, stage and status, with "Owned by <name> — speak to them first" in
  place of "Open it"; never its value or notes — Basheer, 2026-12-14
- Same customer only; a branch and its main hospital are checked
  separately — Basheer, 2026-12-14
- When the form was opened from closing a next action or from converting a
  marketing lead, "Open it" is replaced by "Cancel — I'll use the existing
  one": the form closes without saving and that screen carries on as it
  does after a Cancel today (closing a next action asks for a follow-up;
  the marketing lead stays unconverted), so the half-done work there isn't
  lost. The rep then logs the visit on the existing Opportunity from its
  own page, as a separate step. A one-press "Use this one" (visit and
  follow-up saved on the existing Opportunity; lead marked converted into
  it) goes to the Backlog, not this plan — Basheer, 2026-12-14
- The warning shows early, before the rep fills in the form, in all five
  ways in: at the top of the form as soon as it opens where the customer
  is already known (closing a next action, converting a marketing lead,
  Customer 360, Project Directory), and the moment the customer is picked
  with "+ Lead" — Basheer, 2026-12-14 (widened from the first two cases
  the same day)
- The early warning is the only check: no second check when Create is
  pressed. While the warning shows, the rest of the form stays locked
  until "Create anyway" is pressed; Create then saves as normal, and the
  server logs that "Create anyway" was pressed — Basheer, 2026-12-14
  (replaces "the check on Create stays as well" and the save-time check)
- While the check is waiting for its answer, Create can't be pressed. If the
  check fails, the form says "Couldn't check for existing Opportunities"
  with a Retry button; if it still fails after Retry, staff can create the
  Opportunity anyway, with the message still showing — Basheer, 2026-12-20
- Admin and General Manager: their SBU box starts empty, so their check runs
  once both customer and SBU are chosen, not as the form opens
  — Basheer, 2026-12-20
- The check asks the server every time; an earlier answer is never reused
  (the app otherwise reuses one for 30 seconds, `main.tsx:20`, and could
  miss an Opportunity just saved) — Basheer, 2026-12-20
- The form lock stays, but the customer box stays open while the warning
  shows, wherever it can be changed today, so a wrong pick can be corrected;
  for Admin and General Manager, who alone have an SBU box, that stays open
  too. Changing either runs the check again, and an earlier "Create anyway"
  no longer counts — Basheer, 2026-12-20
- Reaches UAT with the next full move from Dev, no separate trip —
  Basheer, 2026-12-14

## Figures and sources

- Fahad's two "SonoScape S11PLUS" Opportunities at Hitha Multi-speciality
  Hospital, 31 Aug and 7 Dec, ₹8 L each; the 31 Aug one On Hold until
  11 Dec 23:29 — read-only UAT look, 13 Dec (Basheer's yes), Progress-Archive 2026-12-13
- Fahad closed the 7 Dec one as Lost ("done", night of 13 Dec) — Basheer, 2026-12-14
- Why Fahad created the second one is not known yet; question sent by
  Basheer 14 Dec — Progress-Archive 2026-12-14
- 14 possible duplicate Opportunities on UAT — candidate scan, 19 Nov,
  Progress-Archive 2026-11 ("Case studies for the team")
- The customer's Opportunities tab shows only Active ones until "Show All"
  is pressed — `Customer360Screen.tsx:479`, read 2026-12-14; decision 1 of
  `docs/Customer360-Active-Opportunities-Filter-Implementation-Plan.md`
- A rep can open only Opportunities they own, share a split in, or hold a
  next action on — database rule `opportunity_tier_visibility`,
  `docs/Physical-Schema.sql`, read 2026-12-14
- Five places open the New Opportunity form; one server route saves it —
  code search, 2026-12-14 (section 3)
- "Nishad" in section 1 — a real Cabio rep's name used as a made-up example

## 1. In plain terms

**What went wrong.** On 7 December Fahad created a SonoScape S11PLUS
Opportunity at Hitha Multi-speciality Hospital. He already had one there
from 31 August. Nothing in the app told him. The old one was On Hold at
the time, and the hospital's Opportunities tab hides On Hold Opportunities
until "Show All" is pressed, so it was probably out of sight (a guess until
Fahad answers). Two copies of one sale make the pipeline count it twice.

**What changes.** Screen: the New Opportunity form, wherever it is opened
(the "+ Lead" button at the top, a customer's page, closing a next action,
the marketing lead review list, the Project Directory).

- As soon as the form knows the customer (it opens with one, or the rep
  picks one with "+ Lead"), the app checks whether that customer already
  has an Active or On Hold Opportunity in the same SBU.
- While waiting for the answer: Create can't be pressed.
- The check fails (signal lost, server fault): the form says "Couldn't check
  for existing Opportunities" with a Retry button. If it still fails after
  Retry, the rep can create the Opportunity, with the message still showing.
- None: the form works as today.
- One or more: the form locks, except the customer box (and Admin's or
  General Manager's SBU box). The top of the form
  shows "This customer already has an open Opportunity" and lists each
  one: name, owner, stage, status.
  - The rep's own (or one they are allowed to open): an "Open it" button
    that closes the form and opens that Opportunity.
  - A colleague's that the rep can't open: "Owned by Nishad — speak to them
    first". The rep sees no value and no notes.
  - "Create anyway" unlocks the form. The rep fills it in, presses Create
    and saves the First activity as today; nothing is checked again.
- If the rep changes the customer in "+ Lead" (or Admin or General Manager
  changes the SBU), the check runs again for the new choice, and an
  earlier "Create anyway" no longer counts.
- Each warning and each "Create anyway" is written to the server's log,
  as the hospital warning does. Nobody is notified.
- When the form came from closing a next action or converting a marketing
  lead, the first button reads "Cancel — I'll use the existing one"
  instead of "Open it": leaving that screen would lose the visit or the
  lead being worked on.
- The warning shows early, so the rep doesn't fill in the form for
  nothing: from a customer's page, a project, closing a next action or
  converting a lead, it is at the top of the form as soon as it opens;
  with "+ Lead", it appears the moment the customer is picked. There is
  no second check when Create is pressed.
- Admin and General Manager pick the SBU on the form, and it starts empty;
  their check runs once both customer and SBU are chosen, and uses the SBU
  they picked.

This lands on Dev first and reaches UAT with the next full move from Dev.

### On a phone

The warning sits above the form's buttons, as the hospital warning does.
Each existing Opportunity is a block: name on the first line, then owner,
stage and status, then its button full width. "Create anyway" is full width
below the list.

## 2. Build order

1. **Server lookup and log** (one commit). A read-only lookup returns the
   customer's open Opportunities in the chosen SBU, and is logged when it
   finds any. A small database function returns name, owner, stage and
   status of every open Opportunity at the customer, including ones the
   rep can't open (needs a migration). Saving a new Opportunity is
   unchanged except that it logs when "Create anyway" was pressed. Tests:
   no match, Active match, On Hold match, Won/Lost ignored, other SBU
   ignored, branch ignored, colleague's Opportunity shown without access,
   Admin/GM's picked SBU used, "Create anyway" logged on save.
   *Until step 2 lands, nothing changes on Dev's screens.*
2. **The form shows the warning** (one commit, may share step 1's if built
   together). Warning box at the top in all five ways in (as the form
   opens, or when "+ Lead"'s customer is picked), buttons, the rest of the
   form locked until "Create anyway", the check re-run when the customer
   or (Admin/GM) the SBU changes.
3. **Manual E2E on Dev**, test plan written before the build.

## 3. What could be affected

Opening the New Opportunity form changes; saving it changes only by one
log line. Every way in (code search, 2026-12-14):

- (a) Screens that save it directly — all through the one New Opportunity
  form:
  1. "+ Lead" button in the top bar (`DemoApp.tsx:1045`)
  2. Customer 360 (`Customer360Screen.tsx:1355`)
  3. Closing a next action with "new Opportunity" (`CloseReminderModal.tsx:807`)
  4. Marketing lead review, Convert (`MarketingLeadReviewQueueScreen.tsx:226`)
  5. Project Directory (`ProjectDirectoryScreen.tsx:228`)
- (b) Reports or links that open those screens with a filter: none change —
  they open the screens above, which get the warning through the form.
- (c) Other saves: none. No import script or other server code creates an
  Opportunity (`create_opportunity` is called only by its route).

Each of the five gets a check in the E2E: a duplicate warns, a
non-duplicate works as before.

## 4. Not in this plan (with reasons)

- Showing On Hold Opportunities on the customer's Opportunities tab by
  default: the warning already catches the case; changing the tab reverses
  Basheer's 2026-09-30 decision and needs its own discussion.
- Linking a marketing lead to an existing Opportunity instead of creating
  one: a new feature; raise separately if the "Cancel" button proves
  awkward in use.
- Merging duplicates, manager alerts, cleaning up existing duplicates on
  UAT: not decided; the weekly manager review covers them for now.
- Matching on product or Opportunity name: Basheer chose any open
  Opportunity, so no product rule is needed.

## 5. Business rules and records to update

- Business-Rules: new BR-OP-23 "Warning Before a Second Open Opportunity",
  written when the plan is approved.
- Traceability: new "Commitment beyond contract" row when built.
- Physical-Schema.sql regenerated after the migration.
- Test plan: `docs/Duplicate-Opportunity-Warning-Manual-E2E-Test-Plan.md`.

## 6. Technical addendum

- **Server:** a new read-only route, e.g.
  `GET /accounts/{id}/opportunities/open-check?sbu_id=`, resolving the
  target SBU as `create_opportunity` does (BR-OP-12) and returning open
  Opportunities (status_code ACTIVE or ON_HOLD) with the same `account_id`
  and `sbu_id`; logs `opportunity_possible_duplicate_warned` when it finds
  any. No 409 and no `force_create`. `OpportunityCreate` gains a
  `duplicate_override: bool = False` flag (name to settle in the build);
  `OpportunityService.create_opportunity`
  (`backend/app/domains/opportunity/service.py:274`) logs
  `opportunity_duplicate_override_confirmed` when it is set.
- **Seeing colleagues' rows:** RLS `opportunity_tier_visibility` hides a
  rep's colleagues' Opportunities, so the lookup goes through a new
  SECURITY DEFINER function (migration), returning id, name, owner display
  name, stage name, status name only, like
  `cabio_app_account_opportunities` (BR-ACT-10). Each candidate carries
  `can_open`, checked through the normal RLS-scoped read.
- **Form:** `sales-os-app/src/components/QuickLeadModal.tsx`.
  While candidates are shown, Create and the form's fields, except the
  customer box with its "+ Add Customer" (where `lockAccount` is off) and
  the Admin/GM SBU box, are disabled until "Create anyway" (cleared again
  when the customer or SBU changes), which also sets the override flag sent with the
  save. A new prop says whether "Open it" or "Cancel — I'll use the existing
  one" is shown (set by `CloseReminderModal` and
  `MarketingLeadReviewQueueScreen`). Whenever the form knows the customer
  (`initialAccountId` on opening, or the account picked in "+ Lead"; and
  for Admin/GM, again when the SBU is changed), it asks for the customer's
  open Opportunities in the target SBU through the route above and shows
  the warning at once. For Admin/GM no request is sent until an SBU is
  picked (`QuickLeadModal.tsx:312` opens with it empty; the server refuses
  a missing one). `AddCustomerModal.tsx` lines 163–235 are the
  pattern for the warning box.
- **Tests:** backend service and router tests for each case in step 1;
  frontend tests for the warning, the locked form, the re-check on a
  customer or SBU change, both button wordings, Create disabled while the
  check is pending, and a failed check (message, Retry, Create allowed
  after Retry fails). A failed check must not be read as an empty list, as
  the form's other lookups do (`QuickLeadModal.tsx:175`, `:285`). With no
  signal the app's lookups may wait instead of failing; that must also end
  in the message, never in a Create that stays locked (check in the build).
