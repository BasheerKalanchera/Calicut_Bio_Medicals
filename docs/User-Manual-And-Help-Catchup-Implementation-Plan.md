# User Manual and In-App Help Catch-up — Implementation Plan

**Status:** Approved 2026-10-01 (Basheer). Steps 1–2 done 2026-10-15;
manual approved by Basheer and pushed 2026-12-26 (`97d2f36`). Step 3 (in-app help) follows that
review and also covers the Annual Target Planning Part 1 screens. It
reaches UAT a day or two after the full UAT move, not with it (D15,
Basheer, 2026-10-24; was "with the single full UAT move", 2026-10-21).
**From 2026-12-06 the manual is updated as the last step of every UAT
move and describes UAT only (D18–D21).** (The explainer videos were
taken out of this on 2026-12-11: Explainer Videos plan D21.) (Plan vs Actuals Tracking's screens, which step 3 waited for,
passed E2E 2026-10-13.) **Reshaped 2026-10-22 (Basheer):** help text
moves from the app's code into a database table with an Admin/GM editor
(D1 changed, D7a replaced, D9–D13). Help wording is written screen by
screen in Plan & Chore, alongside the manual review (step 3a); Build &
Test builds the table and editor in parallel (step 3b).
**Traceability rows:** none (supports the UAT rollout; Backlog "Bring the
user manual and in-app `?` help up to date").
**Design / discussion:** this plan. Original manual and help: Progress-Archive
2026-08, entry for `3cfa132` (2026-08-01).

## Decisions

- D1. Approach: rewrite the manual and the help text by hand, and add a
  guard that stops them drifting again (D7) — Basheer, 2026-10-01.
  **Changed 2026-10-22:** the help text no longer lives in the app's
  code; it lives in a database table that Admin and General Manager can
  edit from a screen (D9–D13), so a wording fix needs no developer and
  no release. The manual stays a separate document. The "one shared
  source" option in section 3 is still not chosen — Basheer, 2026-10-22
- D2. The manual and help describe what UAT will have **after the
  hospital-wise Part 1+2 move** (including Target & Coverage Planning,
  Rate Hospitals and plan-versus-actual). Written now from Dev, published
  with that move — Basheer, 2026-10-01
- D3. The manual is organised **by role first** ("How do I…" for Sales
  Rep, Area Manager, Admin/GM, Marketing User), followed by a short
  reference section per screen — Basheer, 2026-10-01
- D4. **Every menu screen gets a `?` help page**: refresh the 8 that exist,
  write the 14 that are missing (list in section 5) — Basheer, 2026-10-01
- D5. The manual reaches the team as a **PDF sent with each UAT move**
  (same style as the data-quality reports); the in-app `?` stays the
  everyday help — Basheer, 2026-10-01
- D6. **No screenshots** — they go stale with every screen change; button
  names in bold instead — Basheer, 2026-10-01
- D7. Keeping it current: (a) a frontend test that fails when a menu screen
  has no help page; (b) CLAUDE.md "Post-commit checklist" gains a line:
  a feature that changes a screen updates that screen's help text and
  manual section in the same feature commit — Basheer, 2026-10-01.
  **(a) replaced 2026-10-22:** a test can't check a database, so the
  help editor screen lists every menu screen and marks the ones with no
  help yet (help editor plan D5). (b) stands; "updates the help text" now means updating
  the help table's starting content (step 3b) — Basheer, 2026-10-22
- D8. Basheer reviews the manual text before the PDF goes out; Haroon
  receives it with the UAT move — Basheer, 2026-10-01
- D9–D12. The help editor's decisions (who edits, formatting, Audit Log,
  manager box) — Basheer, 2026-10-22; recorded as D1–D4 in
  `docs/In-App-Help-Editor-Implementation-Plan.md`
- D13. **Order of work:** the 22 help texts are written in Plan & Chore
  now, screen by screen with the manual review (step 3a), while Build &
  Test builds the table and editor (step 3b); the agreed text is then
  loaded into the table as starting content, so neither waits for the
  other — Basheer, 2026-10-22. **Count widened to 28 by D14, 30 by
  D16, 32 by D17; cut to 24 by D22.**
- D14. **Help for the six most-used pop-up forms**, each with its own `?`:
  Log Activity, Close Next Action, Edit Opportunity, New Stakeholder,
  New Customer (the add-hospital form) and New Opportunity. Chosen from
  the UAT usage analysis of 4–10 Oct (Progress-Archive-2026-10, 11 Oct
  entry: hospital search → hospital page → log a visit, finish a next
  action, open and edit an Opportunity, add a contact, add a hospital).
  New Opportunity added although not in that analysis's findings: it is
  opened from four places (**+ Lead**, a hospital's and a project's
  Opportunities tab, **Convert** on a marketing lead). Help pages go
  from 22 to 28; the help editor lists the six as a "Pop-up forms" group
  (help editor plan D5, D9b) — Basheer, 2026-10-23. **Widened to eight
  by D16.**
- D15. **The UAT move no longer waits for the manual or help.** The full
  move goes as soon as the Annual Target Planning Part 1 E2E finishes;
  the manual PDF and the in-app help follow a day or two later, in their
  own move once the help editor is built ("no one is looking at the help
  at the moment"). Changes the 2026-10-21 line in Status and step 5 —
  Basheer, 2026-10-24
- D16. **Three separate pop-ups: Close Next Action, Why this change? and
  First activity — each gets its own help.** "Close Next Action" opens
  from **Mark to complete** or from Log Activity, "Why this change?" on
  Save after a stage or status change, and "First activity" on Create in
  New Opportunity. Each has its own purpose and button, so each gets its
  own help and `?`. Pop-up forms go from six to eight, help pages from
  28 to 30; replaces the help editor plan's "`?` in Close Next Action
  mode only" — Basheer, 2026-10-25. For Build & Test: all three are
  built from the same code file (`CloseReminderModal.tsx`), so each of
  its three modes needs its own help key.
- D17. **The two reports built in November get help too: Sales Loss
  Report (`salesLossReport`) and Margin Report (`marginReport`).** Both
  were added to the menu after the 2026-10-15 inventory, and neither has
  a `?` today. Help pages go from 30 to 32, screens without help from 14
  to 16. Asked for by the Build session (27 Nov, Sales Loss Report);
  Margin Report added for the same gap — Basheer, 2026-11-28. The Margin
  Report is seen by Admin and GM only (`DemoApp.tsx`,
  `ADMIN_REPORTS_SECTION`), so its help is written for them.
- D18. **No separate SOP document: Part A of the manual (the "how do I…"
  tasks by role, D3) is the SOP.** Each explainer video follows its Part A
  task, and the video's script is built from that section, so the two
  can't drift apart (Explainer Videos plan D14). Tasks a video needs that
  Part A lacks (My Work, giving a split, moving through the stages) are
  added to Part A — Basheer, 2026-12-06
- D19. **Each Part A task gains a one-line "Why" at the top and an
  "Outcome" checklist at the end**, matching the videos' cards. Example
  for "Add a new customer": Why — so visits and Opportunities can be
  logged against it; Outcome — the customer appears in Account
  Management, in your zone — Basheer, 2026-12-06
- D20. **The manual describes UAT only.** Features still only on Dev
  (held back until adoption rises, `docs/Deployment-Topology.md`) are
  added when they move to UAT. Replaces D2's "written from Dev" for
  everything after the first rewrite — Basheer, 2026-12-06
- D21. **Updating the manual and the explainer videos is the last step of
  every UAT move of a feature or fix**: the move updates the manual
  sections and videos for the screens it changes, so they go to the team
  together with it. Replaces D15's "a day or two after" for the manual,
  and D7(b)'s "in the same feature commit" for the manual (with D20, the
  manual can't describe a Dev-only change). Rule recorded in
  `docs/Deployment-Topology.md` — Basheer, 2026-12-06. **Changed
  2026-12-11:** the explainer videos are no longer part of this step;
  only the manual is (Explainer Videos plan D21) — Basheer, 2026-12-11
- D22. **24 help texts, not 32:** the 11 agreed in section 7, plus 13 to
  write. Refresh 5: Opportunity page, Project page, Next Actions, Product
  Catalog, User Directory. Write 8: Insights Dashboard, Pipeline Report,
  Sales Report, Product Performance, Sales Loss Report, Margin Report,
  Brand Target Tracking, Marketing Leads. **Dropped 8:** Target & Coverage
  Planning, Marketing Lead Queue, Daily Activity Report, Stagnant
  Opportunities, Opportunities On Hold, Territory Map, Rate Customers,
  Audit Log; they keep no `?` and show "No help yet" in the editor, where
  help can be added later. Order: Opportunity page first, a few at a
  time — Basheer, 2026-12-26
- D23. **The Help Pages screen comes before the remaining texts.** 14 of
  the 24 are agreed; Product Catalog and User Directory are approved for
  loading as drafts (section 7). Build & Test builds the screen and loads
  these 16 on Dev; Basheer tries them there and corrects the wording on the
  Help Pages screen, and Plan & Chore copies the corrected texts into
  section 7. Only then are the 8 new ones written. Changes D13's
  "in parallel" and step 3b's "once all 24 are agreed" (help editor plan
  D9, D13) — Basheer, 2026-12-28
