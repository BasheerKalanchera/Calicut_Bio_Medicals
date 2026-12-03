<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Marketing User Access — Manual E2E Test Plan

**Covers:** `docs/Marketing-User-Access-Implementation-Plan.md`, steps 1–3
(D1–D6), one run after the build. Written 2026-11-30, ahead of the build.
**Built:** `f6cd622`, `89f3a44`, `4109f11`, review fix `f9b7329`; merged to
`main` 3 Dec (`e1d49d7`).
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
  Pass, 3 Dec (Basheer: servers started after the merge; not checked by Claude).
- P2. [Simple] Claude re-runs the read-only Dev check: still no record
  naming a Marketing User; "usg m/c" (aster medicity) still Basheer K's,
  at Demo, splits 80/20; "Call Mr Ajman…" still open. —
  Pass, 3 Dec (Dev, admin connection, read-only, rolled back): 2 Marketing
  Users, both active; owner, referrer, Fast-Track approver, split, next
  action (any or open) and project owner naming one: 0 each; 14 marketing
  leads (5 Converted, 7 Discarded, 2 New); "usg m/c" (aster medicity)
  owner Basheer K, Demo, splits Basheer K 80 % and Fazal 20 %, no referral;
  "Call Mr Ajman for the budget decision" (due 18 Oct) still open. One
  difference from the 30 Nov wording: a second, completed next action with
  the same text exists (due 24 Oct); the open one is the 18 Oct one.
- P3. [Simple] Claude fills in the refusal wording for A9–A13 and B6
  from the built code. Dev app open; Basheer signed in as Basheer K. —
  Wording filled in 3 Dec from the code (`user_rules.py:18`,
  `dependencies.py:42`, `opportunity/service.py:1223`); the "Dev app open,
  signed in as Basheer K" half is Basheer's.

## A — as Basheer K (SBU Manager, Imaging)

1. [Simple] Pipeline → New Opportunity. Open the "Owner *" list.
   **Expected:** no "Marketing Test User", no "Marketing User"; Fahad is
   there. Close without saving. — Pass, 3 Dec (Claude, at Basheer's
   request, in the test tab signed in as Basheer K; header "+ LEAD" opens
   the "New Opportunity" pop-up): "Owner *" offered Shruthi, Fahad,
   Rudrappa, Fazal, Basheer K — neither Marketing User; Fahad listed. List
   closed, nothing saved.
2. [Simple] Same pop-up: Lead Source "Referral", leave "External referrer
   (not Cabio staff)" unticked, open "Referred By". **Expected:** "Select
   colleague" list without either Marketing User. Then tick "External
   referrer": a free-text "Referred By" box appears (D3's way of
   recording a marketing referral). Close without saving. — Pass, 3 Dec
   (Claude): "Referred By" colleague list showed Shruthi, Fahad, Nishad K
   V, Arun Adarsh, Rudrappa, Fazal, Vivek, Basheer K, Haroon Sidheeq,
   Abdul Latheef P (10 names, neither Marketing User); ticking "External
   referrer" showed the free-text "Referred By" box. Nothing saved.
3. [Simple] Same pop-up: tick "Fast-Track this Opportunity", open
   "Approved By". **Expected:** neither Marketing User listed. Close
   without saving. — Pass, 3 Dec (Claude): "Approved By" offered only "No
   override" and "Haroon Sidheeq (General Manager)". No owner was chosen
   in that pop-up, so the list is checked again with an owner in A4.
   Nothing saved.
4. [Complex: three lists in one pop-up] Open "usg m/c" (aster medicity)
   → Edit. Open "Owner", then "Referred By" (Lead Source Referral,
   colleague), then "Approved By" (Fast-Track ticked). **Expected:**
   neither Marketing User in any of the three. Cancel without saving. —
   Pass, 3 Dec (Claude): "Owner" Shruthi, Fahad, Rudrappa, Fazal, Basheer
   K; "Referred By" the same 10 names as A2; "Approved By" "No override"
   and "Haroon Sidheeq (General Manager)" (owner Basheer K). Cancelled;
   Lead Source still COVERAGE_PLAN.
5. [Simple] "usg m/c" (aster medicity) → Splits tab → edit → "Add
   Contributor" → "Select user". **Expected:** neither Marketing User;
   Fahad listed. Cancel without saving. — Pass, 3 Dec (Claude): "Select
   user" offered Shruthi, Fahad, Rudrappa (Fazal and Basheer K already on
   the split). Cancelled; splits still Fazal 20 %, Basheer K 80 %.
