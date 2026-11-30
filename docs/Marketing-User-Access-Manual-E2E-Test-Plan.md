<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Marketing User Access — Manual E2E Test Plan

**Covers:** `docs/Marketing-User-Access-Implementation-Plan.md`, steps 1–3
(D1–D6), one run after the build. Written 2026-11-30, ahead of the build.
**Built:** not yet built.
**Where:** Dev.

**What this run proves.** Two things. First, the sales screens no longer
offer a Marketing User as a person on a sales record, and the server
refuses such a save even when the screen is bypassed. Second, a Marketing
User's sign-in gets only the Marketing data and the few lists the New
Marketing Lead form needs. Everything else is refused, and other roles
see no change. Most steps open a list and close it without saving. Only
B2 and B3 save (one test marketing lead and one comment on it).

## Checked against live data

Checked read-only on Dev, 2026-11-30, with the database's admin
connection (it sees every row, so there are no access settings to set),
read-only and rolled back. Re-run at P2 just before the run.

- **Who sees:** testers Basheer K (SBU Manager, Imaging), Marketing Test
  User (Marketing User, no SBU or zone, manager Abdul Latheef P), Haroon
  Sidheeq (General Manager). The hide-check person is Marketing Test
  User: they must NOT get "usg m/c" (aster medicity) or the hospital and
  contact lists from the server (B6).
- **Who can approve:** the "Approved By" list (Fast-Track) must leave out
  Marketing Test User and Marketing User; everyone else stays as today.
- **Who can save:** the Owner, "Referred By" colleague list, Add
  Contributor, "Assign Next Action To", "Assign To" and project Owner
  lists must leave out both Marketing Users; Fahad (Sales Staff,
  Imaging) must still be offered.
- **Existing values:** 2 Marketing Users on Dev (Marketing Test User,
  Marketing User), both active. No Opportunity, split, next action,
  referral or Fast-Track approval names either of them (D7, Dev half:
  nothing to fix). "usg m/c" (aster medicity): owner Basheer K, Imaging,
  stage Demo, splits Basheer K 80 % and Fazal 20 %, no referral note;
  Basheer K's open next action on it: "Call Mr Ajman for the budget
  decision", due 18 Oct 2026. Marketing leads: 14, all created by
  Marketing User (2 New, 5 Converted, 7 Discarded).

Button labels and list names are taken from the code (read 2026-11-30,
before the build). The server's refusal wording doesn't exist yet: the
"not allowed" messages are filled in from the built code at the pre-E2E
review, before step 1.

## Figures and sources

- 2 Marketing Users, testers' roles, SBUs, zones and managers — Dev
  query, 2026-11-30
- No records naming a Marketing User (owner, split, next action,
  referral, Fast-Track approver) — Dev query, 2026-11-30
- 14 marketing leads by status — Dev query, 2026-11-30
- "usg m/c" (aster medicity) owner, stage, SBU, splits; the "Call Mr
  Ajman…" next action and its due date — Dev query, 2026-11-30
- Labels "Owner *", "Referred By", "Select colleague", "External
  referrer (not Cabio staff)", "Fast-Track this Opportunity", "Approved
  By" — `QuickLeadModal.tsx:571-641`, 2026-11-30
- "Owner", "Referred By", "Approved By" on the edit pop-up —
  `OpportunityDetailScreen.tsx:2005-2069`; "Add Contributor", "Select
  user" on the Splits tab — `:693-704`, 2026-11-30
- "Assign Next Action To" — `LogActivityModal.tsx:572`; "Assign To" —
  `CloseReminderModal.tsx:770`, 2026-11-30
- Project "Owner *" / "Owner" — `Customer360Screen.tsx:1331`, `:1345`;
  `ProjectDirectoryScreen.tsx:461`, `:627`, 2026-11-30
- "Assign To *" on New Marketing Lead — `MarketingLeadCreateModal.tsx:210`,
  2026-11-30
- The lists the lead form reads (hospital search, products, lead
  sources, SBUs, people) — `MarketingLeadCreateModal.tsx:5-8`, 2026-11-30
- A General Manager may discard any lead; a discard needs a note —
  `marketing_lead/service.py:112`, `:147-152`, `schemas.py:23`, 2026-11-30
- "zz MUA E2E lead", its comment and discard note — made-up test values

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
This run creates no Opportunity; the test marketing lead is for aster
medicity.

**Server checks (A9–A13, B6–B7).** The screens hide Marketing Users, so a
refused save or a refused request can't be made by clicking. Claude sends
those requests from the open browser tab, with the signed-in person's own
sign-in, after asking Basheer before the first one. A refused save writes
nothing; Claude reads the record back in the app to show it is unchanged.

## Pre-flight

- P1. [Simple] Dev backend restarted since the feature's last backend change. —
- P2. [Simple] Claude re-runs the read-only Dev check: still no record
  naming a Marketing User; "usg m/c" (aster medicity) still Basheer K's,
  at Demo, splits 80/20; "Call Mr Ajman…" still open. —
- P3. [Simple] Claude fills in the refusal wording for A9–A13 and B6
  from the built code. Dev app open; Basheer signed in as Basheer K. —

## A — as Basheer K (SBU Manager, Imaging)

