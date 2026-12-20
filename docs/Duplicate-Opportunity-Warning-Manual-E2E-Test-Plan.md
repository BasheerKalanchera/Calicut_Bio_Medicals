<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Duplicate Opportunity Warning — Manual E2E Test Plan

**Covers:** `docs/Duplicate-Opportunity-Warning-Implementation-Plan.md` (Approved 2026-12-14) and BR-OP-23.
**Built:** not yet.
**Where:** Dev, Imaging and Critical Care.
**Status:** written before the build (Plan & Chore 2, 14 Dec). Wording of
the warning, its buttons and the "Owned by" line is the plan's wording
until the build lands; re-checked against the code before step 1 (P2).

## Checked against live data

Checked read-only on Dev, 2026-12-14, as Abdul Latheef P (Admin), then as
Demo Rep, Vivek, Rudrappa and Basheer K for the hide-checks, with all
three RLS settings (user, role, SBU) set and verified, rolled back. Output:
`dev_dup_opp_e2e_check.txt` and `dev_dup_opp_e2e_check2.txt` in the Plan &
Chore 2 scratchpad.

- **Who sees:** Demo Rep (Imaging, Sales Staff, reports to Demo Manager)
  can open his own "SonoScape ultrasound for the new wing" (Demo Hospital,
  Mangaluru), and none of the 5 open Imaging Opportunities at Al Shifa
  Hospital Perinthalmanna (Fahad 2, Fazal 2, Basheer K 1) — the hide-check.
  Vivek (Critical Care, Sales Staff) can't open Nishad K V's On Hold "New
  ICU Monitor deal" (Aster DM). Rudrappa (Imaging, Sales Staff) can open
  his own "Good Marketing lead" (another hospital) but not Basheer K's
  "USG m/c" (another hospital). Basheer K (Imaging, SBU Manager) can open
  his own "USG" (Elite Diagnostics). Haroon Sidheeq (General Manager) sees
  all.
- **Who can approve:** n/a — nothing in this feature is approved.
- **Who can save:** each tester creates Opportunities as owner (the Owner
  box starts empty, so the steps pick the tester). Demo Rep's open customer-level next action "Send the
  SonoScape brochure" (Demo Hospital, Mangaluru, due 12 Dec) is used for
  the close-a-next-action way in. Rudrappa's waiting marketing lead ("This
  is IndiaMart lead for rep reassignment testing", no customer on it) is
  used for the convert way in; it is never converted.