6. [Simple] Opportunity Pipeline → header "+ LOG" (not from inside
   "usg m/c", whose Log pop-up refuses while it has an open next action)
   → "NEXT ACTION" tab → "Assign Next Action To". **Expected:** neither
   Marketing User; Fahad listed. Close without saving. — Pass, 3 Dec
   (Claude; step reworded the same day, Basheer approved): the list
   offered Me (default), Shruthi, Fahad, Nishad K V, Arun Adarsh,
   Rudrappa, Fazal, Vivek, Basheer K, Haroon Sidheeq, Abdul Latheef P;
   neither Marketing User. Cancelled, nothing saved. The first wording
   ("usg m/c" → Log Activity) could not be run: the pop-up shows "Close it,
   saying what happened, instead of logging a new activity" and no assign
   field.
7. [Simple] My Work → Next actions → "Call Mr Ajman for the budget
   decision" ("usg m/c", aster medicity) → close it → "Assign To".
   **Expected:** neither Marketing User. Close without saving. — Pass,
   3 Dec (Basheer, by the steps as written, no rewording). Claude also saw
   the same pop-up from "usg m/c" → "+ LOG" → "Close Next Action" →
   "Follow-up" tab: "Assign To" offered Me (default) and the same 10
   colleagues as A6, neither Marketing User.
8. [Complex: two screens] Customer 360 for aster medicity → new project
   → "Owner *"; then Project Directory → new project → "Owner *".
   **Expected:** neither Marketing User in either. Cancel both. — Pass,
   3 Dec (Claude): both "Owner *" lists offered Shruthi, Fahad, Rudrappa,
   Fazal, Basheer K. Both cancelled, nothing saved.
9. [Complex: Claude — a save the screen no longer allows] Claude asks
   the server to make Marketing Test User the owner of "usg m/c" (aster
   medicity). **Expected:** refused, "A Marketing User can't be the owner
   of an Opportunity."; reopening the
   Opportunity still shows owner Basheer K. — Pass, 3 Dec (Claude, from the
   test tab with Basheer K's sign-in, `PATCH /api/v1/opportunities/{id}`
   with only `owner_id` = Marketing Test User): HTTP 422, message "A
   Marketing User can't be the owner of an Opportunity."; a read-back of the
   same Opportunity from the server still gave owner Basheer K. (A first
   send returned nothing readable, because of a script mistake of mine; the
   owner was checked unchanged before the second send.) The in-app view is
   checked once after A13.