1. [Simple] Pipeline → New Opportunity. Open the "Owner *" list.
   **Expected:** no "Marketing Test User", no "Marketing User"; Fahad is
   there. Close without saving. —
2. [Simple] Same pop-up: Lead Source "Referral", leave "External referrer
   (not Cabio staff)" unticked, open "Referred By". **Expected:** "Select
   colleague" list without either Marketing User. Then tick "External
   referrer": a free-text "Referred By" box appears (D3's way of
   recording a marketing referral). Close without saving. —
3. [Simple] Same pop-up: tick "Fast-Track this Opportunity", open
   "Approved By". **Expected:** neither Marketing User listed. Close
   without saving. —
4. [Complex: three lists in one pop-up] Open "usg m/c" (aster medicity)
   → Edit. Open "Owner", then "Referred By" (Lead Source Referral,
   colleague), then "Approved By" (Fast-Track ticked). **Expected:**
   neither Marketing User in any of the three. Cancel without saving. —
5. [Simple] "usg m/c" (aster medicity) → Splits tab → edit → "Add
   Contributor" → "Select user". **Expected:** neither Marketing User;
   Fahad listed. Cancel without saving. —
6. [Simple] "usg m/c" (aster medicity) → Log Activity → "Assign Next
   Action To". **Expected:** neither Marketing User; Fahad listed. Close
   without saving. —
7. [Simple] My Work → Next actions → "Call Mr Ajman for the budget
   decision" ("usg m/c", aster medicity) → close it → "Assign To".
   **Expected:** neither Marketing User. Close without saving. —
8. [Complex: two screens] Customer 360 for aster medicity → new project
   → "Owner *"; then Project Directory → new project → "Owner *".
   **Expected:** neither Marketing User in either. Cancel both. —
9. [Complex: Claude — a save the screen no longer allows] Claude asks
   the server to make Marketing Test User the owner of "usg m/c" (aster
   medicity). **Expected:** refused, "<wording from P3>"; reopening the
   Opportunity still shows owner Basheer K. —
10. [Complex: Claude — a save the screen no longer allows] Add Marketing
    Test User as a split partner on "usg m/c" (aster medicity).
    **Expected:** refused; Splits tab still Basheer K 80 %, Fazal 20 %. —
11. [Complex: Claude — a save the screen no longer allows] Log a call on
    "usg m/c" (aster medicity) with the next action for Marketing Test
    User. **Expected:** refused; no new activity in the Activity tab. —
12. [Complex: Claude — a save the screen no longer allows] Set Marketing
    Test User as "Referred By" colleague on "usg m/c" (aster medicity).
    **Expected:** refused; "Referred By" unchanged (empty). —
13. [Complex: Claude — a save the screen no longer allows] Set Marketing
    Test User as the Fast-Track "Approved By" on "usg m/c" (aster
    medicity). **Expected:** refused; the Opportunity is unchanged. —
14. [Complex: phone layout] At 390, 768 and 1280 px: New Opportunity
    pop-up (Referral and Fast-Track sections opened), the Edit pop-up,
    Splits tab edit, Log Activity, Close Next Action, and both project
    pop-ups — each people list opened. **Expected:** as before the
    change, only shorter lists; nothing runs past the pop-up. —

## B — as Marketing Test User

1. [Simple] Sign in. **Expected:** the menu shows only the Marketing
   screens, as today. —
2. [Complex: Basheer clicks, Claude watches — a save to Dev] New
   Marketing Lead: search the hospital "aster medicity", pick a product,
   a lead source and Imaging, "Assign To *" Fahad, name "zz MUA E2E
   lead"; save. **Expected:** every list loads (products show no
   prices); the lead appears in the Marketing Lead list. —
3. [Simple] Open "zz MUA E2E lead" → add the comment "zz MUA E2E
   comment". **Expected:** the comment shows in the thread. —
4. [Simple] Open the bell. **Expected:** notifications open, as today. —
5. [Simple] Refresh the page. **Expected:** still signed in, own name
   shown. —
6. [Complex: Claude — requests the menu doesn't offer; hide check] With
   this sign-in, Claude asks the server for: "usg m/c" (aster medicity);
   the full hospital list with contacts; the user list; aster medicity's
   activities; the Pipeline Report. **Expected:** each refused,
   "<wording from P3>"; nothing about "usg m/c" comes back. —
7. [Complex: Claude — values the screen doesn't show] With this sign-in,
   Claude asks for the lists the lead form uses: hospital search
   "aster", products, lead sources, SBUs, people. **Expected:** each
   answers; the product list carries no price fields. —
8. [Complex: phone layout] At 390, 768 and 1280 px: New Marketing Lead
   pop-up with every list opened, the lead's comment thread, the bell.
   **Expected:** as today; nothing runs past the pop-up or card. —

## C — as Haroon Sidheeq (General Manager)

1. [Simple] User Directory. **Expected:** both Marketing Users still
   listed (D5). —
2. [Complex: cross-screen] Pipeline, "usg m/c" (aster medicity), aster
   medicity's Customer 360 and the Pipeline Report. **Expected:** all
   open as before; nothing refused for a General Manager. —
3. [Simple] Marketing Lead list → "zz MUA E2E lead" → Discard it, note
   "zz MUA E2E clean-up" (a note is required). **Expected:** status
   Discarded. The lead and its comment
   stay on Dev as test data. —
