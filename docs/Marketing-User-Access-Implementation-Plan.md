# Marketing User Access — Implementation Plan

**Status:** Approved 2026-11-30 (Basheer; D1–D8). Built 2026-12-02 on the
Build branch, merged to `main` 2026-12-03 (`e1d49d7`). Manual E2E passed
on Dev 2026-12-03, 25 of 25 steps (Build & Test). Rule: Business-Rules
BR-ORG-05.
**On UAT 2026-12-20** (`676c2b0`, `docs/UAT-Promotion-2026-12-20-Plan.md`).
**Traceability rows:** none — beyond the signed scope (internal access
clean-up; signed rows 12.1/12.2 are already Done).
**Design / discussion:** Backlog "Marketing User sees only the Marketing
module — code fix sweep, needs planning" (Basheer, 6 Nov 2026); Plan &
Chore session, 30 Nov 2026.

## Decisions

- D1. Fuller version: the screens stop offering Marketing Users as people
  on sales records, **and** the server enforces it, **and** a Marketing
  User can reach only Marketing data whatever they click or call —
  Basheer, 2026-11-30.
- D2. The server refuses a Marketing User as an Opportunity owner, a
  split partner, or the person a next action is for — Basheer, 2026-11-30.
- D3. "Colleague who referred it" on an Opportunity does not offer
  Marketing Users. They are not part of the sales team; their referral is
  written in as an outside recommendation (the existing free-text
  referral note) — Basheer, 2026-11-30.
- D4. The approver for skipping a checkpoint does not offer Marketing
  Users — Basheer, 2026-11-30.
- D5. The User Directory keeps showing Marketing Users (Admin and GM
  manage their accounts there) — Basheer, 2026-11-30.
- D6. The "reach only Marketing data" rule is a check in the server, on
  each group of server addresses, not new database access rules. A
  Marketing User may use: the Marketing Lead screens and comments, their
  own sign-in and profile, their bell notifications, and the lists the
  New Marketing Lead form reads (hospital search, products without
  prices, lead sources, SBUs, and the people a lead can go to). Every
  other address answers "not allowed" — Basheer, 2026-11-30. Heavier alternative,
  not recommended: database access rules on hospitals, contacts, users
  and activities (several migrations and a check of what every role sees,
  for the same result, because no Marketing User signs in to the
  database directly).
- D7. Before the build, a read-only check on Dev, and on UAT with
  Basheer's go-ahead, for records that already name a Marketing User as
  owner, split partner or next-action person. Any found are shown to
  Basheer before anything else; nothing is changed without his yes —
  Basheer, 2026-11-30.
- D8. Built and tested on Dev; reaches UAT with the next normal move from
  Dev to UAT — Basheer, 2026-11-30.
- D9. The lists the New Marketing Lead form reads (D6) are allowed by
  address only, so a Marketing User can read them in full, not just what
  the pop-up shows: all hospitals (name, zone, customer type, payer
  behaviour, business potential; no contacts, notes empty) and all users
  (including inactive, with role, zone and manager). Accepted as it is;
  narrowing them to what the pop-up shows is parked in the Backlog
  ("Marketing User: narrow the hospital and user lists") — Basheer,
  2026-12-03, found in the E2E (B6).

## Figures and sources

- 8 people-pickers still list Marketing Users: Opportunity owner (Quick
  Lead pop-up, Opportunity Edit pop-up), Splits tab, project owner
  (Customer 360, Project Directory), next-action person (Log Activity,
  Close Next Action), plus the referral and approver pickers on Quick
  Lead and Opportunity Edit — code read 30 Nov (section 6).
- 5 report filters already leave them out since 6 Nov — Backlog entry and
  `masterData.ts:72-77`, read 30 Nov.
- A Marketing User's menu already shows only Marketing screens —
  `DemoApp.tsx:438`, read 30 Nov.
- Database access rules mention "Marketing User" only for creating a
  marketing lead; hospitals, contacts and the user list have no access
  rules; hospital-level activities (no Opportunity) are readable by
  every signed-in user — `docs/Physical-Schema.sql`, read 30 Nov.
- Opportunities: a Marketing User sees only those they own, share a split
  on, or have a next action on — `opportunity_tier_visibility`,
  `docs/Physical-Schema.sql`, read 30 Nov. So the picker gap is also the
  way a Marketing User could end up seeing an Opportunity.
- 21 groups of server addresses — `backend/app/main.py:152-172`, read
  30 Nov.

## 1. In plain terms

Marketing staff enter IndiaMART and other marketing leads; they are not
part of the sales team. Today their menu already shows only the Marketing
screens, but two gaps remain.