- **Existing values:** open means Active or On Hold; by customer and SBU:
  - Demo Hospital, Mangaluru, Imaging: 1 open (Demo Rep's, Demo, Active).
  - Al Shifa Hospital Perinthalmanna, Imaging: 5 open, none Demo Rep's.
  - asdf - Test Regression (a branch of Al Shifa Hospital Perinthalmanna): 0 open.
  - Test hospital 3: 0 open in Imaging; 1 in Critical Care (Arun Adarsh's
    "zz NoActivity colleague", Lead, Active).
  - Aster DM, Critical Care: 1 open, On Hold only (Nishad K V's "New ICU
    Monitor deal", Negotiation).
  - another hospital, Imaging: 2 open (Basheer K's "USG m/c", Rudrappa's
    "Good Marketing lead").
  - Elite Diagnostics, Imaging: 1 open (Basheer K's "USG", Qualified,
    Active); its project "Imaging upgrede" (Active, owner Basheer K).
  - No customer on Dev has only Won/Lost Opportunities in an SBU, so step
    8 makes one.
  - Dev already holds 11 customer-and-SBU pairs with 2 or more open
    Opportunities (old test data); the warning lists them all, so only the
    customers above are used.

Button labels, messages and the order of checks are taken from the code,
not the design doc. Today's form (`QuickLeadModal.tsx`, read 14 Dec):
title "New Opportunity", button "Create"; Create first opens the First
activity pop-up, and the Opportunity is sent to the server only when that
pop-up is saved. The warning is checked only once, early, with the rest of
the form locked until "Create anyway" (plan decision 9, Basheer 14 Dec);
nothing is checked when Create is pressed. New lines use the plan's
wording until the build lands.

## Figures and sources

- Users, roles, SBUs, managers, open Opportunities, branches, projects,
  next actions and marketing leads above — Dev queries, 14 Dec
  (scratchpad files above)
- 11 customer-and-SBU pairs with 2+ open Opportunities — same Dev query, 14 Dec
- Warning wording ("This customer already has an open Opportunity", "Open
  it", "Owned by <name> — speak to them first", "Create anyway", "Cancel —
  I'll use the existing one") — plan section 1 and decisions
- Log names `opportunity_possible_duplicate_warned` and
  `opportunity_duplicate_override_confirmed` — plan section 6
- Opportunity names starting "zz Dup E2E", the Lost reason "Other" and
  the note "E2E test data" — made-up test data

**Tags:** every step starts with `[Simple]` (one click/type/verify-a-value,
Basheer runs it) or `[Complex: <reason>]` (layout shift, multi-step,
cross-screen/cross-role, or a genuine visual check). Basheer runs Complex
steps too, from exact instructions; a step Claude drives in the browser
says so — `[Complex: Claude — <reason>]` — and only when it can't be judged
by eye (e.g. measuring whether something runs past its card), to save
usage credits (Basheer, 2026-10-29). Steps are grouped by login: switch
only when the next step needs a different person; a step whose result is
the same for any role runs as whoever is logged in (Basheer, 2026-11-18).
Saves to
Dev are "Basheer clicks, Claude watches"; Claude reads the record back in
the app.

**Phone:** this is a phone app (PWA). Every screen, card and pop-up the
feature adds or changes gets its own `[Complex: phone layout]` step: at
phone width, every row, arrow and tab opened, nothing runs past the card
and nothing looks squashed. A save-time check refuses a plan without at
least one. Basheer runs it at 390, 768 and 1280 px; nobody checks in a
browser before handover (Basheer, 2026-10-29), so this step is the first
look. Claude measures in the browser only if something looks off.

**Opportunities:** every step that names an Opportunity puts its hospital
beside it in brackets, e.g. "usg m/c" (aster medicity). An Opportunity the
test creates has its hospital fixed in this plan, never "any hospital".

## Pre-flight

- P1. [Simple] Dev backend restarted since the feature's last backend
  change; Dev's database at the feature's migration (`alembic current`). —
- P2. [Complex: wording] Claude re-reads the built form and puts the
  exact warning text and button labels into the steps below. —
- P3. [Complex: data] Claude re-runs the live-data check above: the
  records and counts still match (another E2E may have changed them). —

## A — Demo Rep (Imaging, Sales Staff)

1. [Complex: visual check] Customer Directory → Demo Hospital, Mangaluru →
   New Opportunity. **Expected:** before typing anything, the warning
   "This customer already has an open Opportunity" is at the top of the
   form with one row: "SonoScape ultrasound for the new wing" (Demo
   Hospital, Mangaluru), Demo Rep, Demo, Active, and an "Open it" button. —
2. [Simple] Press "Open it". **Expected:** the form closes and the
   Opportunity page of "SonoScape ultrasound for the new wing" (Demo
   Hospital, Mangaluru) opens. Nothing saved. —
3. [Simple] Back on Demo Hospital, Mangaluru → New Opportunity, warning
   showing. Try to type in the name box and to press Create. **Expected:**
   both are locked. —
4. [Simple] Press "Create anyway". **Expected:** the form unlocks. —
5. [Complex: multi-step, a save] Name "zz Dup E2E – Create anyway", stage
   Lead, Owner Demo Rep, chance 10, Create; in the First activity pop-up, a Visit today,
   "E2E test", any next action; Save. **Expected:** saved at once, no
   second warning; Claude reads the customer's Opportunities tab back and
   finds exactly one "zz Dup E2E – Create anyway" (Demo Hospital,
   Mangaluru), with its Visit and next action. —
6. [Complex: hide-check] Top bar "+ Lead" → pick Al Shifa Hospital
   Perinthalmanna. **Expected:** the warning appears as soon as the
   customer is picked, listing 5 Opportunities (Al Shifa Hospital
   Perinthalmanna): Fahad's "Test fast track deal from customer 360" and
   "New Fastrack deal direct to Order", Fazal's "New opportunity" and "New
   opportunity for hospital pick", Basheer K's "Test buyback opportunity".
   Each shows owner, stage and status and "Owned by <owner> — speak to
   them first"; no "Open it", no value, no notes. Close the form. —
7. [Simple] "+ Lead" → pick asdf - Test Regression (a branch of Al Shifa
   Hospital Perinthalmanna). **Expected:** no warning (the main hospital's
   Opportunities don't count). Close the form. —
7a. [Complex: multi-step] "+ Lead" → pick Al Shifa Hospital
   Perinthalmanna; warning showing. Change the customer to asdf - Test
   Regression without pressing "Create anyway". **Expected:** the customer
   box can be changed; the warning goes and the form unlocks. Pick Al Shifa
   Hospital Perinthalmanna again, press "Create anyway", then change the
   customer to Demo Hospital, Mangaluru. **Expected:** the warning shows
   for Demo Hospital, Mangaluru and the form is locked again. Close the
   form, nothing saved. —
8. [Complex: multi-step, saves] "+ Lead" → pick Test hospital 3.
   **Expected:** no warning (its only open Opportunity is Critical Care).
   Name "zz Dup E2E – other SBU", stage Lead, Owner Demo Rep, chance 10,
   Create, First activity Visit today, "E2E test", any next action and due
   date; Save. **Expected:** saved as today. Then on its page, Edit →
   status Lost, Loss Reason "Other", save; in the "Why this change?"
   pop-up that opens (it closes the next action just made), note "E2E test
   data", Save. **Expected:** Lost, its next action closed. —
9. [Simple] "+ Lead" → pick Test hospital 3 again. **Expected:** no
   warning (Lost doesn't count). Close the form. —
10. [Complex: cross-screen] My Work → next action "Send the SonoScape
    brochure" (Demo Hospital, Mangaluru) → close it, choose to create a new
    Opportunity. **Expected:** the New Opportunity form opens with the
    warning already at the top: "SonoScape ultrasound for the new wing"
    (Demo Hospital, Mangaluru) and "zz Dup E2E – Create anyway" (Demo
    Hospital, Mangaluru), the rest of the form locked; the first button reads "Cancel — I'll use the
    existing one", not "Open it". —
11. [Complex: cross-screen] Press "Cancel — I'll use the existing one".
    **Expected:** the form closes without saving; the close-a-next-action
    pop-up carries on as after a Cancel today. Then cancel that pop-up
    too. **Expected:** "Send the SonoScape brochure" is still open in My
    Work. —
12. [Complex: phone layout] Phone width (390, 768, 1280 px): Demo
    Hospital, Mangaluru → New Opportunity (2 rows), and "+ Lead" with Al
    Shifa Hospital Perinthalmanna (5 rows). **Expected:** the warning sits
    above the form's buttons; each Opportunity is a block — name on the
    first line, then owner, stage and status, then its button full width;
    "Create anyway" full width below the list; the locked form below is
    clearly greyed out; nothing runs past the pop-up. —
13. [Complex: visual check] Demo Hospital, Mangaluru → New Opportunity →
    "Create anyway". Stage Demo, chance 50 (the demo dates and Expected
    Closure Date boxes appear). Pick a date in each. **Expected:** each
    reads like "11 Dec 2026". Close the form, nothing saved. **Expected:** no "2026-12-12", no
    "12/11/2026". —

## B — Vivek (Critical Care, Sales Staff)

14. [Complex: hide-check] Customer Directory → Aster DM. **Expected:** the
    Opportunities tab (Active, before "Show All") doesn't show "New ICU
    Monitor deal". New Opportunity. **Expected:** the warning lists "New
    ICU Monitor deal" (Aster DM), Nishad K V, Negotiation, On-Hold, with
    "Owned by Nishad K V — speak to them first"; no value, no notes. Close
    the form. —

## C — Rudrappa (Imaging, Sales Staff)

15. [Complex: cross-screen] Marketing leads → the lead "This is IndiaMart
    lead for rep reassignment testing" → Convert. **Expected:** the form
    opens with no customer and no warning. Pick another hospital.
    **Expected:** the warning appears at once with "Good Marketing lead"
    (another hospital), Rudrappa, with "Cancel — I'll use the existing
    one", and "USG m/c" (another hospital), Basheer K, with "Owned by
    Basheer K — speak to them first". —
16. [Simple] Press "Cancel — I'll use the existing one". **Expected:** the
    form closes, nothing saved; the lead is still in the waiting list,
    not converted. —
17. [Simple] Convert the same lead again → pick Test hospital 3.
    **Expected:** no warning. Close the form; the lead stays unconverted. —

## D — Basheer K (Imaging, SBU Manager)

18. [Complex: visual check] Project Directory → "Imaging upgrede" (Elite
    Diagnostics) → New Opportunity. **Expected:** before typing anything,
    the warning shows "USG" (Elite Diagnostics), Basheer K, Qualified,
    Active, with "Open it". Close the form. —
19. [Simple] Project Directory → "Sample proejct" (Test hospital 3) → New
    Opportunity. **Expected:** no warning (Imaging has only the Lost "zz
    Dup E2E – other SBU" (Test hospital 3)). Close the form. —

## E — Haroon Sidheeq (General Manager)

20. [Complex: multi-step] "+ Lead" → SBU Imaging → pick Test hospital 3.
    **Expected:** no warning. Change SBU to Critical Care. **Expected:**
    the warning appears: "zz NoActivity colleague" (Test hospital 3), Arun
    Adarsh, Lead, Active, with "Open it". Close the form. —
20a. [Complex: multi-step] Customer Directory → Test hospital 3 → New
    Opportunity. **Expected:** the SBU box is empty; no warning and no
    error message. Pick SBU Critical Care. **Expected:** the warning
    appears with "zz NoActivity colleague" (Test hospital 3). Close the
    form. —
20b. [Complex: Claude — needs the check blocked in the browser] "+ Lead" →
    SBU Critical Care → pick Test hospital 3, with only the check's request
    held back, then blocked. **Expected:** while it waits, Create can't be
    pressed; once it fails, "Couldn't check for existing Opportunities"
    with Retry. Press Retry, still blocked. **Expected:** the message
    stays and Create can be pressed. Unblock, press Retry. **Expected:**
    the warning appears. Close the form, nothing saved. —

## F — Server log (as whoever is logged in)

21. [Complex: Claude — not on screen] Claude reads the Dev backend log for
    steps 1, 3, 6 and 5. **Expected:** an
    `opportunity_possible_duplicate_warned` line each time a warning was
    shown (steps 1, 3, 6) and one `opportunity_duplicate_override_confirmed`
    for the save in step 5; no notification sent to anyone. —

## G — Clean-up (Demo Rep)

22. [Complex: a save] "zz Dup E2E – Create anyway" (Demo Hospital,
    Mangaluru) → Edit → status Lost, Loss Reason "Other", save; in the "Why
    this change?" pop-up, note "E2E test data", Save.
    **Expected:** Lost; Demo Hospital, Mangaluru back to one open
    Opportunity. The E2E's activities stay (activities can't be deleted). —