- D24. **Help text and video both; 26 texts, not 24.** A screen keeps its
  help text even when it has a video: the text answers one quick question,
  the video teaches the whole task. My Work and Target & Coverage Planning
  (the latter dropped in D22) get a very short help that only points to
  their videos on the Training Videos page, as a trial; both load with the
  first 16, so 18. Whether other texts get the same line, as their videos
  go on the page, is decided after the trial. Plain text only; the "Watch
  the video" button stays on hold (Backlog "In-app guidance hints") —
  Basheer, 2026-12-28. **28 by D25.**
- D25. **Two more help texts: 28, not 26.** (a) "Why this change?" gets
  two helps, because the pop-up has two versions: after a stage or status
  change, and after a General Manager or Admin changes the products of a
  Won or Lost Opportunity. One shared text would confuse; the manager box
  comes out of the first. (b) The Help Pages screen gets its own help, for
  the Admin and General Manager. 19 load first (the 18 of D24 plus the
  products version); 9 are written after the trial (the 8 of D22 plus Help
  Pages) — Basheer, 2026-12-28

## 1. In plain terms

The user manual and the `?` help button were written on 1 Aug. Since then
about 70 features have been built, so both are out of date. Eight screens
have help that is partly wrong or missing new buttons. Fourteen screens have
no help at all: when a user presses `?` there, nothing happens.

After this work:
- The screens, pages and pop-ups of D22, D24 and D25 have a `?` explaining what each is for
  and what each button does, using the exact words on the screen.
- The manual becomes a short guide per role: for example, a Sales Rep sees
  "How do I log a visit", "How do I mark an Opportunity Won", "How do I
  make my quarter's plan", while an Admin sees "How do I rate hospitals"
  and "How do I approve a plan".
- The manual and help use "plan" for a rep's own figure and "target"
  only for a figure set from the top: a brand's target, the SBU target,
  or a person's quarterly target set by the person they report to
  (Frontend Standards 6.10, built `25fbeab` 2026-10-14; widened for
  Annual Target Planning 2026-10-21).
- A test stops a new screen from shipping without help, and each future
  feature updates its own help as part of the same change.

## 2. Build order

1. **Inventory (half a day).** List every menu screen per role from the
   code, and map each feature built since 1 Aug to the screen it changed.
   Output: a checklist table at the end of this plan.
2. **Manual rewrite (about 1 day).** `docs/UAT-User-Manual.md`: role
   guides plus the screen reference. Basheer reviews (D8).
   *Checkpoint commit (docs only).*
3. **In-app help, two strands in parallel (D13).**
   - **3a. Help wording (Plan & Chore, about 1 day).** Screen by screen:
     read the screen's code, draft its help (28 in all, D22, D24 and D25: 15 agreed,
     2 drafts, 2 video pointers; the other 9 wait for the trial, D23), review it beside that screen's manual
     section and fix both. Agreed text is kept in section 7 of this plan
     until 3b can load it.
     *Docs-batch commits.*
   - **3b. Help table and editor (Build & Test, about 1.5–2 days,
     estimate).** Its own plan and test plan:
     `docs/In-App-Help-Editor-Implementation-Plan.md`; it loads the
     19 texts now in section 7 with the build, Basheer tries them on
     Dev, then all 28 are loaded (its steps 1, 4 and 5; D23–D25).
4. **Review and test (half a day).** `/code-review` (medium); short manual
   E2E: open `?` on every screen as each role; edit a help page as Admin
   and as General Manager, check the Audit Log entry, and check another
   role can't edit (Simple steps, Basheer).
5. **Ship to UAT a day or two after the full move (D15).** Help content
   loaded into UAT in its own move — after that, UAT's copy is the one that matters, and it is
   copied to Production at go-live. PDF to the team (D5); CLAUDE.md line
   (D7b); post-commit checklist. (Manual: from 2026-12-06, the last step
   of each UAT move instead, D21.)

Total about 4.5–5 days (estimate; was 3 before the 2026-10-22 change). Steps 1–2 can start any time; step 3 touches the same
frontend as the Plan vs Actuals Tracking build, so it waits until its screens are
settled.

## 3. Not in this plan (with reasons)

- **Heavier option: one shared source.** The manual's screen sections
  would live in one file that the app shows directly in the `?` drawer and
  that is also printed as the PDF, so the two can never disagree. Adds a
  Markdown display library to the app and about 1 more day. Not chosen
  (D1) because help text (short, per screen) and the manual (task guides
  per role) are written for different moments. The 2026-10-22 change
  (help in a table) is not this option: the manual is still written
  separately.
- **Videos or walkthrough tours:** rejected on 2026-08-01 for a pilot of
  this size; nothing has changed that.
- **Translations:** not requested.

## 4. Business rules and records to update

- None in Business-Rules (no behaviour changes).
- CLAUDE.md "Post-commit checklist" (D7b).
- Backlog entry "Bring the user manual and in-app `?` help up to date":
  replaced by a pointer to this plan; removed when shipped.

## 5. Technical addendum

- **Files:** `docs/UAT-User-Manual.md` (124 lines);
  `sales-os-app/src/utils/helpContent.tsx` (202 lines, keyed by
  `DemoApp.tsx`'s `view` value; `HelpDrawer.tsx` shows `HELP_CONTENT[view]`,
  and the `?` button is hidden when there is no entry — `DemoApp.tsx:581`).
- **Help that exists (8):** `customers`, `customer360`, `projectDetail`,
  `opportunities`, `opportunityDetail`, `nextActions`, `catalog`, `users`.