First, sales screens still offer them as people: someone can make a
marketing staff member the owner of an Opportunity, add them to a revenue
split, or give them a next action. After this change those lists leave
them out, and the server refuses such a save even if someone gets round
the screen. A referral from marketing staff is written in as an outside
recommendation.

Second, the menu is the only thing that keeps them out of sales data. The
server would still hand a marketing staff member's sign-in the full
hospital list with contacts, the user list and hospital-level visit notes
if asked directly. After this change the server answers only the Marketing
requests and the few lists the New Marketing Lead form needs; everything
else is refused.

Nothing changes for any other role. Built on Dev; reaches UAT with the
next normal move.

### On a phone

No screen changes beyond shorter people lists.

## 2. Build order

0. Read-only check on Dev (and UAT, with Basheer's go-ahead) for records
   naming a Marketing User (D7). Shown to Basheer first.
   Built: done 2 Dec. Dev none; UAT one Oximag referral, left as it is
   (Basheer).
1. Server: refuse a Marketing User as owner, split partner, next-action
   person, referring colleague and override approver (D2–D4). Tests.
   Checkpoint commit. Nothing stops working on Dev.
   Built: `f6cd622` (also refuses a Marketing User as project owner; the
   approver was already limited to Area Manager or General Manager).
2. Server: the "Marketing data only" check (D6), with tests that a
   Marketing User gets "not allowed" on every other group and still
   works on the allowed ones. Checkpoint commit. Nothing stops working
   for other roles; the screens a Marketing User can't open already are
   not on their menu.
   Built: `89f3a44` (the product detail page is now refused for them too).
3. Screens: the 8 pickers plus the referral and approver pickers switch
   to the list without Marketing Users. Checkpoint commit.
   Built: `4109f11`; the sign-in Activity Type load is skipped for a
   Marketing User.
4. Pre-E2E review and manual E2E: `docs/Marketing-User-Access-Manual-E2E-Test-Plan.md` (written 30 Nov, before the build; 25 steps plus 3 pre-flight checks).
   Built: review done 2 Dec (no bugs, 6 nits); its one fix is `f9b7329`
   (Edit Opportunity keeps showing a saved Marketing User owner or
   referrer). E2E run 3 Dec on Dev: 25 of 25 Pass; findings and the D9
   decision are in Progress-Archive 3 Dec.

## 3. What could be affected

- (a) Screens that ask for the user list: the 10 pickers above, the 5
  report filters (already filtered), User Directory (keeps everyone),
  the two Marketing Lead pop-ups (already filtered).
- (b) Reports that open those screens with a filter: none — the pickers
  are on forms, not on report links.
- (c) Saves that check the person: Opportunity create and edit, splits,
  next-action create and close, gate override, project owner.
- Marketing User's own screens: Marketing Lead entry list, New Marketing
  Lead form (hospital search, product list, lead sources, SBUs, people),
  comment thread, bell. Each gets a before-and-after check with the test
  Marketing User.

## 4. Not in this plan (with reasons)

- Database access rules for Marketing Users (D6): the server check gives
  the same result with less risk.
- Target vs Actuals people list: its own Backlog entry (25 Oct).
- Who may close another person's next action: its own Deferred Backlog
  item.

## 5. Business rules and records to update

- Business-Rules: a rule that a Marketing User can't be owner, split
  partner, next-action person, referring colleague or approver, and
  reaches only Marketing data.
- Backlog entry "Marketing User sees only the Marketing module" points to
  this plan; closed when it is Done.

## 6. Technical addendum

- Pickers on `listUsers`: `QuickLeadModal.tsx:208`, `:254`;
  `OpportunityDetailScreen.tsx:591` (sbu), `:1403`, `:1420`;
  `Customer360Screen.tsx:793`; `ProjectDirectoryScreen.tsx:319`;
  `LogActivityModal.tsx:121` and `CloseReminderModal.tsx:246` ("all").
  Filter: `listRepUsers`, `masterData.ts:72-77`. Lines read 30 Nov;
  re-check at build.
- Referral: `opportunity.referred_by_user_id` or `referred_by_note`, never
  both (`ck_opportunity_referral_not_both`,
  `backend/app/domains/opportunity/models.py:33`).
- `/users` scopes: `organization/repository.py:83-116`, no role filter
  today.
- Server check: a shared dependency added to every router in
  `main.py:152-172` except health, auth, marketing_leads and
  notification; master_data, account and product allow only the
  read-only list calls the lead form uses. Exact allowed calls listed at
  build.
- Lead form reads: `MarketingLeadCreateModal.tsx:5-8` (`listAccounts`,
  `listProducts`, `listLeadSources`, `listSbus`, `listUsers("all")`).
