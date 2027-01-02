# In-App Help Editor — Implementation Plan

**Status:** Approved 2026-10-22 (Basheer). Steps 1 and 2 built and on Dev,
28 Dec 2026 (`9272503`, `2e46fcd`, review fixes `6341b4b`, bullets fix
`5c624d5`); D16 (`2e13600`, `0fb598b`) and D17 (`43de5ad`) built 29 Dec;
step 5, all 29 texts loaded on Dev (`dd85e16`, database 0079), 29 Dec;
the last 9 and two corrections loaded as database 0080 (`5514c23`), 29 Dec;
E2E on Dev complete, 43 of 43, 29 Dec. Not on UAT.
**Since 2027-01-01:** each question is saved on its own (database 0081,
`3b09d0e`), and Help Pages on Dev has the two tabs of step 3 of
`docs/How-Do-I-Page-Implementation-Plan.md` (`0f794c7`).
**Reviewed up to:** `5514c23`.
**Changed 2026-12-28 (Basheer):** new layout (D5), 19 of the 28 texts
loaded from the start (D9), and a trial on Dev before the other texts are
written (D13). Reaches UAT in its own move, once all the texts are loaded
(parent plan D15, Basheer, 2026-10-24).
**Plan review:** architect-reviewer, 2026-12-28, 5 findings and 6 small
ones, all checked in the code and corrected here with Basheer's yes; D14
and D15 decided by Basheer. In full: Progress-Archive 28 Dec.
**Traceability rows:** none (supports the UAT rollout; step 3b of
`docs/User-Manual-And-Help-Catchup-Implementation-Plan.md`).
**Design / discussion:** that plan's D1 change, 2026-10-22 (help moves out
of the app's code). Test plan: `docs/In-App-Help-Editor-Manual-E2E-Test-Plan.md`.
**Built by:** Build & Test. The help wording itself is written in Plan &
Chore (parent plan step 3a) and loaded at step 4 below.

## Decisions

- D1. **Who edits:** Admin and General Manager, from a new screen in the
  Administration menu. Every other role only reads help in the `?` panel —
  Basheer, 2026-10-22
- D2. **Formatting:** a heading per section, **bold** (for button names,
  as today) and bullet points — nothing more — Basheer, 2026-10-22.
  **Changed by `docs/How-Do-I-Page-Implementation-Plan.md` (on Dev,
  2027-01-01):** numbered steps are added (its D25)