- **Help missing (16):** `marketingLeads`, `marketingLeadQueue`,
  `insights`, `targetPlanning`, `dailyActivity`, `stagnantDeals`,
  `opportunitiesOnHold`, `productPerformance`, `pipelineReport`,
  `salesReport`, `territories`, `auditLog`, `rateHospitals`,
  `brandTargetTracking`; `salesLossReport`, `marginReport` (D17,
  2026-11-28). Only 8 of these get help now (D22).
- **Coverage test (D7a) — replaced 2026-10-22** by the editor's "no help
  yet" list on the help editor screen
  (`docs/In-App-Help-Editor-Implementation-Plan.md`, which holds the
  table, endpoints and screen design).
- **Wording source:** button labels, tab names and messages taken from the
  screen code, not from design docs (CLAUDE.md, 2026-09-30).
- **PDF:** HTML built from the manual, printed with Chrome headless. Draft
  for review: `Desktop\cabio\` (Basheer, 2026-10-15). The final copy goes
  to the team only after Basheer approves it (folder to confirm at step 5).

## 6. Step 1 inventory (2026-10-15)

Read from the code and git on 2026-10-15. **19 menu screens**
(`DemoApp.tsx` nav lists; Projects is a tab inside Account Management, not
a menu screen). 5 have help; **14 have none**; 3 more help pages cover
pages opened from a record (Customer 360, Opportunity page, Project page),
so **8 to refresh + 14 to write = 22 help pages** (28 with D14's six
pop-up forms, 2026-10-23; 30 with D16's eight, 2026-10-25; 32 with D17's
two reports, 2026-11-28; cut to 24 by D22, 2026-12-26). Since the manual was
written (`3cfa132`, 2026-08-01): 169 feature/fix commits, 117 of them
changing screens.

**Who sees which menu (code, `getNavSections`):**
- Sales Rep, Area Manager, SBU Manager: Sales Execution (6) + Product
  Catalog + Reports (6) = 13 screens.
- Admin, General Manager: Sales Execution (6) + Reports (6) +
  Administration (6, Product Catalog moves here) = 18 screens.
- Marketing User: Marketing Leads only.

**Checklist.** "Changes" = feature/fix commits touching that screen's
file since 2026-08-01 (counted by script; one commit can touch several
screens). Main changes are read from commit titles.

| Screen (menu name) | Help | Manual | Changes | Main changes to cover |
|---|---|---|---|---|
| Account Management | refresh | §3 | 5 | zone filter, near-duplicate hospital warning, Projects tab |
| ↳ Customer 360 (page) | refresh | §4 | 19 | one create form, Active-only Opportunities with Show All, WhatsApp number, activity comments |
| ↳ Project page | refresh | §5 | 8 | one create form, editing on the Opportunity page |
| Pipeline | refresh | §6 | 16 | zone filter, High Priority sort, report drill-downs, payment gate |
| ↳ Opportunity page | refresh | §6 | 23 | buyback/accessories, documents, referral credit, gate override, fast-track, splits, High Priority, payment gate, chance ≥ 50 % needs a closure date |
| Marketing Lead Queue | write | — | 4 | convert/discard/reassign, follow-up comments |
| Next Actions | refresh | §7 | 3 | date-range filter, overdue badge, login reminders |
| Insights Dashboard | write | — | 9 | tabs, forecast by product/brand, Target vs Actuals |
| Target & Coverage Planning | write | — | 20 | hospital-wise plans, brand split, approval, Annual view, SBU target box, roster, "plan" wording |
| Product Catalog | refresh | §8 | 6 | Brand/Category/Model lists, collateral links Admin/GM only |
| Daily Activity Report | write | — | 5 | development and relationship activities, manager notes |
| Stagnant Opportunities | write | — | 1 | — |
| Opportunities On Hold | write | — | 1 | — |
| Product Performance | write | — | 6 | brand drill-down |
| Pipeline Report | write | — | 5 | brand and zone breakdowns, counts, drill-down, Active only |
| Sales Report | write | — | 5 | brand and zone breakdowns, drill-down |
| User Directory | refresh | §9 | 9 | multiple zones, deactivate/reactivate, Marketing User with no SBU |
| Territory Map | write | — | 5 | zone hierarchy, deactivate/reactivate, coverage view |
| Audit Log | write | — | 4 | pages by save |
| Rate Hospitals | write | — | 3 | ratings, ₹0 warning colours |
| Brand Target Tracking | write | — | 5 | vendor target vs team committed |
| Marketing Leads | write | — | 3 | lead entry, follow-up comments |

**Shared parts (manual §1–2, no help page):** 21 commits touch only shared
pieces — Log Activity (relationship-support activity, activity
comments), notifications (assignment, split participant, comments),
login reminders, idle sign-out, landing on Pipeline, Add Hospital zone
rule.

**Step 2 coverage:** Win Probability passed its E2E on 2026-10-15 and is
in the manual. Next-action rules is left out while it is being built
(Basheer, 2026-10-15); add it before the manual is final (D2).

## 7. Agreed help wording (step 3a)

Filled screen by screen as Basheer agrees each one; loaded into the help
table at step 3b. Order (2026-10-22): Sales Rep daily screens first
(Account Management, Customer 360, Opportunity Pipeline, Opportunity page, Project
page, Next Actions), then the reports, then the Admin screens (28 in all,
D22, D24 and D25). The eight pop-up forms of D14 and D16 join the Sales Rep daily
group, most used first: Log Activity, Close Next Action, Why this
change?, First activity, New Opportunity, Edit Opportunity, New
Stakeholder, New Customer.

Format: help editor plan D2 (headings, **bold**, bullets) and D4
(optional manager box). Every screen's help opens with a short **What
this page is for** paragraph — why the screen exists — before the
sections on its buttons (Basheer, 2026-10-22). Sales-friendly words
(Basheer, 2026-10-26): "screen", never "form" ("field" is fine);
"customer" wherever any customer type fits, not "hospital". Each entry gives its help
key, the date Basheer agreed it, and the manual section checked beside
it.
Wording brought in line with the Customer Wording plan on 2026-11-18: "hospital" → "customer", "Pipeline" → "Opportunity Pipeline", "+ Add Hospital" → "+ Add Customer". File names and customer type names are unchanged.
**Checked against the screens' code on 2026-12-26** (`1729954`): 8 of the 11
entries corrected and "form" changed to "screen" in all — Basheer, 2026-12-26.
The line numbers under Sources are from the original dates.

### Account Management (`customers`) — agreed 2026-10-22 (Basheer)

Manual checked: A2 "Add a new customer" (fixed the same day) and Part B
"Account Management". Manager box: none.

**Title:** Account Management — Help

**What this page is for**
Your list of the customers and projects you work with. Start here to
find a customer and open its page, to add a customer Cabio hasn't dealt
with before, or to see the tenders and building projects under way.
(Added 2026-10-22 under the opening-paragraph rule; shown to Basheer the
same day.)

**Customers tab**
- Lists every customer you can see. Click a customer to open its page.
- Type in **Search customers...** to find a customer by name. The list
  updates as you type.
- Pick a zone from **All Zones** to see only that zone's customers.
- The tags under each name show its zone, parent customer, payer
  behaviour and customer type.

**Add a customer**
- Click **+ Add**. Fill in **Name** and **Zone**; your own zone is filled
  in for you. Parent Customer, Payer Behavior and Customer Type are
  optional. Click **Create**.
- When it's saved, the new customer's page opens straight away, so you
  can add an Opportunity or log a visit.
- If a customer with a similar name already exists, the screen asks "Did
  you mean …?". Click **Use this one instead** to open the existing
  customer. Use **Create Anyway** only if it really is a different
  customer.
- If you have no territory yet, the screen won't open. Ask your manager to
  set one up for you.

**Projects tab**
- Tenders and building projects at customers. Each one shows its
  customer, status and owner.
- Search by project name or customer name in **Search by project or
  customer...**.
- **+ Add** creates a project: Account, Name, Status and Owner, plus an
  optional Bid Submission Date.
- Click a project to open its page: Overview, Opportunities, Activity and
  Next Actions. Add an Opportunity from its **Opportunities** tab.

Sources (2026-10-22): `DemoApp.tsx:641–700`,
`CustomerDirectoryScreen.tsx:92–152`, `AddHospitalModal.tsx:102–128,
215–313`, `ProjectDirectoryScreen.tsx:316–330, 430, 546–584`.

### Customer 360 (`customer360`) — agreed 2026-10-22 (Basheer)

Manual checked: Part B "A customer's page (Customer 360)" (fixed the
same day: Change Anyway, ↻ Refresh, Different WhatsApp number?,
Reactivation Overdue). Manager box: none (Admin/GM-only Business
Potential notes covered under Overview).

**Title:** Customer 360 — Help

**What this page is for**
This is everything Cabio knows about one customer, in one place. It
shows who you deal with there and what they think of us, what you've
done at the customer, the tenders and projects it has, every
Opportunity with it, and the equipment already installed, both ours and
competitors'. Check it before a visit or call to catch up quickly, and
update it afterwards so the next person sees the full picture.

**Top of the page**
- The customer's name, zone, payment behaviour and Business Potential,
  then counts of Stakeholders, Projects and Opportunities. Use the back
  arrow to return to where you came from.

**Overview**
- The customer's details: zone, Payer Behavior, Business Potential,
  Customer Type and Parent Customer. If it has branches, they're listed
  under **Child Accounts**. Click a parent or branch name to open its
  page.
- **Edit** changes the name, zone, parent, payer behaviour and customer
  type. If the new name looks like a customer already in the directory,
  you'll see "Did you mean …?". Click **Use this one instead** to open
  that customer. Use **Change Anyway** only if it really is a different
  customer.
- Admin and GM set Business Potential on Rate Customers. You can't
  change it here.

**Activity**
- Everything logged at this customer, newest first. **+ Log** adds an
  entry, and **↻ Refresh** reloads the list.
- Under each entry, open **Comments** to read the discussion, or **Add
  comment** to reply.

**Next Actions**
- The next actions at this customer. **Pending** shows the open ones,
  **Completed** the finished ones. Click an Opportunity to open it.

**Stakeholders**
- The customer's contacts, each with designation, phone, email,
  sentiment (Promoter, Neutral, Detractor) and NPS score (-100 to 100).
- **+ Add** adds a contact. Tick **Different WhatsApp number?** only if
  their WhatsApp number isn't their phone number. **Edit** changes a
  contact.
- The **N Opportunities** button lists the Opportunities this contact is
  linked to. Click one to open it.

**Projects**
- The customer's tenders and building projects, each with status, owner
  and bid date. **+ Add** creates one, **Edit** changes one, and clicking
  a project opens it.

**Opportunities**
- Shows Active Opportunities first. **Show All** adds On Hold, Won and
  Lost; **Show Active Only** goes back.
- Each one shows stage, status, owner, chance of winning (Win %) and
  value. A red **Reactivation Overdue** tag means an On Hold Opportunity
  has passed its date to restart.
- **+ Add** opens the New Opportunity screen with this customer already
  filled in. Click an Opportunity, or its **Edit**, to open its page;
  changes are made there.

**Installed Base**
- Equipment already at the customer. **+ Add** records one: pick our
  product, or tick **Competitor Equipment** and type its name.
  Department and Installation Date are optional. Competitor equipment is
  marked **COMPETITOR**. **Edit** changes one. Useful for spotting upgrade
  and service leads.

Sources (2026-10-22): `Customer360Screen.tsx:83–88, 162–262, 264–417,
475–556, 559–612, 924–978, 996–1000, 1106–1143, 1347–1354`;
`ActivityTimeline.tsx:240–262`; `ActivityCommentThread.tsx:123–176`.

### Opportunity Pipeline (`opportunities`) — agreed 2026-10-23 (Basheer)

Manual checked: Part B "Opportunity Pipeline" (fixed the same day: Kanban/List
switch, Won/Lost/On Hold shown too, listing order, back arrow). Replaces
the old help, which wrongly said cards can be dragged between columns,
listed 7 stages (Payment Pending missing) and named stage and closing-date
filters that don't exist.

**Title:** Opportunity Pipeline — Help

**What this page is for**
This page lists all your Opportunities and shows which stage each one
has reached. Use it to see which Opportunities are moving forward and
which are stuck.

You see:
- your own Opportunities
- Opportunities where you share the sale with a colleague
- your team's Opportunities, if you are a manager

To change an Opportunity, click it to open its page.

**Kanban and List**
- **Kanban** (the usual view): one column per stage, in order: Lead,
  Qualified, Demo, Clinical Evaluation, Negotiation, Order, Delivery &
  Installation, Payment Pending. The number beside each stage is how
  many Opportunities are in it.
- The stage buttons along the top jump to that column — handy on a
  phone.
- **List**: every Opportunity as one row, with its stage as a tag.
  Easier for scanning a long list.
- In both, High Priority Opportunities come first, then the ones with
  the highest chance of winning.

**What each card shows**
- The Opportunity name, customer, status (Active, On Hold, Won or Lost),
  value in Lakhs and owner.
- **High Priority**: every Opportunity past the Demo stage, or one
  marked High Priority by hand.
- **Reactivation Overdue**: an On Hold Opportunity has passed its date
  to restart.
- Click a card to open the Opportunity's page.

**Search and filters**
- Type in **Search by opportunity or customer...** to narrow the list as
  you type. **×** clears it.
- **All Owners**: pick a person to see only their Opportunities. People
  who have left are under **Inactive Owners**, so their Opportunities
  can still be found.
- **All Zones**: pick a zone to see only that zone, including the areas
  within it.

**Arriving from a report**
- Clicking a bar or figure on a report opens Opportunity Pipeline showing only those
  Opportunities. A **Showing: …** line says what is shown and how many.
- **Clear filter** shows everything again; the back arrow returns to the
  report.

**Manager box:** Leave the owner on **All Owners** to see your whole
team's Opportunities, or pick one person to review theirs before a
one-to-one.

Sources (2026-10-23): `OpportunityPipelineScreen.tsx:81–155, 193–264,
399–480, 491–580`; `DemoApp.tsx:726–750`; `opportunity/repository.py:164–279`
(no status filter; High Priority then win probability, BR-OP-15).

### Opportunity page (`opportunityDetail`) — agreed 2026-12-26 (Basheer)

Manual checked: Part B "Opportunity page" and "Splits" — no conflict; the
manual doesn't say who can delete a document. Replaces today's help for
this page. Manager box: none.

**Title:** Opportunity page — Help

**What this page is for**
Everything about one Opportunity in one place: how far the sale has got,
what is being sold, who is involved and what happens next. Keep it up to
date, because your manager and the reports read from here.

**At the top**
- The stage and status, **Win Prob** (the chance of winning), **Value** in
  Lakhs and **Owner**.
- **High Priority** and **Reactivation Overdue** show when they apply.
  Reactivation Overdue means an On Hold Opportunity has passed its date to
  restart.
- A yellow notice means the chance is 50 % or more but there is no expected
  closure date. Add one with **Edit** on the Overview tab.

**Overview**
- The dates, PO details, lead source and project. For an On Hold or Lost
  Opportunity, the reason shows too.
- **Edit** changes the stage, status, value, dates and owner.

**Activity**
- Everything logged on this Opportunity. **+ Log** adds an entry.
- Open **Comments** under an entry to read or reply.

**Next Actions**
- Everyone's next actions on this Opportunity. **Pending** shows the open
  ones, **Completed** the finished ones.
- Press **Mark to complete** to close one of your own. You can't close a
  colleague's.

**Products**
- What the customer is buying. Press **+ Add**, or **Edit** if there are
  products already.
- Choose **Add Product**, **Add Accessory** or **Buyback**. Fill in the
  quantity, price and discount, add the line, then press **Save**.
- **Buyback** is an old machine the customer is trading in. Its credit is
  taken off the total.
- Once products are saved, the Opportunity's value is worked out from them.
- Where prices are set for a product, they show under the price boxes. A
  yellow notice warns you if you go below the lowest price.
- Once the Opportunity is Won or Lost, only a General Manager or Admin can
  change the products.

**Splits**
- Who shares the credit for this sale. Press **Edit**, pick a colleague,
  enter their **Split %**, press **+ Add Contributor**, then **Save**.
- The percentages must add up to 100 %.
- The owner, the owner's managers, a General Manager or Admin can change
  the split. Once Won, only a General Manager can. Once Lost, nobody can.

**Stakeholders**
- The customer's contacts who matter for this Opportunity. **+ Link** adds
  one: pick the contact, then their **Influence Level** and **Decision
  Role** (for example, "Approver").
- If a contact isn't in the list, add them on the customer's page first.
- **×** takes a contact off this Opportunity. They stay on the customer's
  page.

**Documents**
- PO copies, quotes and photos. **+ Add** uploads a PNG, JPEG or PDF of up
  to 4 MB.
- The eye button opens a file. **×** deletes it, and this can't be undone.
  Only the owner, a General Manager or Admin can delete.

Sources (2026-12-26, `1729954`): `OpportunityDetailScreen.tsx:94–102,
204–1226, 1783–1925`; `OpportunityItemAddRow.tsx:77–159`;
`ProductPriceNote.tsx:25–60`; `ReminderRow.tsx:70–87`;
`opportunity/service.py:841–855, 977–1006`; `document/service.py:111–124`.

### Project page (`projectDetail`) — agreed 2026-12-26 (Basheer)

Manual checked: Part B "Projects" tab — no conflict. Replaces today's help
for this page, which has no Next Actions and says Edit on an Opportunity
updates it without leaving the page (it opens the Opportunity's page).
Manager box: none.

**Title:** Project page — Help

**What this page is for**
One tender or building project at a customer, with the Opportunities that
belong to it. Use it to see how the whole project is going.

**Overview**
- The customer (**Account**), **Status**, **Owner** and **Bid Submission
  Date**.
- **Edit**, at the top, changes the name, status, owner and bid date. The
  customer can't be changed.

**Opportunities**
- The Opportunities linked to this project, each with its stage, chance of
  winning and value.
- **+ Add** creates a new one. The customer and project are already filled
  in.
- Press an Opportunity to open its page.

**Activity**
- What was logged on the project itself. **+ Log** adds an entry.
- An activity logged on one of its Opportunities shows on that
  Opportunity's page.

**Next Actions**
- Everyone's next actions on this project and on its Opportunities.
  **Pending** shows the open ones, **Completed** the finished ones.
- Press **Mark to complete** to close one of your own. You can't close a
  colleague's.

Sources (2026-12-26, `dd7cd60`): `ProjectDirectoryScreen.tsx:24–240,
419–475`; `NextActionsPanel.tsx`; `ActivityTimeline.tsx:155–165`;
`activity/repository.py:133–153, 494–523`.

### Next Actions (`nextActions`) — agreed 2026-12-26 (Basheer)

Manual checked: Part A "Finish a next action" and Part B "Next Actions" —
no conflict. Replaces today's help for this page. Manager box: none.

**Title:** Next Actions — Help

**What this page is for**
Your own to-do list: every next action assigned to you, across all your
customers. Check it each morning.

**Your list**
- **Pending** shows the open ones, earliest due date first. **Completed**
  shows the finished ones, latest first, with what was done.
- **Due from** and **Due to** show only the next actions due between those
  dates. If something seems to be missing, clear these dates.
- **Overdue** means it was due on an earlier day. One due today is not
  overdue.
- Press the customer's or Opportunity's name to open its page.

**Closing a next action**
- Press **Mark to complete**, write what was done, and set the follow-up
  with its due date.
- On a Won or Lost Opportunity, you can leave the follow-up empty.

**A colleague's next actions**
- They aren't listed here. Open the **Next Actions** tab on the customer's,
  project's or Opportunity's page.

Sources (2026-12-26, `dd7cd60`): `NextActionsScreen.tsx:24–141`;
`ReminderRow.tsx:7–147`; `activity/repository.py:283–291, 418–439`;
`activity/router.py:213–230`.

### My Work (`myWork`) — video pointer (D24), approach agreed 2026-12-28 (Basheer); wording to be agreed after the trial

One section only; the "What this page is for" opening is left out on
purpose (D24).

**Title:** My Work — Help

**Learn this screen**
To learn this screen, open **Training Videos** in the menu and watch
**My Work for Sales Staff**.

**Manager box:** Watch **My Work for Managers**.

Sources (2026-12-28): titles in `backend/app/domains/training/videos.py`.

### Target & Coverage Planning (`targetPlanning`) — video pointer (D24), approach agreed 2026-12-28 (Basheer); wording to be agreed after the trial

One section only, as My Work.

**Title:** Target & Coverage Planning — Help

**Learn this screen**
To learn this screen, open **Training Videos** in the menu and watch:
- **Your target for the quarter**
- **Plan your quarter for Sales Staff**

**Manager box:** Watch **Plan your quarter for Managers**.

Sources (2026-12-28): titles in `backend/app/domains/training/videos.py`.

### Product Catalog (`catalog`) — draft, approved for loading 2026-12-28 (Basheer); wording to be agreed after the trial

Manual checked: Part A4 "Maintain the product catalogue", Part B "Product
Catalog" (no conflict).

**Title:** Product Catalog — Help

**What this page is for**
Every product Cabio sells, in both SBUs. Use it to check a product's
details and price, or to open a brochure or video for a customer.

**Finding a product**
- Type a product, brand or SBU in the search box. The list updates as you
  type.
- Press **Imaging** or **Critical Care** to see only that SBU's products,
  or **All** for both.
- Press a product to open its page.

**On the product's page**
- **Product Details**: brand, model, category, type (New Equipment,
  Refurbished or Accessory) and description.
- **Prices**: the full price and the lowest price for your role. If a
  price is missing, it hasn't been entered yet.
- **Collateral Links**: brochures, videos and images. Press one to open it
  in a new tab.

**Using a product in an Opportunity**
- You can look at both SBUs' products, but you can only add products from
  the Opportunity's own SBU.
- If you enter a price below your lowest, the Opportunity shows a warning.
  You can still save.

No manager box: what only Admin and General Manager can do is in the text
below (help editor plan D16).

Sources (2026-12-28): `ProductCatalogScreen.tsx`, `productPrices.ts`;
BR-CAT-01, 04, 05, 06, 07.

### Product Catalog (Admin and GM) (`catalogAdmin`) — agreed 2026-12-29 (Basheer), added on Dev by hand

Sent to Admin and General Manager only; their `?` panel on Product Catalog
shows it below the help above. Not in the first load, so the second load
adds it where it is missing (UAT).

**Title:** Product Catalog (Admin and GM) — Help

**Adding and changing products**
- **+ Add** creates a product, and **Edit** on its page changes it.
- If a brand, model or category isn't listed, add it there. Check the
  spelling first: it can't be corrected on this screen.
- Each model can have only one active product.

**Prices**
- Prices are in ₹ Lakhs.
- Fill all three lowest prices or none. They need the Full price too.
- Each price must be equal to or below the one before it: Full, Rep's,
  Area Manager's, CEO's, Cost.
- The first time you enter a product's **Cost**, it is also filled in on
  its Won sales that had no cost, for the Margin Report.

**Links and inactive products**
- **+ Add Link** adds a brochure, video, image or other link. Removing a
  link can't be undone.
- **Deactivate** stops a product being picked for new Opportunity lines
  and marketing leads. Those already using it carry on as before, and you
  see how many there are before you confirm.
- **Show inactive** lists deactivated products. **Reactivate** brings one
  back, unless the same model already has another active product.

Sources (2026-12-29): the manager box drafted 2026-12-28 for `catalog`,
split under headings.

### User Directory (`users`) — draft, approved for loading 2026-12-28 (Basheer); wording to be agreed after the trial

Manual checked: Part A4 "Manage users" and "Hand over a person's work",
Part B "Administration" (no conflict). Admin and General Manager only.
Manager box: none.

**Title:** User Directory — Help

**What this page is for**
Everyone who uses Sales OS, with their role, SBU, zones and manager. These
decide what each person can see and do, so keep them correct.

**Adding or changing a person**
- **Add User** creates a person. Their sign-in must be created in Supabase
  first; paste its ID in **Supabase User UUID**.
- Press a person's name to change their details.
- **SBU** is needed for everyone except Admin, General Manager and
  Marketing User.
- **Zone** is the person's main zone. Use **+ Add another zone** if they
  cover more than one.
- **Manager** must be from the same SBU, or an Admin or General Manager.
- Before you change someone's SBU, move their open Opportunities to a
  person in the old SBU. The app doesn't check this for you.

**Handing over work**
- Press 📤 on the person's row when they are leaving, or when a colleague
  is taking over their work.
- Choose who takes it, and untick anything that should stay. Check the
  blue box, then press **Move**. There is no undo.
- Open Opportunities, projects, marketing leads and next actions can move.
  Past visits and calls, Won and Lost Opportunities, completed projects
  and targets stay with the person.
- Work can't move to someone in the other SBU, but an Admin or General
  Manager can take work from both.

**When someone leaves**
- Hand over their work first. Deactivating doesn't move it.
- Press 🚫 to deactivate. They can't sign in or be picked for new work.
  You see their open work before you confirm.
- **Show Inactive** lists deactivated people. Press ↩️ to bring one back;
  it happens at once.

Sources (2026-12-28): `UserDirectoryScreen.tsx`, `HandOverWorkDialog.tsx`,
`organization/service.py`, `api/dependencies.py:28`; BR-ORG-01 to 05.

### Log Activity pop-up (`popup_logActivity`, key name settled at build — help editor plan) — agreed 2026-10-25 (Basheer)

Manual checked: Part A "Log what you did" (fixed the same day, rewritten
as short paragraphs: Opportunity picker, logging for a colleague, open
next action, training and events, Relationship Support). Manager box:
Manager Note. Found while checking: any role can pick Manager Note —
Backlog "Log Activity: Manager Note for managers only" (Basheer: change
the code); this help assumes the fix.

**Title:** Log Activity — Help

**What this screen is for**
Use it to record each contact with a customer: a visit, call, email or
meeting. Write down what happened and what you'll do next. Your manager
and colleagues read these records, and the next person to deal with the
customer starts from them. You can also record training and events you
attended, help you gave a colleague on their Opportunity, or a note to
someone in your team.

**Details tab**
- **Select account**: the customer. It's filled in for you when you open
  the screen from a customer's page or an Opportunity's page.
- **Type**: Visit, Call, Email, Meeting or Note for work with a customer.
  The other types are explained below.
- **Date & Time**: when it happened. It starts at the current time;
  change it if you're logging something from earlier.
- **Logged For**: who the activity is for. Leave it on **Me** unless
  you're logging for a colleague.
- **Opportunity (optional)**: link the activity to one of the customer's
  Opportunities, or leave it on **None — customer-level**. When you open
  the screen from an Opportunity's page, it says **Linked to this
  opportunity** instead. From a project's page, it shows the project's
  name.
- **Notes**: what was discussed and what was agreed.

**Next Action tab**
- Visit, Call, Email, Meeting and Note all need a next action: what
  you'll do next, and by when.
- **Next Action**: for example, "Call to confirm demo date".
- **Next Action Due Date**: it starts at tomorrow.
- **Assign Next Action To**: leave it on **Me**, or give the next action
  to a colleague.
- It appears in **Next Actions** for whoever it's assigned to.

**If you already have an open next action**
- If you have a next action still open on this Opportunity, the screen
  shows it in a yellow box. The button changes to **Close next action**.
- Close that next action and say what happened. You can't log a new
  activity on top of it. The same applies when you're logging for a
  colleague who has an open next action there.
- With no Opportunity picked, the same applies to an open next action on
  the project, or on the customer.

**Training and events**
- Conference/Expo, OEM/Product Training, Certification, Sales Training,
  Seminar/Trade Show and Other Development.
- The customer is optional and there's no next action. Fill in
  **Outcome/Learning** with what you got out of it. Other Development
  also needs a **Description**.

**Relationship Support**
- For when you helped a colleague's Opportunity, for example by
  introducing them to a contact you know. It doesn't matter which SBU or
  zone the Opportunity is in.
- Pick the customer, then the **Related Opportunity**, and write a
  **Description** of what you did. There's no next action. It doesn't
  change who owns the Opportunity or who gets credit for the sale.

**Manager box:** To write a note to someone in your team, pick **Manager
Note** as the Type. Choose the person under **This Note Is For**. Tick
**Urgent — notify immediately** to pop it up on their screen; otherwise
they just get a notification. There's no next action.

Sources (2026-10-25): `LogActivityModal.tsx:26–49, 156–173, 196–236,
283–551`; `DemoApp.tsx:944–956`; `activity/service.py:202–209`;
Business-Rules BR-ACT-02, BR-ACT-10, BR-ACT-11.

### Close Next Action pop-up (`popup_closeNextAction`, key name settled at build) — agreed 2026-10-25 (Basheer)

Manual checked: Part A "Finish a next action" (rewritten the same day:
the follow-up is required except on Won/Lost — the old text said "only
if a new task came out of it" — plus Also close and "This visit produced
a new Opportunity"). Manager box: none.

**Title:** Close Next Action — Help

**What this screen is for**
A next action is a promise to do something by a date. Close it when
you've done it: say what happened and set the next step. That way every
Opportunity always has one next step planned, and your manager can see
what was done.

**What you're closing**
- The grey box at the top shows the next action and its due date.
- Other open next actions you have on the same Opportunity (or, with no
  Opportunity, on the same project or customer) are listed under **Also
  close**. Tick any you finished in the same visit or call.
- When the screen opens from Log Activity with several open, tick at least
  one under **Next actions to close**.

**Details tab**
- **Type**: Visit, Call, Email, Meeting or Note.
- **Date & Time**: when you did it. It starts at the current time.
- **What was done?**: required.

**Follow-up tab**
- Required: every closed next action sets the next one. The box starts
  with the text of the one you're closing; change it to the real next
  step.
- **Due Date** starts at tomorrow. **Assign To** stays on **Me** unless a
  colleague will do it.
- **Won or Lost:** the follow-up is optional; leave it empty to close
  with no follow-up.
- **A next action with no Opportunity, at a customer or on a project:** you can tick
  **This visit produced a new Opportunity** instead of setting a
  follow-up. Press **Complete** and fill in the New Opportunity screen; the
  next action closes once the Opportunity is saved. From a project, the
  new Opportunity is added to that project.

Sources (2026-10-25): `CloseReminderModal.tsx:80–90, 146–168, 333–354,
426–463, 546–614`; `ReminderRow.tsx:98`; `OpportunityDetailScreen.tsx:282–345`
(own rows only).

### Why this change? pop-up (`popup_whyThisChange`, key name settled at build) — agreed 2026-10-25 (Basheer)

Manual checked: Part A, new section "Say why a stage or status changed"
(added the same day; the manual had none). Manager box: none.

**Title:** Why this change? — Help

**What this screen is for**
Every stage or status change on an Opportunity needs a reason, so anyone
reading its history knows why it moved. The screen appears when you press
**Save** after changing the stage or status.

**What to fill in**
- If you have an open next action on this Opportunity, the change closes
  it. With more than one, pick which under **Next action to close**.
  Write **Why the change?** and set the follow-up.
- If you have none, your reason is saved as a Note, and you set a next
  action now.
- **On Hold:** the follow-up must be due on or before the re-activation
  date.
- **Won or Lost:** the follow-up is optional.
- **Cancel** takes you back to the Edit screen; nothing is saved.

Sources (2026-10-25): `OpportunityDetailScreen.tsx:1623–1636, 2092–2100`;
`CloseReminderModal.tsx:189–192, 287–314, 397–425, 602–613`. The manager box
about products was taken out on 2026-12-28; it is now the next entry (D25).

### Why this change? pop-up, products version (`popup_whyThisChangeProducts`, key name settled at build) — agreed 2026-12-28 (Basheer)

Opens only for a General Manager or Admin (D25). Manager box: none.

**Title:** Why this change? (products) — Help

**What this screen is for**
This Opportunity is Won or Lost, so changing its products needs a reason.
The screen appears when you press **Save** after changing the products.

**What to fill in**
- **Who asked for this change, and why?** Your answer is saved with the
  change, as a Note on the Activity tab.
- **Cancel** takes you back to the products; nothing is saved.

Sources (2026-12-28): `CloseReminderModal.tsx:533–559`;
`OpportunityDetailScreen.tsx:441–449, 501–507`.

### First activity pop-up (`popup_firstActivity`, key name settled at build) — agreed 2026-10-25 (Basheer)

Manual checked: Part A "Create an Opportunity" step 7 (fixed the same
day; it said Create saves at once). Manager box: none.

**Title:** First activity — Help

**What this screen is for**
Every new Opportunity starts with the conversation that led to it, and a
next action. The screen appears when you press **Create** on the New
Opportunity screen.

**What to fill in**
- **Type**, **Date & Time** and **What happened?** (required). When you
  convert a marketing lead, its note is filled in for you. When you create
  the Opportunity while closing a next action, the type, date and what
  happened are filled in for you.
- **Follow-up:** the next action and its due date, both required. It
  goes to the Opportunity's owner unless you change **Assign To**.
- **Create** saves the Opportunity, this activity and the next action
  together. **Cancel** takes you back to the New Opportunity screen with
  nothing saved.

Sources (2026-10-25): `QuickLeadModal.tsx:387–389, 717–728`;
`CloseReminderModal.tsx:316–331, 392–396, 593–604`.

### New Opportunity pop-up (`popup_newOpportunity`, key name settled at build) — agreed 2026-10-25 (Basheer)

Manual checked: Part A "Create an Opportunity" (two lines added the same
day: **+ Add Customer**, and a Repeat Order lead source skips the demo
dates, and the closing date from Negotiation on — `opportunityStatus.ts:22–28`) and Part D "Create an Opportunity for either SBU".
Manager box: the SBU choice for Admin and General Manager.

**Title:** New Opportunity — Help

**What this screen is for**
Use it when a customer shows real interest in buying something, so the
Opportunity is tracked from the first conversation to the order. The
same screen opens from **+ Lead** in the top bar, **+ Add** on a
customer's Opportunities tab, **+ Add** on a project's Opportunities tab,
**Convert** on a marketing lead, and **This visit produced a new
Opportunity** when you close a next action.

**The basics**
- **Name**: a short name you'll recognise, for example "SonoScape P60
  for radiology".
- **Account**: the customer. It's already filled and locked if you
  started from a customer or a project. If the customer isn't in the app
  yet, use **+ Add Customer**.
- **Project** (optional): link it to one of the customer's projects.
- **Stage**: how far along it is. Choosing a stage fills **Win
  Probability %** with that stage's usual chance; you can change it.
- **Owner**: who is responsible for it.
- **Lead Source** (optional): where it came from. For a referral, tick
  **External referrer (not Cabio staff)** and type the name, or leave it
  unticked and pick a colleague.

**Value and products**
- From Qualified onwards, **Indicative Value (Lakhs)** is needed.
- **+ Add Products**, then **Done**. Once products are added, the value
  is worked out for you and shows "(auto)".

**Fields that appear as the stage goes up**
- Demo or later: **Demo Start Date** and **Demo End Date**.
- Negotiation or later: **Expected Closure Date**. It also appears
  earlier if you set the chance to 50 % or more, and then it must be
  filled.
- Order or later: **PO Number** and **PO Date**. PO Date is needed from
  Delivery & Installation onwards and can't be a future date.
- For a **Repeat Order** lead source, the demo dates aren't asked for,
  and from Negotiation onwards nor is the closing date.

**Fast-Track**
Tick **Fast-Track this Opportunity** to skip the demo and closing-date
steps with your manager's approval. Pick **Approved By** (the owner's
own manager or a General Manager) and a **Reason**. The manager you name is
notified.

**After Create**
**Create** opens the **First activity** screen: the conversation that led
to this Opportunity and its first next action. **Create** there saves
everything together; **Cancel** takes you back with nothing saved. A new
Opportunity always starts as Active.

**Manager box:** Admins and the General Manager also pick the **SBU**
the Opportunity belongs to. Everyone else creates in their own SBU.

Sources (2026-10-25): `QuickLeadModal.tsx:115, 323–346, 425, 450–663,
715–726`. "SonoScape P60 for radiology" — made-up example.

### Edit Opportunity pop-up (`popup_editOpportunity`, key name settled at build) — agreed 2026-10-25 (Basheer)

Manual checked: Part A "Move an Opportunity forward", "Put an
Opportunity On Hold, or mark it Lost", "Mark an Opportunity Won" — no
gaps. Manager box: none. The form's "this Opportunity is past Demo stage" line
is covered by `docs/Customer-Wording-Implementation-Plan.md`; the help uses
"Opportunity".

**Title:** Edit Opportunity — Help

**What this screen is for**
Keeps an Opportunity up to date as the sale moves: its stage, status,
value, dates and who owns it. Open the Opportunity, **Overview** tab →
**Edit**.

**Stage and Status**
- **Stage** is how far the sale has got; **Status** is whether it is
  Active, On Hold, Won or Lost.
- Changing the stage moves **Win Probability %** to the new stage's
  usual chance, if it was still at the old stage's usual chance. A
  figure you typed yourself is kept.
- **On Hold** needs a **Hold Reason** and a **Reactivation Date** in the
  future.
- **Lost** needs a **Loss Reason**; for "Competitor Won", also the
  **Competitor Name**, and the **Competing product** if you know it.
- **Won** comes in two saves: first save it at **Payment Pending** (Won
  is greyed out until then), then set Won, tick **I confirm full
  payment has been received**, and add an optional **Payment Note**.
  Won needs a PO Number and PO Date.
- Won and Lost are final: the Opportunity can't be reopened or its stage
  changed. If the customer comes back, create a new one.

**Why this change?**
When you change the stage or status and press Save, a **Why this
change?** screen opens; nothing is saved until you fill it in. **Cancel**
brings you back here.

**Other fields**
- **Name**, **Project**, **Owner** and **Lead Source** can be changed
  any time. For a referral, tick **External referrer (not Cabio staff)**
  and type the name, or leave it unticked and pick a colleague.
- **Indicative Value (₹ Lakhs)** is needed from Qualified onwards. Once
  products are added it is worked out from them and can't be typed.
  Products are changed on the **Products** tab, not on this screen. Once
  the Opportunity is Won or Lost, only a General Manager or Admin can
  change them.
- **High Priority**: tick it to flag the Opportunity, up to the Demo
  stage. After Demo, every Opportunity is high priority automatically.

**Dates and PO**
- **Demo Start Date** and **Demo End Date** from Demo onwards.
- **Expected Closure Date** from Negotiation onwards — or earlier once
  the chance is 50 % or more, and then it must be filled.
- For a **Repeat Order** lead source, the demo dates aren't asked for,
  and from Negotiation onwards nor is the closing date.
- **PO Number** and **PO Date** from Order onwards. PO Date is needed to
  move to Delivery & Installation and to mark Won, and can't be a
  future date.

**Fast-Track**
Tick **Fast-Track this Opportunity** to skip the demo and closing-date
steps with your manager's approval. Pick **Approved By** (the owner's
own manager or a General Manager) and a **Reason**. Unticking it
removes the approval.

Sources (2026-10-25): `OpportunityDetailScreen.tsx:217, 1515–1567,
1624–1635, 1871–2090`; `opportunity/service.py:371`;
`opportunity/validators.py:161`.

### New Stakeholder pop-up (`popup_newStakeholder`, key name settled at build) — agreed 2026-10-26 (Basheer)

Manual checked: Part B "A customer's page (Customer 360)" Stakeholders
tab — covered; Part A had no step, so "Add a contact at a customer" was
added to A2 (Basheer, 2026-10-26). Manager box: none. The app doesn't
stop duplicate contacts; the help says so (Basheer, 2026-10-26).

**Title:** New Stakeholder — Help

**What this screen is for**
Adds a contact at this customer — a doctor, a purchase officer, a
biomedical engineer — so you can link them to the customer's
Opportunities and keep a note of how they feel about Cabio.

**Who they are**
- **Name** is the only field you must fill in.
- **Designation** is their role, e.g. "Chief Radiologist".
- Check the **Stakeholders** list first — the app doesn't stop you
  adding the same person twice.

**How to reach them**
- **Email** must be a proper email address, or left blank.
- **Phone**: their mobile number.
- Tick **Different WhatsApp number?** only if they use another number
  for WhatsApp. Left unticked, their phone number is saved as their
  WhatsApp number too.

**How they feel about Cabio**
- **NPS Score**: a whole number from -100 to 100.
- **Sentiment**: Promoter, Neutral or Detractor.
- Both are optional; fill them in later with **Edit**.

(Removing NPS Score is proposed, pending customer buy-in — Backlog "NPS
field range enforcement…"; drop the NPS line if it goes.)

**After you press Create**
- The contact appears on the **Stakeholders** tab.
- To connect them to an Opportunity, open the Opportunity →
  **Stakeholders** tab → **+ Link**.
- A contact can't be deleted; to correct a mistake, use **Edit** on the
  contact.

Sources (2026-10-26): `Customer360Screen.tsx:981–1006, 1267–1291`;
`account/stakeholder_schemas.py:7–14`; `account/stakeholder_router.py`
(no delete); `account/stakeholder_service.py:27–47` (no duplicate
check); `OpportunityDetailScreen.tsx:861, 970`.

### New Customer pop-up (`popup_newCustomer`, key name settled at build) — agreed 2026-10-26 (Basheer)

Manual checked: A2 "Add a new customer" — covered, except the
exact-same-name refusal (line added 2026-10-26, Basheer).
Manager box: none (Admin, GM and SBU Managers may also pick any zone;
left out — reps use this screen). First entry written to the
sales-friendly word rules above. The pop-up's own "hospital" messages
are in `docs/Customer-Wording-Implementation-Plan.md`.

**Title:** New Customer — Help

**What this screen is for**
Adds a new customer — a hospital, clinic, diagnostic centre, medical
college or dealer — so you can start logging visits, adding contacts and
creating Opportunities for them.

**Check first**
- Search **Account Management** before adding. The customer may already
  be there under a slightly different name.
- If you haven't been given a territory yet, this screen won't open. Ask
  your manager to set one up.

**What to fill in**
- **Name** and **Zone** — you must fill in both. Your own zone is
  already filled in. To pick a different one, type the first two
  letters; you'll only see zones in your own territory.
- **Parent Customer** — the main customer or group, if this customer is
  a branch of it.
- **Payer Behavior** — how reliably they pay: Good, Average, Problematic
  or Unknown.
- **Customer Type** — Multispeciality Hospital, Specialty Hospital,
  Diagnostic Center, Clinic, Dealer, Medical College Hospital,
  Government Hospital or Other.

**If you see "Did you mean …?"**
- A customer with a similar name is already listed in the same zone.
- Press **Use this one instead** to work with the existing customer.
  This is nearly always the right choice.
- Press **Create Anyway** only when it really is a different customer,
  such as another branch in a different town.
- If you change anything after this message, press **Create** again so
  the new details get checked.
- A customer with exactly the same name can't be added twice.

**After you press Create**
- Added from **Account Management**: the new customer's page opens
  straight away.
- Added while creating an Opportunity: you go back to the **New
  Opportunity** screen with the new customer already chosen, so you can
  finish the Opportunity.

Sources (2026-10-26; the file is now `AddCustomerModal.tsx`): `AddHospitalModal.tsx:34–43, 102–128, 150–313`;
`account/service.py:130–137` (no territory; exact same name);
`api/routers/master_data.py:136–150` (zone search: own zones, 2
letters); `CustomerDirectoryScreen.tsx:92–103`;
`QuickLeadModal.tsx:710–715`.