10. [Complex: Claude — a save the screen no longer allows] Add Marketing
    Test User as a split partner on "usg m/c" (aster medicity).
    **Expected:** refused, "A Marketing User can't be a revenue split
    partner."; Splits tab still Basheer K 80 %, Fazal 20 %. — Pass, 3 Dec
    (Claude, from the test tab with Basheer K's sign-in, `PUT
    /api/v1/opportunities/{id}/splits` with Basheer K 60, Fazal 20,
    Marketing Test User 20, which sums to 100): HTTP 422, message "A
    Marketing User can't be a revenue split partner."; the splits read from
    the server before and after were the same, Fazal 20.00 and Basheer K
    80.00. The in-app Splits tab is checked once after A13.
11. [Complex: Claude — a save the screen no longer allows] Log a call on
    "New USG opportunity" (Aster MIMS Calicut) with the next action for
    Marketing Test User. (Not "usg m/c": Basheer K has an open next action
    there, so the server would refuse first with the "close it" message, not
    the Marketing one. Changed 3 Dec, Basheer approved.) **Expected:**
    refused, "A Marketing User can't be the person a next action is for.";
    no new activity in that Opportunity's Activity tab. — Pass, 3 Dec
    (Claude, from the test tab with Basheer K's sign-in, `POST
    /api/v1/activities`: type CALL, next action "zz E2E A11 next action" due
    10 Dec, next-action person Marketing Test User): HTTP 422, message "A
    Marketing User can't be the person a next action is for."; the
    Opportunity's activities read from the server were 0 before and 0 after.
    The in-app Activity tab is checked once after A13.
12. [Complex: Claude — a save the screen no longer allows] Set Marketing
    Test User as "Referred By" colleague on "usg m/c" (aster medicity).
    **Expected:** refused, "A Marketing User can't be the colleague who
    referred an Opportunity."; "Referred By" unchanged (empty). — Pass,
    3 Dec (Claude, from the test tab with Basheer K's sign-in, `PATCH
    /api/v1/opportunities/{id}` with only `referred_by_user_id` = Marketing
    Test User): HTTP 422, message "A Marketing User can't be the colleague
    who referred an Opportunity."; the referrer and referral note read from
    the server were empty before and after. The in-app view is checked once
    after A13.
13. [Complex: Claude — a save the screen no longer allows] Set Marketing
    Test User as the Fast-Track "Approved By" on "usg m/c" (aster
    medicity). **Expected:** refused, "Gate override approver must be the
    opportunity owner's immediate manager, or a General Manager." (the
    existing approver rule, BR-OP-14; the code has no Marketing-specific
    message for the approver, D4 relies on this rule); the Opportunity is
    unchanged. — Pass, 3 Dec (Claude, from the test tab with Basheer K's
    sign-in, `PATCH /api/v1/opportunities/{id}` with
    `gate_override_approver_id` = Marketing Test User, plus a reason ("Other
    — see notes") and note, which the server requires with any approver):
    HTTP 403, message "Gate override approver must be the opportunity
    owner's immediate manager, or a General Manager."; the approver, reason
    and note read from the server were empty before and after. A first send
    without a reason was refused earlier (HTTP 422, "Gate override reason is
    required whenever an approver is set."), so it did not test this rule
    and is not counted. In-app view of "usg m/c" (aster medicity), 3 Dec,
    Claude, as Basheer K, read-only, after A9–A13: Overview shows owner
    Basheer K and Referred By empty; Splits tab shows Fazal 20 % and
    Basheer K 80 % (no Marketing User); the Edit pop-up shows Fast-Track
    unticked (so no approver), then cancelled, nothing saved. Matches the
    server read-backs.
14. [Complex: phone layout] At 390, 768 and 1280 px: New Opportunity
    pop-up (Referral and Fast-Track sections opened), the Edit pop-up,
    Splits tab edit, Log Activity, Close Next Action, and both project
    pop-ups — each people list opened. **Expected:** as before the
    change, only shorter lists; nothing runs past the pop-up. — Pass, 3 Dec
    (Claude, measured in a page frame 390, 768 and 1280 px wide, same
    sign-in Basheer K; every pop-up cancelled, nothing saved): at all three
    widths, for New Opportunity (Referral and Fast-Track opened), Edit
    (Referral and Fast-Track opened), Splits tab edit, Log Activity (both
    tabs), Close Next Action (Follow-up tab) and both New Project pop-ups,
    no pop-up or list ran past the screen edge, no pop-up scrolled
    sideways, no option was clipped, and neither Marketing User appeared in
    any list. List sizes were the same at every width: Referred By 11
    (10 colleagues), Owner 6 (5 people), Approved By 2, Logged For / Assign
    To 11, Project Owner 6. Not checked by eye: how it looks, only the
    measurements. The splits edit sits in the page, not a pop-up, so
    there the page width was measured (no sideways scroll; the tab strip
    scrolls sideways as it always did).

## B — as Marketing Test User

1. [Simple] Sign in. **Expected:** the menu shows only the Marketing
   screens, as today. — Pass, 3 Dec (Claude, in its own browser tab,
   Basheer signed in there: menu lists only "Marketing" → "Marketing
   Leads"; header shows "Marketing User").
2. [Complex: Basheer clicks, Claude watches — a save to Dev] New
   Marketing Lead: search the hospital "aster medicity", pick a product,
   a lead source and Imaging, "Assign To *" Fahad, name "zz MUA E2E
   lead"; save. **Expected:** every list loads (products show no
   prices); the lead appears in the Marketing Lead list. — Pass, 3 Dec
   (Claude clicked, at Basheer's instruction, not Basheer as planned; Dev:
   hospital aster medicity, Imaging, INDIAMART, SonoScape S11plus USG
   Machine, Fahad; product list showed names only, no prices; lead
   #EA68C0 on top of the list, NEW. The form has no "name" field: the
   text "zz MUA E2E lead" went in the Note box and is how the lead shows.)
3. [Simple] Open "zz MUA E2E lead" → add the comment "zz MUA E2E
   comment". **Expected:** the comment shows in the thread. — Pass,
   3 Dec (Claude; thread showed "zz MUA E2E comment" by Marketing User;
   it took a moment to appear after Post).
4. [Simple] Open the bell. **Expected:** notifications open, as today. —
   Pass, 3 Dec, plan wording wrong (Claude): there is no bell for a
   Marketing User; the code hides it on purpose (`DemoApp.tsx:622`, since
   2 Sept, `4b24eb5`), so "as today" = no bell. Expected text to be
   corrected.
5. [Simple] Refresh the page. **Expected:** still signed in, own name
   shown. — Pass, 3 Dec (Claude; "Marketing User" still shown, list
   reloaded, new lead shows "Comments 1").
6. [Complex: Claude — requests the menu doesn't offer; hide check] With
   this sign-in, Claude asks the server for: "usg m/c" (aster medicity);
   the full hospital list with contacts; the user list; aster medicity's
   activities; the Pipeline Report. **Expected:** each refused, "A
   Marketing User can only use Marketing Leads."; nothing about "usg m/c"
   comes back. — Pass, 3 Dec, with a plan defect (Claude, Dev, Marketing
   Test User's own sign-in, read-only GETs from the test tab; ids from a
   read-only Dev query as General Manager, rolled back). Refused 403 with
   the exact message, none containing "usg m/c": the "usg m/c" opportunity
   (by id), the aster medicity hospital record and its workspace, its
   activities, `/reporting/pipeline-summary` (first try used `/reports/…`,
   a 404, wrong path), `/users/{id}/blast-radius`. Defect: the plan's "full
   hospital list" and "user list" are NOT refused, by design — the form
   needs them (`dependencies.py:48`, path-only check). `/accounts` returns
   all 39 hospitals with `page_size=100` (no contacts; business-potential
   notes empty for all 39) and `/users?scope=all&include_inactive=true`
   returns all 17 users with role, zone and manager. Basheer decided 3 Dec:
   accepted as it is (plan D9; Backlog entry "Marketing User: narrow the
   hospital and user lists").
7. [Complex: Claude — values the screen doesn't show] With this sign-in,
   Claude asks for the lists the lead form uses: hospital search
   "aster", products, lead sources, SBUs, people. **Expected:** each
   answers; the product list carries no price fields. — Pass, 3 Dec
   (Claude, same method): all 200 — hospitals "aster" 10, products 50,
   lead sources 13, SBUs 2, users 1 (default scope). Products carry a
   `prices` field but it is null on all 50, so no price values; the field
   itself is still there (plan wording "no price fields" is stricter than
   the code).
8. [Complex: phone layout] At 390, 768 and 1280 px: New Marketing Lead
   pop-up with every list opened, the lead's comment thread, the bell.
   **Expected:** as today; nothing runs past the pop-up or card. — Pass,
   3 Dec (Basheer, by eye; no bell for this role, see B4).

## C — as Haroon Sidheeq (General Manager)

1. [Simple] User Directory. **Expected:** both Marketing Users still
   listed (D5). — Pass, 3 Dec (Claude, Basheer signed in as Haroon in
   Claude's tab: "Marketing Test User" and "Marketing User" both listed,
   each "reports to Abdul Latheef P").
2. [Complex: cross-screen] Pipeline, "usg m/c" (aster medicity), aster
   medicity's Customer 360 and the Pipeline Report. **Expected:** all
   open as before; nothing refused for a General Manager. — Pass, 3 Dec
   (Claude, in Haroon's sign-in: Opportunity Pipeline list loaded; "usg m/c"
   (aster medicity) detail opened, Demo, Active, ₹5.0 L; aster medicity
   Customer 360 opened with 2 stakeholders, 2 projects, 7 Opportunities and
   its Activity tab (38 entries); Pipeline Report opened, ₹581.5 L, 57 active
   Opportunities; no "not allowed" message anywhere).
3. [Simple] Marketing Lead list → "zz MUA E2E lead" → Discard it, note
   "zz MUA E2E clean-up" (a note is required). **Expected:** status
   Discarded. The lead and its comment
   stay on Dev as test data. — Pass, 3 Dec (Claude clicked, after Basheer's
   "yes": lead #EA68C0 now "DISCARDED 3 Dec, 12:06 pm", reason "zz MUA E2E
   clean-up", discarded by Haroon Sidheeq; its comment still shown).