- D3. **Record of changes:** every help save is recorded in the existing
  Audit Log (who changed which screen's help, and when) — Basheer,
  2026-10-22
- D4. **"If you're a Manager" box:** kept, as an optional second text box
  per screen; left empty, no box shows — Basheer, 2026-10-22
- D5. **Editor layout: one list page, and a separate Add/Edit page**
  (replaces the 2026-10-22 layout with the list on the left and the editor
  on the right) — Basheer, 2026-12-28
  - **List page:** every screen, one row each, grouped like the menu, by
    menu name, with the three record pages (Customer 360, Opportunity page,
    Project page) under their parent screen; then a "Pop-ups" group for the
    eight pop-ups of parent plan D14 and D16: Log Activity, Close Next
    Action, Why this change?, First activity, Edit Opportunity, New
    Stakeholder, New Customer, New Opportunity, each with its own `?` in
    its title bar. "Why this change?" has two rows (D14), so the group has
    nine. Help Pages itself is on the list too (D15).
  - **Buttons on a row:** help exists: **Edit**, then **Preview**. No help:
    **Add**, then the words "No help yet" to its right, where Preview would
    be. **Add** and **Edit** start at the same place on every row. No
    Preview button where there is no help.
  - **Preview on the list** opens the same `?` panel everyone gets, over
    the Help Pages list, with the saved help.
  - **Add/Edit page:** the help as a list of sections (a heading box and a
    text box each), with **Add section**, **Remove** and **Move up/down**,
    and the optional manager tip. **Preview** here opens the same panel with
    the unsaved changes. **Save** and **Cancel** both return to the list.
  - **Ready-made heading on Add:** the page opens with the title filled in
    ("Insights Dashboard — Help") and one section headed "What this page is
    for" ("What this screen is for" for a pop-up), as in the agreed texts.
    Its text box is empty. Both can be changed.
- D6. **How formatting is typed:** bold as `**+ Add**` (two stars each
  side), a bullet as a line starting with `- `. A help-box above the text
  boxes shows both. The app draws these itself (no new library); anything
  else shows as plain text, so no web code can be slipped into help —
  Basheer, 2026-10-22
- D7. **What the Audit Log records:** a new screen's help being written
  for the first time (Added), each later save (Changed); shown under a new
  table name "Help Page" in the Audit Log's table filter. Unlike most
  tables (where only changes and removals are logged), the first write is
  logged too, because writing help for a screen with none is the main
  thing Admin will do — Basheer, 2026-10-22
- D8. **No delete:** a screen's help can be edited but not removed, so the
  `?` button can't vanish from a screen by accident. Save is refused when
  every section is empty: "Help needs at least one section with a heading
  and some text." — Basheer, 2026-10-22. **Added 2026-12-28 (Basheer):**
  Save is also refused when a section has a heading but no text, or text
  but no heading, naming the section: "Section 2 needs both a heading and
  some text. Fill in the missing part, or remove the section."
  When no section is complete, the first message shows. The
  manager box gets a length limit like the other boxes. **Changed by
  `docs/How-Do-I-Page-Implementation-Plan.md` (on Dev, 2027-01-01):** a
  question can be hidden; still no delete (its D14); no limit on the number
  of sections (its D27).
- D9. **Starting text, loaded in two goes, both by database updates
  (migrations) so UAT gets them automatically with the move:** (a) with the
  new table, 19 texts from parent plan section 7: the 15 agreed (6 screens
  and 9 pop-up texts, D14), the Product Catalog and User Directory drafts, which
  replace today's help on those two screens, and the short My Work and
  Target & Coverage Planning texts that point to their videos (parent plan
  D24); (b) once the trial (D13) is
  over and all 28 texts are agreed (parent plan D22, D24, D25), a second update
  loads all 28 from section 7, plus D16's Admin catalog text (29 in all),
  and empties the Product Catalog manager box. The first load does not
  reach UAT without the second: on its own it shows the Admin instructions
  to every role (Basheer, 2026-12-29). After the UAT move, help changes are made only on
  the editor screen, never by a database update — Basheer, 2026-10-22;
  (a) changed from "today's 8 help pages" to the agreed texts plus the
  two drafts and two video pointers — Basheer, 2026-12-28
- D10. **When others see an edit:** the next time they open or reload the
  app, not instantly. The editor's own preview and `?` panel update at
  once — Basheer, 2026-10-22. **Changes with
  `docs/How-Do-I-Page-Implementation-Plan.md` (not built):** the next
  time they open a `?` or the "How do I…?" page (its D22).
- D11. **Two people editing the same help at once:** the later save wins;
  both saves show in the Audit Log. No locking (two editors in Phase 1) —
  Basheer, 2026-10-22. **Added by the review fixes (`6341b4b`, 28 Dec
  2026):** help is re-read before Add, Edit and Save; if someone else has
  changed it, Save warns once, and pressing Save again replaces their
  version. The page is locked while saving, and a half-written draft is
  kept while the editor visits other screens. Still open: no time limit on
  these requests (Backlog, "Help Pages: Save can stay locked on a very
  weak connection"). **Changed by
  `docs/How-Do-I-Page-Implementation-Plan.md` (on Dev, 2027-01-01):** each
  question is saved on its own, with its own warning (its D15).
- D13. **Trial before the other texts are written:** once the screen is
  built, Basheer reads the 19 loaded texts behind `?` on Dev, on laptop and
  phone. Layout, length and wording are corrected first; only then are the
  other 9 texts written (parent plan section 7). Basheer corrects the
  wording himself on the Help Pages screen, after the E2E; Plan & Chore
  copies each corrected text into section 7 before the second load (D9b),
  which replaces what is on Dev — Basheer, 2026-12-28. (D12 is left unused: that number
  was given to the video-link idea, on hold.)
- D14. **"Why this change?" has two helps, one for each version of the
  pop-up:** after a stage or status change (Save on Edit Opportunity), and
  after a General Manager or Admin changes the products of a Won or Lost
  Opportunity (Save on its Products section). The app already knows which
  version it opened, and the `?` follows that. On the list: "Why this
  change? (stage or status)" and "Why this change? (products)" — Basheer,
  2026-12-28
- D15. **Help Pages is on its own list and gets its own help,** for the
  Admin and General Manager. The text is written with the others after the
  trial; until then its row shows "No help yet" — Basheer, 2026-12-28
- D16. (Changed by `docs/How-Do-I-Page-Implementation-Plan.md`, on
  Dev 2027-01-01: who sees help is set for each question; its D8 and D21.)
  **Product Catalog has two help texts:** one for everyone (finding a
  product, what is on its page, using it in an Opportunity) and one for
  Admin and General Manager (adding and editing products, prices and Cost,
  links, deactivating — today's manager box). Each has its own row on Help
  Pages. **The server sends help for anything only Admin and General
  Manager can open to those two roles alone,** so other staff neither see
  it nor receive it: the catalog's Admin text, User Directory, "Why this
  change?" (products), Territory Map, Audit Log, Rate Customers, Brand
  Target Tracking, Help Pages and Margin Report. Other screens' "If you're
  a Manager" boxes are unchanged. Admin and General Manager see both
  catalog parts in one `?` panel — Basheer, 2026-12-29. Build:
  (1) server sends that help to those two roles only (built);
  (2) Help Pages row (38 rows in all) and the joined `?` panel (built); (3) Basheer adds the Admin
  text on Dev and empties the Product Catalog manager box
- D17. **The `?` panel opens one heading at a time,** on every screen, pop-up
  and Preview. The first section is always open; every other heading, and
  "If you're a Manager", is closed until pressed, and several can be open
  together. Each closed or open row has a right or down arrow and is at least
  44px tall. Under the first section it says "Press a question to open it.",
  only where there is another heading to press (the manager row does not
  count). Preview leaves out wholly empty sections. On Product Catalog, all
  headings under "For Admin and GM" are closed. No change to the database,
  the editor or the saved texts — Basheer, 2026-12-29 (note from Plan &
  Chore 1). **One exception:** where a text has only one section and a
  manager part (My Work, Target & Coverage Planning), "If you're a Manager"
  is shown open, as a heading with nothing to press — Basheer, 2026-12-29.

## Figures and sources

- 8 screens with help today, 14 without, 22 help pages in all —
  `sales-os-app/src/utils/helpContent.tsx` keys and `DemoApp.tsx` nav
  lists, read 2026-10-22; matches parent plan section 6 (2026-10-15).
  Plus 6 pop-up forms = 28 (parent plan D14, Basheer, 2026-10-23); plus
  "Why this change?" and "First activity" = 30 (parent plan D16, Basheer,
  2026-10-25; titles at `CloseReminderModal.tsx:567`); plus Sales Loss
  Report and Margin Report = 32 (parent plan D17, Basheer, 2026-11-28;
  menu items in `DemoApp.tsx`, the Margin Report for Admin and GM only).
  **Cut to 24 on 2026-12-26 (parent plan D22): 11 agreed, 13 to write;**
  8 screens stay "No help yet".
  **Recounted 2026-12-28 (`DemoApp.tsx` nav lists):** 24 menu screens
  (Sales Execution 8, Reports 9, Administration 6, Marketing Leads) + 3
  record pages + 8 pop-ups = 35 rows on the list, not counting Help Pages
  itself. **With D14 and D15: 25 menu screens + 3 + 9 pop-up rows = 37.**
  After the first load (D9a) 19 have help and 18 don't; after the
  second (D9b) 28 have help and 9 don't: 7 of the 8 dropped by D22 (Target
  & Coverage Planning is back, parent plan D24), plus Training Videos and
  Customer with No Activity. Recount at build.
  **With D16 (2026-12-29): 38 rows; 29 have help and 9 don't after the
  second load.** **All 38 have help after the third load (database 0080,
  parent plan D26, 2026-12-29).**
  Pop-up
  titles "Log Activity", "Close Next Action", "New Opportunity", "New
  Customer" — `LogActivityModal.tsx:292`, `CloseReminderModal.tsx:567`,
  `QuickLeadModal.tsx:443`, `AddCustomerModal.tsx:215` (was
  `AddHospitalModal.tsx`); "Edit Opportunity" —
  `OpportunityDetailScreen.tsx:1927`; "New Stakeholder" —
  `Customer360Screen.tsx:1275`; "Why this change?" (products) —
  `CloseReminderModal.tsx:538`, read again 2026-12-28.
- 19 menu screens + 3 record pages — `DemoApp.tsx` `getNavSections`,
  `MARKETING_NAV_SECTIONS`, `helpViewId` (line 389 on 2026-12-28), read
  2026-10-22.
- Only one "If you're a Manager" tip today (Pipeline) —
  `helpContent.tsx:126`, read 2026-10-22.
- Admin and General Manager as the editing roles; the brand table's
  read-for-all, write-for-Admin/GM rules as the pattern —
  `docs/Physical-Schema.sql` (`brand_read`, `brand_insert`,
  `brand_update`), read 2026-10-22.
- Audit triggers log changes and removals, and inserts only on line
  tables — `docs/Physical-Schema.sql` `trg_audit_*`, read 2026-10-22.
- No Markdown library in the app — `sales-os-app/package.json`, checked
  2026-10-22.
- Dev at migration `0062`, no help table yet — Dev read-only query,
  2026-10-22 (scratchpad `help_e2e_users_out.txt`, session 307018f2).
- "Two editors in Phase 1": the active Admin and GM on Dev are Abdul
  Latheef P and Haroon Sidheeq — same Dev query, 2026-10-22.
- Estimate about 1.5–2 days — estimate, not counted (parent plan step 3b);
  about half a day to a day more for the pop-up `?` buttons (D5, parent
  D14) — estimate, not counted, 2026-10-23.
- Example button name `**+ Add**` — `helpContent.tsx` (Account
  Management help).

## 1. In plain terms

Today the `?` help is written inside the app's program code, so changing
a sentence needs a developer and a new release. After this work, the
help lives in the database:

- Admin and General Manager get a new **Help Pages** screen under
  Administration. It lists every screen in the menu, plus the Customer
  360, Opportunity and Project pages and eight pop-up forms (such as Log
  Activity and New Opportunity), and marks the ones with no help yet.
  Those eight pop-ups gain their own `?` button.
  They press **Add** or **Edit** on a screen's row, change its sections,
  press **Preview** to see it as others will, and save.
- Everyone else sees no change except better help: the `?` button looks
  and opens the same way. Once a screen has help, its `?` appears; a
  screen with no help has no `?`, as today.
- Every save shows in the Audit Log, with who changed which screen's help.
- The user manual (PDF) is not affected; it stays a separate document.

**Environments:** built, tested and tried out on Dev. The table and the 29
agreed texts reach UAT together, in their own move (the database updates
run there as part of it). From then on, UAT's help is the
copy that matters; at Production go-live it is copied across from UAT
(`docs/Deployment-Topology.md` to gain that line at step 6).

## 2. Build order

1. **Table, starting text, read and save (backend).** New help table
   with the Admin/GM-only save rule; database update (a) loads the 19
   texts of D9a;
   read endpoint for every signed-in user, Marketing Users included, save
   endpoint for Admin/GM (D1, D8); Audit Log trigger (D7); backend tests.
   Basheer runs the database update on Dev himself (command given at the
   time). *Checkpoint commit.* Nothing changes on screen yet: the `?`
   panel still reads the code file.
2. **`?` panel reads the table; editor screen (frontend).** The `?`
   button and panel read from the table (D10); the code file
   `helpContent.tsx` is removed; `?` added to the eight pop-ups; new **Help
   Pages** screen (D5, D6); "Help Page" added to the Audit Log filter (D7).
   tsc, lint, frontend tests. *Checkpoint commit.* On Dev, the 8 screens
   that have help, My Work, Target & Coverage Planning and the 8 pop-ups (9 texts)
   now show their new help. Nothing stops
   working between steps 1 and 2.
3. **Pre-E2E review and E2E** (`cabio-e2e-testing`): `/code-review`
   (high — new table, access rules, migration), then the test plan's
   sections A–E.
4. **Trial on Dev (D13).** Basheer reads the 19 texts on laptop and phone
   (test plan section F). Layout corrections: Build & Test. Wording
   corrections: Basheer, on the Help Pages screen; Plan & Chore copies them
   into parent plan section 7. Ends when Basheer
   says the format is right. *Commit of any fixes.*
5. **All 29 texts loaded.** Plan & Chore writes the other 9 texts in
   the agreed format; then database update (b) (D9b); Basheer runs it on
   Dev; test plan section G. *Commit.* Then database update (c), `0080`: the
   9 screens that had no help, with Basheer's two corrections (2026-12-29).
6. **UAT move** (parent plan step 5), in its own move: all three database
   updates run on UAT; post-commit checklist.

Steps 1–4 use texts already in section 7; step 5 waited for the other 9.

## 3. What could be affected

Code search 2026-10-22 for `HELP_CONTENT`, `helpContent` and `HelpDrawer`:

- (a) Screens that request it: the header `?` button and the help panel
  in `DemoApp.tsx` (lines 637 and 1091 on 2026-12-28), shown on every screen through
  `helpViewId`. Check before and after: `?` on Pipeline (has help, with
  the manager tip), Account Management Projects tab (shows the Project
  page help), Insights Dashboard (no help, no `?`).
- (a2) The eight pop-up forms of parent plan D14 (2026-10-23) and D16
  (2026-10-25), each gaining a `?` in its title bar: Log Activity
  (`LogActivityModal.tsx`, from the top bar, a hospital's page and an
  Opportunity's page), Close Next Action (`CloseReminderModal.tsx`, from
  Next Actions, an Opportunity's Next Actions tab and Log Activity), Why
  this change? (same file, after Save on a stage or status change in
  Edit Opportunity; and its products version, after Save on the Products
  section of a Won or Lost Opportunity, opened from
  `OpportunityDetailScreen.tsx:502`, D14), First activity (same file, after Create in New
  Opportunity), New Opportunity (`QuickLeadModal.tsx`, from **+ Lead**, a
  hospital's and a project's Opportunities tab, **Convert** on a
  marketing lead, and inside Close Next Action after "This visit produced a
  new Opportunity", `CloseReminderModal.tsx:807`), Edit Opportunity (`OpportunityDetailScreen.tsx`), New
  Stakeholder (`Customer360Screen.tsx`), New Customer
  (`AddCustomerModal.tsx`, from Account Management and inside New
  Opportunity). Check before and after: each opens, saves and cancels
  exactly as today; New Customer opened from inside New Opportunity
  (a pop-up on a pop-up) still shows its own `?`, and so does New
  Opportunity opened from inside Close Next Action.
- (b) Reports or links that open those screens with a filter: none — the
  help panel isn't opened by a link; it reads whichever screen is showing.
- (c) Other screens that reuse it: none besides the Audit Log, which gains
  one table name ("Help Page") and shows help text readably (section 6);
  its other filters are untouched. Check before and after: the Audit Log
  table filter list, and how a "Work hand-over" entry reads. The shared
  form frame `FormModal.tsx` gains an optional `?`; every other form that
  uses it must look and behave exactly as today.

## 4. Not in this plan (with reasons)

- **Joining the Reference Data screen**
  (`docs/Reference-Data-Management-Screen-Implementation-Plan.md`, draft):
  that screen edits short label lists (Hold Reasons, Lead Sources); help
  pages are long formatted text with sections, so they get their own
  screen.
- **Help per role** (different text for a rep and a manager): the manager
  tip (D4) covers what's needed, except on Product Catalog (D16).
- **Version history with "restore"**: the Audit Log keeps every earlier
  version (D3); restoring is done by copying the old text back.
- **Images or links in help**: D2; screenshots were rejected in the
  parent plan (D6) because they go stale.

## 5. Business rules and records to update

- Business-Rules: BR-ORG-05 "Reach" — add reading the help texts to what
  a Marketing User can use (in the build). No sales behaviour changes.
- `docs/Physical-Schema.sql` regenerated after each database update.
- Frontend Standards §9 or the screen list: new screen
  `HelpPagesScreen.tsx` (MUI from the start).
- `docs/Deployment-Topology.md`: one line at step 6 — help is copied from
  UAT to Production at go-live (D9).
- Parent plan: D7a already replaced by the "No help yet" list (D5).

## 6. Technical addendum

- **Table** `help_page` (name to confirm against Standards §3 at build):
  `id` uuid PK; `view_id` varchar(50) unique not null (matches
  `DemoApp.tsx` `view` / `helpViewId`); `title` varchar(100) not null;
  `sections` jsonb not null — `[{heading, body}]`, body in the D6 subset;
  `manager_note` text null (D4); audit fields mixin (`created_at`,
  `updated_at`, `created_by`, `updated_by`). Not SBU-scoped.
- **RLS:** mirror `brand`: `help_page_read` FOR SELECT USING (true);
  `help_page_insert` / `help_page_update` WITH CHECK
  `cabio_app_role_name() IN ('Admin','General Manager')`; no DELETE
  policy (D8).
- **Audit:** `trg_audit_help_page AFTER INSERT OR UPDATE OR DELETE` →
  `audit_log_row_change()` (D7). Check the Audit Log's save grouping
  (0059, `audit/repository.py`) shows a single-row insert as one "Added"
  save. Add `{ value: "help_page", label: "Help Page" }` to
  `AuditLogScreen.tsx` `TABLE_OPTIONS`. Add `help_page` to `_TABLE_SPECS`
  in `backend/app/domains/audit/repository.py` (label = `title`), or the
  entry shows "—" instead of the page's name, and to `AUDITED_TABLES` in
  `backend/tests/domains/audit/test_audit_log_service.py`. In
  `formatField` (`AuditLogScreen.tsx:125`) show `sections` as headings and
  text, as `work_handover` does; otherwise it prints as raw code.
- **Audit Log entries from loading:** load (a) puts the texts in before the
  trigger is created, so it leaves none. Load (b) leaves entries marked
  "Direct database access (no logged-in user)"; that is expected.
- **Migrations** (next free numbers; the newest file is `0077`,
  2026-12-28): (a) `00NN_help_page` — table, policies, the 15
  agreed entries, the `catalog` and `users` drafts, and the `myWork` and
  `targetPlanning` video pointers, all from parent plan
  section 7, and the trigger last; (b) `00NN_help_page_agreed_text` — upsert of all
  29 from section 7 (D9b, D16: `catalogAdmin` included, and `catalog`'s
  manager box set to empty). From section 7 take only the title, sections and
  manager box: leave out "Manual checked", "Sources" and "(Added …)" notes,
  and every bracketed note standing on its own (New Stakeholder has
  "(Removing NPS Score is proposed…)").
  Join wrapped lines, so a line break in the document isn't one in the
  app, but keep blank lines between paragraphs and each bullet on its own
  line. A manager box marked "(General Manager and Admin)" (Product
  Catalog) starts its text with "General Manager and Admin:", because the
  panel's own heading, "If you're a Manager", would lose that. Direct Supabase logins get no
  rights on the new table (`0076` default); check it, and that `cabio_app`
  has them.
- **Backend:** small domain (`help`, or inside `reference` — Standards §2
  Domain Boundaries decides), with its own router. `GET /api/v1/help-pages` (all signed-in
  roles; returns every row, small); `PUT /api/v1/help-pages/{view_id}`
  (Admin/GM, service-layer role check as `AuditLogService._require_admin`
  plus RLS; upsert; D8 validation, half-filled sections included; title
  ≤100, heading ≤100, body ≤2000, manager box ≤2000
  characters, ≤20 sections (12 until 2026-12-29, when two agreed texts had 14; Basheer; limit removed 2027-01-01) — limits to confirm at build against the
  longest agreed text, so every loaded text can be saved again).
  Marketing Users must be able to read it (BR-ORG-05): in `main.py`
  register the router without `closed`, and add its path to
  `OPEN_PREFIXES` in `test_marketing_user_server_check.py`; the role check
  still refuses their save.
- **Frontend:** `useQuery(['helpPages'])` loaded once after sign-in
  (D10); `DemoApp.tsx` shows `?` when `helpPages[helpViewId]` exists;
  `HelpDrawer.tsx` takes the row and renders the D6 subset with a small
  formatter (React elements only, no `dangerouslySetInnerHTML`).
  `HelpPagesScreen.tsx` under Administration (`getNavSections` admin
  list), `useMutation` + invalidate `['helpPages']`. The screen list for
  "No help yet" comes from the nav lists (exported constant) plus
  `customer360`, `opportunityDetail`, `projectDetail`, plus the nine
  pop-up keys (D5, D14; e.g. `popup_logActivity` — names to settle at build,
  ≤50 chars for `view_id`). Pop-up `?`: built once in the shared
  `components/FormModal.tsx`, as an optional help-key setting the eight
  forms pass; forms that don't pass it are unchanged. The button is
  `type="button"`, so it never submits the form. `HelpDrawer` is drawn
  outside the `<form>`, above the pop-up (MUI drawer 1200, dialog 1300), and
  the pop-up's focus hold (`disableEnforceFocus`) is released while help is
  open. `CloseReminderModal` has four modes, each with its own key: plain
  close, `stageChange`, `firstActivity` (`CloseReminderModal.tsx:567`) and
  `productChange` (`:533–559`) (parent plan D16 and D25). Delete
  `utils/helpContent.tsx`.
- **Tests:** backend — read as Sales Staff; save as Admin and as GM;
  refused as Area Manager, Sales Staff and Marketing User (service and
  RLS); empty-sections refusal; upsert creates then updates; audit row
  written for insert and update; half-filled section and over-long manager
  box refused; Audit Log label is the help page's title;
  `test_persistence.py` counts. Frontend —
  formatter (bold, bullets, plain text for anything else, no HTML
  passes through); every nav id, Help Pages included, is in the editor's
  screen list; `FormModal` shows `?` only when given a help key, and
  pressing it doesn't submit; each `CloseReminderModal` mode opens its own
  help; Audit Log shows `sections` as text.
