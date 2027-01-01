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
  time — Basheer, 2026-12-26. **The dropped screens are back by D26.**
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
- D26. **Every screen gets a help text: 38, not 29.** Replaces D22's
  "Dropped 8" (Target & Coverage Planning was already back by D24): the
  other seven, plus Training Videos and Customer with No Activity, now have
  agreed texts in section 7. The 29 are D25's 28 plus `catalogAdmin` —
  Basheer, 2026-12-29

## 1. In plain terms

The user manual and the `?` help button were written on 1 Aug. Since then
about 70 features have been built, so both are out of date. Eight screens
have help that is partly wrong or missing new buttons. Fourteen screens have
no help at all: when a user presses `?` there, nothing happens.

After this work:
- The screens, pages and pop-ups of D22 and D24–D26 have a `?` explaining what each is for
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
     read the screen's code, draft its help (38 in all, D26:
     all agreed 2026-12-29), review it beside that screen's manual
     section and fix both. Agreed text is kept in section 7 of this plan
     until 3b can load it.
     *Docs-batch commits.*
   - **3b. Help table and editor (Build & Test, about 1.5–2 days,
     estimate).** Its own plan and test plan:
     `docs/In-App-Help-Editor-Implementation-Plan.md`; it loads the
     19 texts now in section 7 with the build, Basheer tries them on
     Dev, then the rest are loaded (its steps 1, 4 and 5; D23–D25): all 38
     on Dev since 2026-12-29 (`dd85e16`, `5514c23`, `f3df2fb`); not on UAT.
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

**No longer updated since 2026-12-31 (Basheer):** Dev's Help Pages screen
is the main copy of the wording (`docs/How-Do-I-Page-Implementation-Plan.md`,
D17). What follows is the record of what was first agreed.

Filled screen by screen as Basheer agrees each one; loaded into the help
table at step 3b. Order (2026-10-22): Sales Rep daily screens first
(Account Management, Customer 360, Opportunity Pipeline, Opportunity page, Project
page, Next Actions), then the reports, then the Admin screens (38 in all,
D26). The eight pop-up forms of D14 and D16 join the Sales Rep daily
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
**Reworded 2026-12-29** (Basheer, after two reviews of the 19 texts): shorter
wording and small additions.
**Rewritten as questions 2026-12-29** (Basheer, all 20 texts final; replaces the
rewording above): the first section says what the screen is for, every other
heading is a question staff would ask. On Dev since the
same day.
**The other 9 texts agreed 2026-12-29** (Basheer, after one review): all 29
texts (28 plus `catalogAdmin`) are now in this section.
**Nine more agreed 2026-12-29** (Basheer, after one outside review; D26):
Marketing Lead Queue to Rate Customers, placed after Help Pages. 38 in all.

### Account Management (`customers`) — agreed 2026-12-29 (Basheer)

Manual checked: A2 "Add a new customer" (fixed the same day) and Part B
"Account Management". Manager box: none.

**Title:** Account Management — Help

**What this page is for**
Your list of customers and projects. Start here to find a customer and open its page, to add a customer Cabio hasn't worked with before, or to see the tenders and building projects under way.

**How do I find a customer?**
- On the **Customers** tab, type the name in **Search customers...**. The list changes as you type.
- To see only one zone, pick it in the **Zone** box.
- Press a customer to open its page.
- The list shows 50 customers at a time. If there are more, press **Next** at the bottom.
- The tags under each name show its zone, parent customer, payer behaviour and customer type.

**How do I add a new customer?**
- On the **Customers** tab, press **+ Add**.
- Fill in **Name** and **Zone**. Your own zone is already filled in.
- **Parent Customer**, **Payer Behavior** and **Customer Type** are optional.
- Press **Create**. The new customer's page opens, so you can add an Opportunity or log a visit straight away.

**Why does it ask "Did you mean …?"**
A customer with a similar name is already in the list.
- If it's the same customer, press **Use this one instead** to open it.
- Press **Create Anyway** only if yours really is a different customer.

**Why does it say "No territory assigned yet"?**
You can't add a customer until you have a territory. Ask your manager to set one up for you.

**How do I find a project?**
- Open the **Projects** tab. It lists tenders and building projects, each with its customer, status and owner.
- Type a project or customer name in **Search by project or customer...**.
- Press a project to open its page. You'll find its Overview, Opportunities, Activity and Next Actions there.

**How do I add a project?**
- On the **Projects** tab, press **+ Add**.
- Fill in **Account** (the customer), **Name**, **Status** and **Owner**. **Bid Submission Date** is optional.
- Press **Create**.
- To add an Opportunity to it, open the project and go to its **Opportunities** tab.

Sources (2026-10-22): `DemoApp.tsx:641–700`,
`CustomerDirectoryScreen.tsx:92–152`, `AddHospitalModal.tsx:102–128,
215–313`, `ProjectDirectoryScreen.tsx:316–330, 430, 546–584`.

### Customer 360 (`customer360`) — agreed 2026-12-29 (Basheer)

Manual checked: Part B "A customer's page (Customer 360)" (fixed the
same day: Change Anyway, ↻ Refresh, Different WhatsApp number?,
Reactivation Overdue). Manager box: none (Admin/GM-only Business
Potential notes covered under Overview).

**Title:** Customer 360 — Help

**What this page is for**
Everything Cabio knows about one customer, in one place: your contacts there, visits and calls, next actions, projects, Opportunities and the equipment they already have. Check it before a visit or call, and update it afterwards so the next person sees the full picture.

**What do I see at the top?**
- The customer's name, zone, payment behaviour and Business Potential.
- How many Stakeholders, Projects and Opportunities it has.
- The back arrow takes you back to where you came from.

**How do I see or change the customer's details?**
- Open **Overview**. It shows the zone, Payer Behavior, Business Potential, Customer Type and Parent Customer.
- Branches are listed under **Child Accounts**. Press a parent or branch name to open its page.
- Press **Edit** to change the name, zone, parent, payer behaviour or customer type.
- You can't change Business Potential here. Admin and GM set it on Rate Customers.

**Why does it ask "Did you mean …?" when I change the name?**
A customer with a similar name is already in the list.
- If it's the same customer, press **Use this one instead** to open it.
- Press **Change Anyway** only if yours really is a different customer.

**How do I see past visits and calls, or log a new one?**
- Open **Activity**. The newest is at the top.
- Press **+ Log** to add a visit, call or other activity.
- Press **Comments** under an entry to read the discussion, or **Add comment** to start one.
- Press **↻ Refresh** to load the latest entries.

**What still has to be done for this customer?**
- Open **Next Actions**. **Pending** shows the open ones and **Completed** shows the finished ones.
- When you've done one of yours, press **Mark to complete**.
- Press an Opportunity's name to open it.

**How do I add or change a contact?**
- Open **Stakeholders** and press **+ Add**.
- To correct a contact, press **Edit** next to it. A contact can't be deleted.
- Tick **Different WhatsApp number?** only if their WhatsApp number isn't their phone number.
- **Sentiment** is how they feel about us: Promoter, Neutral or Detractor.
- **NPS Score** is a number from -100 to 100.
- The button next to a contact shows how many Opportunities they are linked to, for example **2 Opportunities**. Press it to see the list, then press one to open it.

**How do I see or add a project?**
- Open **Projects**. It lists the customer's tenders and building projects, with status, owner and bid date.
- Press **+ Add** for a new one, or **Edit** to change one. Press a project to open it.

**How do I see or add an Opportunity?**
- Open **Opportunities**. You see the Active ones first, with stage, status, owner, value and **Win %** (the chance of winning).
- Press **Show All** to include On Hold, Won and Lost. **Show Active Only** takes you back.
- Press **+ Add** for a new one. This customer is already filled in.
- To change one, press it. Its own page opens, and you make the change there.

**What does "Reactivation Overdue" mean?**
The Opportunity is On Hold, and the date to restart it has passed.

**How do I record equipment the customer already has?**
- Open **Installed Base** and press **+ Add**.
- Pick our product. For another company's equipment, tick **Competitor Equipment** and type its name.
- **Department** and **Installation Date** are optional.
- Press **Edit** to change an entry. Another company's equipment is marked **COMPETITOR**.
- This list helps you spot customers who may need an upgrade or service.

Sources (2026-10-22): `Customer360Screen.tsx:83–88, 162–262, 264–417,
475–556, 559–612, 924–978, 996–1000, 1106–1143, 1347–1354`;
`ActivityTimeline.tsx:240–262`; `ActivityCommentThread.tsx:123–176`.

### Opportunity Pipeline (`opportunities`) — agreed 2026-12-29 (Basheer)

Manual checked: Part B "Opportunity Pipeline" (fixed the same day: Kanban/List
switch, Won/Lost/On Hold shown too, listing order, back arrow). Replaces
the old help, which wrongly said cards can be dragged between columns,
listed 7 stages (Payment Pending missing) and named stage and closing-date
filters that don't exist.

**Title:** Opportunity Pipeline — Help

**What this page is for**
All the Opportunities you can see, arranged by stage: your own, those where you share the sale with a colleague, and your team's if you are a manager. To change one, press it to open its page.

**What do Kanban and List do?**
- **Kanban** shows one column for each stage, from Lead to Payment Pending. The number beside a stage is how many Opportunities are in it.
- Press a stage button along the top to jump to that column. This is handy on a phone.
- **List** shows every Opportunity one below the other, with its stage on it. Use it to go through many quickly.

**Which Opportunities come first?**
- High Priority ones, then those with the highest chance of winning.

**What do the tags on an Opportunity mean?**
- **High Priority**: it has passed the Demo stage, or someone marked it High Priority.
- **Reactivation Overdue**: it is On Hold, and the date to restart it has passed.
- Active, On Hold, Won or Lost is its status.
- The amount is its value in Lakhs. The name at the end is the owner.

**How do I find an Opportunity?**
- Type its name or the customer's name in **Search by opportunity or customer...**. Press **×** to clear it.
- To see one person's Opportunities, pick their name in the **Owner** box. People who have left are under **Inactive Owners**.
- To see one zone, pick it in the **Zone** box. The areas inside that zone are included.

**Why do I see only some Opportunities?**
- Check the search, **Owner** and **Zone** boxes. One of them may still be filled in.
- If you came from a report, a line at the top starts with **Showing:** and says what is shown. Press **Clear filter** to see everything, or the back arrow to return to the report.

**Manager box:**
- To see your whole team's Opportunities, leave the **Owner** box on **All Owners**.
- Before a one-to-one, pick that person in the **Owner** box to go through theirs.

Sources (2026-10-23): `OpportunityPipelineScreen.tsx:81–155, 193–264,
399–480, 491–580`; `DemoApp.tsx:726–750`; `opportunity/repository.py:164–279`
(no status filter; High Priority then win probability, BR-OP-15).

### Opportunity page (`opportunityDetail`) — agreed 2026-12-29 (Basheer)

Manual checked: Part B "Opportunity page" and "Splits" — no conflict; the
manual doesn't say who can delete a document. Replaces today's help for
this page. Manager box: none.

**Title:** Opportunity page — Help

**What this page is for**
Everything about one Opportunity: how far the sale has got, what is being sold, who is involved and what happens next. Keep it up to date, because your manager and the reports read from here.

**What do I see at the top?**
- The stage, the status, **Win Prob** (the chance of winning), **Value** in Lakhs and **Owner**.
- **High Priority**: it has passed the Demo stage, or someone marked it High Priority.
- **Reactivation Overdue**: it is On Hold, and the date to restart it has passed.

**How do I change the stage, status, value or dates?**
- Open **Overview** and press **Edit**. You can change the owner there too.
- Overview also shows the PO details, lead source and project. If the Opportunity is On Hold or Lost, it shows the reason.

**Why do I see "Win Probability is 50% or more but there's no expected closure date - add one."?**
- You expect to win, but the Opportunity doesn't say when. Open **Overview**, press **Edit** and fill in **Expected Closure Date**.

**How do I log a visit or call?**
- Open **Activity** and press **+ Log**.
- To read or reply to comments on an entry, open **Comments** under it.

**What still has to be done?**
- Open **Next Actions**. **Pending** shows everyone's open ones and **Completed** shows the finished ones.
- When you've done one of yours, press **Mark to complete**. You can't close a colleague's.

**How do I add the products the customer is buying?**
- Open **Products** and press **+ Add**. If there are products already, press **Edit**.
- Choose **Add Product** or **Add Accessory**, and pick the item.
- Fill in **Qty**, **Price ₹L** and **Disc ₹L** (the discount), and press the add button below them.
- Add any other items the same way, then press **Save**. Nothing is kept until you do.
- The Opportunity's value is then worked out from its products.

**What if the customer is giving us an old machine?**
- Open **Products**, press **+ Add** or **Edit**, and choose **Buyback**.
- Describe the machine, fill in **Credit ₹L**, press **− Add Buyback**, then **Save**. The credit is taken off the total.

**Why do I see "Below your lowest" under the price?**
- After the discount, your price is less than the lowest price set for you on that product. Check the price and discount.
- It is only a warning. You can still save.

**Why can't I change the products?**
- The Opportunity is Won or Lost. Ask the General Manager or Admin to change them.

**How do I share the credit with a colleague?**
- Open **Splits** and press **+ Add** or **Edit**.
- Pick the colleague, fill in **Split %** and press **+ Add Contributor**. Then press **Save**.
- If you see "Splits must total 100%", change the percentages until they add up to 100.

**Why can't I change the split?**
- Only the owner, the owner's managers, the General Manager or Admin can change it.
- Once the Opportunity is Won, only the General Manager can. Once it is Lost, nobody can.

**How do I add the doctors and other contacts involved?**
- Open **Stakeholders**, press **+ Link** and pick the contact. If the contact isn't in the list, add them on the customer's page first.
- **Influence Level** is how much say they have. **Decision Role** is their part in the decision, for example "Approver".
- To change these later, press **Edit** next to the contact.
- Press **×** to take a contact off this Opportunity. They stay on the customer's page.

**How do I add a PO copy, quote or photo?**
- Open **Documents** and press **+ Add**. The file must be a PNG, JPEG or PDF of up to 4 MB.
- Press the eye button to open a file.
- Press **×** to delete one. You will be asked to confirm, as this can't be undone. Only the owner, the General Manager or Admin can delete.

Sources (2026-12-26, `1729954`): `OpportunityDetailScreen.tsx:94–102,
204–1226, 1783–1925`; `OpportunityItemAddRow.tsx:77–159`;
`ProductPriceNote.tsx:25–60`; `ReminderRow.tsx:70–87`;
`opportunity/service.py:841–855, 977–1006`; `document/service.py:111–124`.

### Project page (`projectDetail`) — agreed 2026-12-29 (Basheer)

Manual checked: Part B "Projects" tab — no conflict. Replaces today's help
for this page, which has no Next Actions and says Edit on an Opportunity
updates it without leaving the page (it opens the Opportunity's page).
Manager box: none.

**Title:** Project page — Help

**What this page is for**
One tender or building project at a customer, with all its Opportunities. Use it to see how the whole project is going.

**How do I change the project's name, status or bid date?**
- Press **Edit** at the top. You can change the owner there too.
- The customer can't be changed.

**How do I add an Opportunity to this project?**
- Open **Opportunities** and press **+ Add**. The customer and project are already filled in.
- To open an Opportunity that is already there, press it.

**How do I log a visit or call about the project?**
- Open **Activity** and press **+ Log**.

**Why can't I find an activity here?**
- It may have been logged on one of the project's Opportunities. Open that Opportunity's page and look under **Activity**.

**What still has to be done?**
- Open **Next Actions**. It shows everyone's next actions on this project and on its Opportunities.
- **Pending** shows the open ones and **Completed** shows the finished ones.
- When you've done one of yours, press **Mark to complete**. You can't close a colleague's.

Sources (2026-12-26, `dd7cd60`): `ProjectDirectoryScreen.tsx:24–240,
419–475`; `NextActionsPanel.tsx`; `ActivityTimeline.tsx:155–165`;
`activity/repository.py:133–153, 494–523`.

### Next Actions (`nextActions`) — agreed 2026-12-29 (Basheer)

Manual checked: Part A "Finish a next action" and Part B "Next Actions" —
no conflict. Replaces today's help for this page. Manager box: none.

**Title:** Next Actions — Help

**What this page is for**
Your own to-do list: every next action given to you, across all your customers. Check it each morning.

**What do I have to do today?**
- **Pending** shows your open next actions, with the earliest due date first.
- **Overdue** in red means it was due on an earlier day. One due today is not overdue yet.
- Press the customer's or Opportunity's name to open its page.

**How do I close a next action?**
- Press **Mark to complete**.
- Write what was done, then set the follow-up and its due date.
- If the Opportunity is Won or Lost, you can leave the follow-up empty.

**Why can't I find a next action?**
- Check **Due from** and **Due to**. Only next actions due between those dates are shown. Clear both dates to see everything.
- It may be finished already. Press **Completed** to see finished ones, latest first, with what was done.
- It may be a colleague's. This page shows only yours.

**Where can I see a colleague's next actions?**
- Open the customer's, project's or Opportunity's page, then its **Next Actions** tab.
- You can read them there, but only your colleague can close them.

Sources (2026-12-26, `dd7cd60`): `NextActionsScreen.tsx:24–141`;
`ReminderRow.tsx:7–147`; `activity/repository.py:283–291, 418–439`;
`activity/router.py:213–230`.

### My Work (`myWork`) — agreed 2026-12-29 (Basheer)

One section only; the "What this page is for" opening is left out on
purpose (D24).

**Title:** My Work — Help

**How do I learn this screen?**
Open **Training Videos** in the menu and watch **My Work for Sales Staff**.

**Manager box:**
Watch **My Work for Managers**.

Sources (2026-12-28): titles in `backend/app/domains/training/videos.py`.

### Target & Coverage Planning (`targetPlanning`) — agreed 2026-12-29 (Basheer)

One section only, as My Work.

**Title:** Target & Coverage Planning — Help

**How do I learn this screen?**
Open **Training Videos** in the menu and watch these two:
- **Your target for the quarter**
- **Plan your quarter for Sales Staff**

**Manager box:**
Watch **Plan your quarter for Managers**.

Sources (2026-12-28): titles in `backend/app/domains/training/videos.py`.

### Product Catalog (`catalog`) — agreed 2026-12-29 (Basheer)

Manual checked: Part A4 "Maintain the product catalogue", Part B "Product
Catalog" (no conflict).

**Title:** Product Catalog — Help

**What this page is for**
Every product Cabio sells, in both SBUs. Use it to check a product's details and price, or to open a brochure or video for a customer.

**How do I find a product?**
- Type the product, brand or SBU in the search box.
- Press **Imaging** or **Critical Care** to see only that SBU's products, or **All** for both.
- Press a product to open it.

**How do I check the price?**
- Open the product and look under **Prices**. You see the full price and the lowest price for your role.
- If a price is missing, it hasn't been entered yet.

**Can I sell below my lowest price?**
- The Opportunity shows a warning, but you can still save.

**Where are the brochures and videos?**
- Open the product and look under **Collateral Links**. Press one to open it.

**Why can't I add a product to my Opportunity?**
- You can look at both SBUs' products here, but an Opportunity takes only its own SBU's products.

No manager box: what only Admin and General Manager can do is in the text
below (help editor plan D16).

Sources (2026-12-28): `ProductCatalogScreen.tsx`, `productPrices.ts`;
BR-CAT-01, 04, 05, 06, 07.

### Product Catalog (Admin and GM) (`catalogAdmin`) — agreed 2026-12-29 (Basheer)

Sent to Admin and General Manager only; their `?` panel on Product Catalog
shows it below the help above. Not in the first load, so the second load
adds it where it is missing (UAT).

**Title:** Product Catalog (Admin and GM) — Help

**How do I add or change a product?**
- Press **+ Add** for a new one. To change one, open it and press **Edit**.
- Each model can have only one active product.

**What if the brand, model or category isn't in the list?**
- Add it on the same screen, for example with **+ Add new brand**.
- Check the spelling first. It can't be corrected on this screen.

**How do I fill in the prices?**
- Enter them in ₹ Lakhs.
- Fill in all three lowest prices or none. If you fill them in, the full price is needed too.
- Each price must be the same as or below the one before it, in this order: Full, Rep's, Area Manager's, CEO's, Cost.

**What happens when I enter the cost?**
- The first time, it is also filled in on that product's Won sales that had no cost. The Margin Report uses it.

**How do I add a brochure or video?**
- Open the product, press **+ Add Link**, fill in the boxes and press **Add Link**.
- If you remove a link, you can't get it back.

**What happens when I deactivate a product?**
- It can't be picked for new Opportunity products or marketing leads. Those already using it carry on as before.
- You see how many are using it before you confirm.

**How do I bring a product back?**
- Press **Show inactive**, then **Reactivate**. It won't work if the same model already has another active product.

Sources (2026-12-29): the manager box drafted 2026-12-28 for `catalog`,
split under headings.

### User Directory (`users`) — agreed 2026-12-29 (Basheer)

Manual checked: Part A4 "Manage users" and "Hand over a person's work",
Part B "Administration" (no conflict). Admin and General Manager only.
Manager box: none.

**Title:** User Directory — Help

**What this page is for**
Everyone who uses Sales OS, with their role, SBU, zones and manager. These decide what each person can see and do, so keep them correct.

**How do I add a new person?**
- Their sign-in must be created in Supabase first. Copy the ID it gives.
- Press **Add User** and paste the ID in **Supabase User UUID**.
- Fill in their name, role, SBU, zone and manager, then press **Create**.

**How do I change someone's details?**
- Press their name, make the change and press **Save**.

**Why can't I see the SBU box?**
- Admin, General Manager and Marketing User don't belong to one SBU. Everyone else needs one.

**What if a person covers more than one zone?**
- Put their main zone in **Zone**, then press **+ Add another zone** for each of the others.

**Who can I pick as their manager?**
- Someone from the same SBU, or an Admin or General Manager.

**What should I do before changing someone's SBU?**
- Move their open Opportunities to a person in the old SBU first. The app doesn't check this for you.

**How do I hand over a person's work?**
- Press 📤 next to their name and pick who takes it under **Hand over to**.
- Untick anything that should stay with them.
- For **Customer-level next actions**, choose **All**, **Only overdue**, **Only not yet due** or **None**.
- Check the list in the blue box, then press **Move**. This can't be undone.

**What moves and what stays?**
- Open Opportunities, open projects, open marketing leads and next actions can move.
- Past visits and calls, Won and Lost Opportunities, completed projects and targets stay with the person.

**Can work go to someone in the other SBU?**
- No. But an Admin or General Manager can take work from both.

**What do I do when someone leaves?**
- Hand over their work first. Deactivating them doesn't move it.
- Then press 🚫 next to their name. You see the open work they still have before you confirm.
- They can't sign in after that, or be picked for new work.

**How do I bring someone back?**
- Press **Show Inactive**, then ↩️ next to their name. It happens at once.

Sources (2026-12-28): `UserDirectoryScreen.tsx`, `HandOverWorkDialog.tsx`,
`organization/service.py`, `api/dependencies.py:28`; BR-ORG-01 to 05.

### Insights Dashboard (`insights`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: Part B "Insights Dashboard", no conflict. Manager box: yes.

**Title:** Insights Dashboard — Help

**What this page is for**
How you are doing against your target, and what your open Opportunities are worth. Look here at the start of the week to see where you stand. All amounts are in ₹ Lakhs.

**How do I see how I am doing against my target?**
- Open **Target vs Actuals**. It is the first tab.
- Under **View**, choose **Quarter** or **Year**. Use the arrows to move to another quarter or year.
- **Target** is the target set for you. **Won (paid)** is what you have won in that period.
- In the **Quarter** view, **Won %** shows how much of your plan you have won. In the **Year** view, it shows how much of your target so far you have won.

**What is the difference between "PO received" and "Won (paid)"?**
- **PO received** counts Opportunities whose purchase order is dated in that period.
- **Won (paid)** counts Opportunities marked Won in that period.

**Why does it say "No approved plan"?**
Your plan for that quarter is not started, still a draft, or was rejected. Open **Target & Coverage Planning** and send it for approval. Once you send it, your plan is counted, even before it is approved.

**Why is my purchase order not counted?**
The PO date may be missing. If a note says some Opportunities have no PO date, open yours and fill it in.

**How do I see which customers and brands my figures come from?**
- In the **Quarter** view, press your name.
- **By customer** and **By brand** show what you planned and what you have won.
- The back arrow takes you back. Names can't be pressed in the **Year** view.

**What does the Year view show?**
- The financial year, April to March, added up so far.
- For 2026-27, counting starts from October–December 2026.

**What do the two figures on the Pipeline tab mean?**
- **Active Pipeline Value** is the total value of your Active Opportunities.
- **Weighted Forecast** also takes the chance of winning into account. ₹10 Lakhs with a 60% chance counts as ₹6 Lakhs.
- On Hold, Won and Lost Opportunities are not counted.

**Can I see the pipeline in another way?**
- Yes. Use the drop-down to group it by Stage, Rep, SBU, Zone, Product or Brand.
- The bars here can't be pressed. To see the Opportunities behind a bar, open **Pipeline Report**.

**Manager box:**
- **Target vs Actuals** lists your people under you. Your own row shows the team's Won, with your own beside it. Press a name to see that person's customers and brands.
- In the Company, SBU and **Your team** rows, **Won %** is always measured against the target, not the plan.
- If an Opportunity is shared, an Area Manager's total counts only their team members' shares.
- **Team Activity** shows how many activities each person logged in the last 30 days. Manager Notes are not counted, and a person with none is not listed.
- **Overdue** shows each person's next actions that are due today or earlier, and their Active Opportunities past the closing date. Press a red figure to open that person's My Work. **Back to Insights** brings you back.
- On **Overdue**, use **Sort by** to change the order. **Inactive account** means the person can no longer sign in but still has open work.
- Admin and GM can also choose the **SBU** and see a Company row.

Sources (2026-12-29): `InsightsDashboardScreen.tsx`; `TargetVsActualsSection.tsx`;
`TargetVsActualsYear.tsx`; `planning/service.py:1391–1441, 1513, 1559`
(Won %: people against plan in the quarter, target in the year; Company,
SBU and team rows always against target).

### Pipeline Report (`pipelineReport`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: Part B "Reports", no conflict. Manager box: yes.

**Title:** Pipeline Report — Help

**What this page is for**
What your Active Opportunities are worth, grouped the way you want, with the list behind every bar. All amounts are in ₹ Lakhs.

**What do the two figures at the top mean?**
- **Active Pipeline Value** is the total value of your Active Opportunities.
- **Weighted Forecast** also takes the chance of winning into account. ₹10 Lakhs with a 60% chance counts as ₹6 Lakhs.
- On Hold, Won and Lost Opportunities are not counted.

**How do I change the grouping?**
- Use the drop-down. You can choose Product, Brand, Stage, Rep, SBU or Zone.
- Each bar shows the value, the weighted value and the number of Opportunities.

**How do I see the Opportunities behind a bar?**
- Press the bar, then press an Opportunity to open it.
- The back arrow takes you back to the bars.

**Why don't the bars add up to the number of Opportunities?**
An Opportunity with two products is counted once under each product. The figures at the top count its value only once.

**What is the "Trade-Ins / Returns" row?**
Old equipment we take back from customers. Its value is deducted from the total.

**What is the "No products yet" row?**
Opportunities with no products added, so their value shows as 0. Open them and add the products.

**Why does one zone include another zone's figures?**
Some zones have smaller zones under them. The bigger zone's figures include those.

**Whose Opportunities do I see?**
Your own.

**Manager box:**
- You also see your team's Opportunities. Admin and GM see everyone's.
- Choose **Rep** to compare people, or **Stage** to see where Opportunities are held up.

Sources (2026-12-29): `PipelineReportScreen.tsx`.

### Sales Report (`salesReport`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: Part B "Reports", no conflict. Manager box: yes.

**Title:** Sales Report — Help

**What this page is for**
What you have won in a month, a quarter or since the start, and how often you win. All amounts are in ₹ Lakhs.

**How do I choose the dates?**
- Use **Period**: **This Month**, **This Quarter** or **All Time**. The dates are shown beside it.
- An Opportunity is counted by the date it was closed.

**What do the four figures at the top mean?**
- **Revenue Won** is the total value of the Opportunities you won.
- **Opportunities Won** is how many you won.
- **Win Rate** is how many you won out of all that were won or lost. With 3 won and 1 lost, it is 75%.
- **Avg Opportunity Size** is the average value of one you won.

**How do I see my sales by product, brand or zone?**
- Use **Group by**: Rep, Zone, SBU, Product or Brand.
- Press a bar to see the Won Opportunities behind it, for the same dates.

**What is the "Trade-Ins / Returns" row?**
Old equipment we took back from customers. Its value is deducted from the sales.

**Why is a Won Opportunity missing?**
- It may have been closed on a date outside the period you chose. Try **All Time**.
- It may have no products. Opportunities without products are not counted here.

**Whose sales do I see?**
Your own.

**Manager box:**
- You also see your team's sales. Admin and GM see everyone's.
- Keep **Group by** on **Rep** to compare people.

Sources (2026-12-29): `SalesReportScreen.tsx`.

### Sales Loss Report (`salesLossReport`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: Part B "Reports", no conflict. Manager box: yes.

**Title:** Sales Loss Report — Help

**What this page is for**
Which Opportunities were lost, why, and to whom. Use it to learn what to do differently next time.

**How do I choose what to see?**
- **Period** is **This Month**, **This Quarter** or **All Time**, by the date the Opportunity was closed.
- **Zone** includes any smaller zones under it.
- **Loss Reason** shows only one reason.
- On a phone, press **Filters** to find these. The **Showing** line tells you what is chosen.

**What does the Summary tab show?**
- **By Loss Reason**: how many were lost for each reason, and their value.
- **By Competitor**: which companies we lost to.
- Press a row to see only those Opportunities in **Details**. Press × on the tag to see all of them again.

**What does the Details tab show?**
- Each lost Opportunity, newest first, with the stage it was lost at, the reason, the competitor and the value.
- Press one to open it.

**Why is the competitor blank?**
The competitor shows only when the loss reason is Competitor Won.

**Why does the value show "—"?**
No value was entered for that Opportunity. If it had no products, the report uses its indicative value.

**What does "No reason" mean?**
The Opportunity was marked Lost without a loss reason.

**Whose Opportunities do I see?**
Your own.

**Manager box:**
- You also see your team's lost Opportunities. Use **Owner** to see one person's. People who can no longer sign in are under Inactive Owners at the bottom of that list.
- Admin and GM see everyone's, and can also choose the **SBU**.
- Look at **Stage lost at** in **Details**. Losses at a late stage are the ones to discuss first.

Sources (2026-12-29): `SalesLossReportScreen.tsx`.

### Margin Report (`marginReport`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: Part B "Reports", no conflict. Manager box: none.

**Title:** Margin Report — Help

**What this page is for**
What Cabio earned on Won Opportunities: the selling price, the cost and the margin between them. Only Admin and GM can see this page. All amounts are in ₹ Lakhs.

**How do I choose what to see?**
- **Period** is **This Month**, **This Quarter** or **All Time**, by the date the Opportunity was closed.
- **Group by** is Product, Brand, SBU, Zone or Rep.

**What do the columns mean?**
- **Sold for** is the selling price.
- **Cost** is what the products cost Cabio.
- **Margin** is Sold for minus Cost.
- **Margin %** is the margin as a part of the selling price. Sold for ₹10 Lakhs at a cost of ₹8 Lakhs is 20%.
- A loss is in red with a minus sign.

**Which cost is used?**
The cost saved on the sale when it was won. Changing a cost in Product Catalog later doesn't change that sale.

**What does "cost filled in later" mean?**
The product had no cost when the sale was won. It was added afterwards.

**How do I see the sales behind a row?**
Press the row. You see its Won Opportunities for the same period, including any with no cost entered.

**What is "No cost entered — not in the margin"?**
- These products were sold, but we don't have their cost. They are left out of the margin.
- Press one to see its sales.
- To fix it, enter the product's cost in Product Catalog. The first cost you enter also fills in its Won sales that have none.

**Are trade-ins included?**
No. A line on the page shows their value, but they are not in the margin.

Sources (2026-12-29): `MarginReportScreen.tsx`.

### Product Performance (`productPerformance`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: Part B "Reports", no conflict. Manager box: yes.

**Title:** Product Performance — Help

**What this page is for**
How each product, brand or SBU is selling: how many were sold, for how much, and how often we win or lose with it. Amounts are in ₹ Lakhs.

**How do I choose what to see?**
Use the box at the top: **By Product**, **By Brand** or **By SBU**.

**What do the figures mean?**
- **Qty Sold (Won)** is the number of units in Won Opportunities.
- **Revenue (Won)** is what they were sold for.
- **Avg Selling Price** is the average price of one unit.
- **All Opportunities** counts every Opportunity with that product: Active, On Hold, Won and Lost.
- **Won** and **Lost** show how many of them were won and lost.

**How do I see the Opportunities behind a figure?**
Press **All Opportunities**, **Won** or **Lost**. The first three figures can't be pressed.

**Which dates does it cover?**
Everything since the start. You can't choose a period here. For a month or quarter, use **Sales Report** and group it by Product.

**Are trade-ins included?**
No. Old equipment taken back is not counted here, so the revenue can be higher than in Sales Report.

**Whose Opportunities are counted?**
Your own.

**Manager box:**
- Your team's Opportunities are counted too. Admin and GM see everyone's.
- A product with many Opportunities but few Won is worth discussing with your team. Sales Loss Report shows the reasons.

Sources (2026-12-29): `ProductPerformanceReportScreen.tsx`.

### Brand Target Tracking (`brandTargetTracking`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: Part B "Administration", no conflict. Manager box: none.

**Title:** Brand Target Tracking — Help

**What this page is for**
Set each brand's yearly target and see how the team is doing against it, quarter by quarter. Only Admin and GM can see this page. All amounts are in ₹ Lakhs.

**Where do I start?**
- Choose the year with the arrows, and the **SBU**.
- Fill in the **Seasonal pattern** first, then set each brand's target.

**What is the seasonal pattern?**
- How the year's sales are usually spread over the four quarters.
- Enter a percentage for each quarter. Together they must be 100%, or **Save pattern** can't be pressed.
- If you change it later, the brands that follow it are worked out again.

**How do I set a brand's target?**
- Press **Set target** next to the brand.
- Choose the month its year starts in under **Year starts in**.
- Enter **Brand's own yearly figure**, the target the brand gave us.
- Enter **Stretch (%)** if we want to aim higher. **Stretched target** shows the result.
- Tick **This brand has its own seasonal pattern** only if it differs from the SBU's.
- Press **Save**.

**Can I change the month a brand's year starts?**
No, not after the first save. That is why the app asks you to confirm it. Press **Go back** if the month is wrong.

**How do I change a yearly target later?**
Press **Revise**. Only the current quarter and later ones change. Quarters that have ended keep their targets.

**What do I see when I open a brand?**
Press the arrow beside it. For each quarter you see:
- **Target**: our target, including the stretch.
- **Brands Billing to Cabio**: for information only. You can't change it here.
- **Team committed**: the total from plans waiting for approval or approved.
- **Gap**: how much of the target the team has not yet planned. Green means they have planned more than the target.
- **Won (paid)**: what has been won. It shows a dash for quarters before October–December 2026.

**How do I change only one quarter?**
- Press **Change** next to it. It is then marked "changed by hand".
- It keeps that figure even if you change the yearly target or the pattern.
- The other quarters are not adjusted, so check that the year still adds up.

**Where is the SBU's target?**
You don't enter it. It is the total of its brands' targets, and Insights Dashboard compares the SBU's sales with it.

Sources (2026-12-29): `BrandTargetTrackingScreen.tsx`.

### Marketing Leads (`marketingLeads`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: A5 "Marketing User", no conflict. Manager box: none.

**Title:** Marketing Leads — Help

**What this page is for**
Pass on people and companies who showed interest, for example at a conference, to the right salesperson. You can then see what happened to each lead.

**How do I add a lead?**
- Press **+ New Marketing Lead**.
- Choose the **Account**, the **SBU** and the **Lead Source**.
- In **Assign To**, choose the salesperson who should follow it up.
- Write what they are interested in under **Note**, then press **Create**.

**What if the customer is not in the list?**
Leave **Account** blank. Write the customer's name, place and phone number in **Note**.

**Why can't I choose a product or a person?**
Choose the **SBU** first. If you change the SBU later, choose the product and person again.

**When do I fill in Event Name?**
The box appears only when the lead source is a conference. Enter the name of the event.

**What happens after I press Create?**
The salesperson gets a notification and sees the lead in their Marketing Lead Queue.

**What do the tags mean?**
- **NEW**: the salesperson has not seen it yet.
- **SEEN**: they have seen it.
- **CONVERTED**: it is now an Opportunity.
- **DISCARDED**: it will not be followed up. The reason is shown.

**How do I ask about a lead or add something to it?**
Press **Add comment** or **Comments** under the lead, type your message and press **Post**.

**Can I change or delete a lead?**
No. If something is wrong, add a comment so the salesperson knows.

**Whose leads do I see?**
Only the ones you added.

Sources (2026-12-29): `MarketingLeadEntryScreen.tsx`; `MarketingLeadCommentThread.tsx`.

### Help Pages (`helpPages`) — agreed 2026-12-29 (Basheer)

New text. Manual: no section yet (the screen is not on UAT). Manager box: none.

**Title:** Help Pages — Help

**What this page is for**
Write and change the help people see when they press **?** on a screen. Only Admin and GM can open this page.

**How do I change the help for a screen?**
- Find the screen in the list and press **Edit**.
- Make your changes, then press **Preview** to see how they will look.
- Press **Save**.

**What does "No help yet" mean?**
Nobody has written help for that screen. Press **Add** to write it.

**How do I add, move or remove a section?**
- Press **Add section** for a new one. It needs both a heading and text.
- Use **Move up** and **Move down** to change the order.
- Press **Remove** to take one out.

**How will people see the sections?**
- The first section is always open. Use it to say what the screen is for. In Product Catalog (Admin and GM), all sections stay closed, as they come after the general Product Catalog help.
- The others show only their headings, and open when pressed. So write each heading as a question people would ask.

**How do I make words bold or add bullet points?**
- For bold, type two stars before the words and two stars after them.
- For a bullet point, start the line with a dash and a space.

**What is "Tip for managers"?**
Extra help for managers. It shows at the end under "If you're a Manager". You can leave it blank.

**How long can the help be?**
Up to 20 sections. A heading can have 100 characters, and the text of a section 2,000.

**How do I leave without saving?**
Press **Cancel** or **Back to the list**. Your changes are not kept.

**What if someone else changed the same help?**
You see a warning. Press **Save** again to replace their version with yours, or **Cancel** to keep theirs.

**Who sees the help?**
Everyone who can open that screen. Help for screens that only Admin and GM use goes only to them

Sources (2026-12-29): `HelpPagesScreen.tsx`; `help/service.py`. Two answers corrected by Basheer on Dev, 2026-12-29.

### Marketing Lead Queue (`marketingLeadQueue`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: no conflict. Manager box: yes.

**Title:** Marketing Lead Queue — Help

**What this page is for**
Leads that marketing has passed to you. Turn each one into an Opportunity, or discard it with a reason.

**How do I turn a lead into an Opportunity?**
- Press **Convert**. The New Opportunity form opens, with the marketing lead's details in a green box.
- Fill in the rest and save. The lead is then marked **CONVERTED**.
- If you close the form without saving, the lead stays in your queue.

**What if the lead says "Unknown account"?**
Marketing did not choose a customer. Read the note for the name, then choose or add the customer in the New Opportunity form.

**When should I discard a lead?**
When it will not be followed up, for example a duplicate. Press **Discard**, type the **Reason** and press **Discard** again. Marketing can see the reason.

**Can I undo Convert or Discard?**
No.

**How do I ask marketing about a lead?**
Press **Add comment** or **Comments** under the lead, type your message and press **Post**.

**Where did my lead go?**
Once you convert or discard it, it moves to **Team Marketing Leads**, lower on the page. If it is not there, a manager may have given it to someone else.

**What do the tags mean?**
- **NEW**: the salesperson has not seen it yet.
- **SEEN**: they have seen it.
- **CONVERTED**: it is now an Opportunity.
- **DISCARDED**: it will not be followed up.

**Manager box:**
- **Team Marketing Leads** also shows your team's leads. You can convert or discard one for them.
- Press **Reassign** to give a lead to someone else, for example when a person is on leave. They get a notification.
- An Area Manager can reassign only to people who report to them.
- Look for leads that stay **NEW** or **SEEN** for many days.

Sources (2026-12-29): `MarketingLeadReviewQueueScreen.tsx`; `MarketingLeadDiscardModal.tsx`; `MarketingLeadCommentThread.tsx`.

### Training Videos (`trainingVideos`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: no section on this screen. Manager box: yes.

**Title:** Training Videos — Help

**What this page is for**
Short videos that show how to use the app. Names and figures in them are examples only.

**How do I watch a video?**
- Press its title and wait for it to load.
- Press **▶ Play**. It opens in full screen where your phone or browser allows it.
- Press **Close** to go back to the list.

**What if a video doesn't load?**
Check your internet connection and press **Try again**.

**Why did the video stop?**
It stops when you leave this page. Open the page again to watch it.

**Manager box:**
Videos tagged **Managers** are for managers only. Your team does not see them.

Sources (2026-12-29): `TrainingVideosScreen.tsx`; `training/videos.py`.

### Daily Activity Report (`dailyActivity`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: no conflict. Manager box: yes.

**Title:** Daily Activity Report — Help

**What this page is for**
Everything logged for one day: visits, calls, meetings, notes and other activities, with the latest first.

**How do I see another day?**
Change the **Date**. The page opens on today.

**What does each entry show?**
The type of activity, the time, the customer, the Opportunity or project if there is one, who logged it and what they wrote.

**How do I open the customer or Opportunity?**
Press its name.

**Why is there "—" instead of a customer?**
The activity is not about a customer, for example a training.

**Why is my activity not here?**
Check the **Date**. An activity shows under its own date, not the day you typed it in.

**Whose activities do I see?**
Your own.

**Manager box:**
- You also see your team's activities. Choose a name in **Team Member** to see one person's.
- Admin and GM see everyone's.
- "No activity logged on this day." for one person may mean leave, or that they have not entered their work yet. Ask before you assume.

Sources (2026-12-29): `DailyActivityReportScreen.tsx`.

### Stagnant Opportunities (`stagnantOpportunities`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: no conflict. Manager box: yes.

**Title:** Stagnant Opportunities — Help

**What this page is for**
Active Opportunities that nobody has visited, called, met or emailed for many days. Use it to decide whom to contact next.

**How do I change the number of days?**
Type it in **Not visited for (days)**. It starts at 30.

**What takes an Opportunity off this list?**
Logging a visit, call, meeting or email on that Opportunity. A note does not.

**I visited the customer. Why is it still here?**
The visit was probably logged on the customer only, or on another Opportunity. Choose the Opportunity when you log an activity.

**What does "last touched" mean?**
The date of the last visit, call, meeting or email. If there was none, it is the date the Opportunity was created.

**What do the colours mean?**
Red means the Opportunity has been idle for at least one and a half times the days you typed. With 30 days, that is 45 or more.

**Why is an On Hold Opportunity not here?**
Only Active ones are listed. See Opportunities On Hold.

**Whose Opportunities do I see?**
Your own. The longest idle is first. Press one to open it.

**Manager box:**
- You also see your team's. Use **Rep** to see one person's.
- Admin and GM see everyone's.
- For each red one, ask what the next step is. If there is none, consider On Hold or Lost.

Sources (2026-12-29): `StagnantOpportunitiesReportScreen.tsx`; BR-OP-20.

### Customer with No Activity (`noActivityCustomers`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: no conflict. Manager box: yes.

**Title:** Customer with No Activity — Help

**What this page is for**
Customers in your zones that your SBU has not contacted for 90 days or more, or has never contacted.

**What do the two numbers mean?**
- **Gone quiet**: the last contact was 90 or more days ago.
- **Never contacted**: no contact has been logged yet.

**What counts as contact?**
A visit, call, meeting or email logged by anyone in your SBU. A visit by the other SBU does not count, and neither does a note.

**How do I take a customer off the list?**
Contact them and log the visit, call, meeting or email.

**What does the table show?**
The last activity and who logged it, the days silent, and how many Active Opportunities and installed assets the customer has. Press the customer's name to open it.

**How do I find one customer?**
Type the name in **Search customers...**. If you see the **Zone** box, you can also choose a zone. It includes the smaller zones under it.

**Can I change the 90 days?**
No, it is fixed.

**Manager box:**
- An Area Manager also sees the customers in their team's zones. An SBU Manager sees all zones.
- Use **Rep** to see the list for one person's zones.
- For Admin and GM, contact by either SBU counts, unless they choose a **Rep**.
- Start with customers that have Active Opportunities or installed assets but have gone quiet.

Sources (2026-12-29): `NoActivityCustomersReportScreen.tsx`; `reporting/service.py`.

### Opportunities On Hold (`opportunitiesOnHold`) — agreed 2026-12-29 (Basheer)

New text. Manual checked: no conflict. Manager box: yes.

**Title:** Opportunities On Hold — Help

**What this page is for**
All Opportunities that are On Hold, why, and when each should restart. The longest on hold is first.

**What does each line show?**
The customer, owner, stage, hold reason, the date it should restart (**Reactivates**) and the days on hold.

**Does an Opportunity restart by itself on that date?**
No. It stays On Hold until someone changes it.

**How do I restart one?**
Press it to open it, then edit it and set **Status** back to Active.

**What if the customer needs more time?**
Open the Opportunity, edit it and choose a later **Reactivation Date**.

**How do I put an Opportunity On Hold?**
Not from this page. Open the Opportunity and change its **Status**.

**Whose Opportunities do I see?**
Your own.

**Manager box:**
- You also see your team's. Admin and GM see everyone's.
- Look for lines where the **Reactivates** date has passed. Ask the owner to restart it, choose a new date or mark it Lost.

Sources (2026-12-29): `OpportunitiesOnHoldReportScreen.tsx`.

### Territory Map (`territories`) — agreed 2026-12-29 (Basheer)

New text, for Admin and GM only. Manual checked: "Manage zones" and
"Administration"; the Refresh Territory Visibility lines corrected the same
day. Manager box: none.

**Title:** Territory Map — Help

**What this page is for**
The list of zones and the smaller zones inside them. Zones decide where each customer belongs and which area each person covers.

**How do I see the smaller zones?**
Press ▶ next to a zone.

**How do I see who covers each zone?**
Press **Show Coverage**. Names and roles appear under each zone. Press **Hide Coverage** to remove them.

**How do I add a zone?**
- Press ➕ next to the zone it belongs under, or press **Add Zone** and choose the **Parent Zone**.
- Type the **Zone Name**, choose a **Zone Level** if you use one, and press **Create**.
- Tick **This is a top-level zone (no parent)** only if it belongs under no other zone.

**It says the name already exists. What do I do?**
- If it exists under another zone, this is only a warning. Check that it is not the same place added twice.
- Two zones under the same parent can't have the same name.

**How do I rename or move a zone?**
Press ✏️, change the name or **Parent Zone**, and press **Save**. Moving a zone can change which customers people see.

**What happens when I deactivate a zone?**
- Press 🚫. The app shows how many customers and people are in it.
- They carry on as before, but the zone can't be chosen for anything new.
- Press ↩️ to bring it back.

**Can I delete a zone?**
No. Deactivate it instead.

**How do I give a person a zone?**
Do that in User Directory.

**When do I press Refresh Territory Visibility?**
Rarely. The app does this itself when you add or move a zone. Press it if someone can't see customers in a zone they hold.

Sources (2026-12-29): `TerritoryAdminScreen.tsx`; `reference/service.py`.

### Audit Log (`auditLog`) — agreed 2026-12-29 (Basheer)

New text, for Admin and GM only. Manual checked: "Administration", no
conflict. Manager box: none.

**Title:** Audit Log — Help

**What this page is for**
Who added, changed or removed something in the app, and when. Use it to find out how a record came to be the way it is.

**How do I find a change?**
- Choose the type of record in **All Tables**. Customers are under **Account**.
- Choose Added, Changed or Removed in **What happened**.
- Set **From** and **To** for the dates.

**How do I read a change?**
Each line shows the old value, an arrow, then the new value in bold. Some field names look technical because they are the app's own names.

**How do I see everything in an added or removed record?**
Press **Show all fields** on that entry. The button also shows the number of fields.

**How do I open the record?**
Press the name of the customer or Opportunity. Other records can't be opened from here.

**What does "Direct database access (no logged-in user)" mean?**
The change was not made by someone using the app. It was made directly in the database, for example during a data correction.

**Are visits and calls recorded here?**
No. See the Daily Activity Report for those.

**Can I undo a change from here?**
No. Open the record and correct it. The correction is also recorded.

Sources (2026-12-29): `AuditLogScreen.tsx`.

### Rate Customers (`rateCustomers`) — agreed 2026-12-29 (Basheer)

New text, for Admin and GM only. Manual checked: "Rate customers", no
conflict. Manager box: none.

**Title:** Rate Customers — Help

**What this page is for**
Rate how much business each customer could bring: High, Medium or Low. The page opens with customers not rated yet.

**How do I rate a customer?**
- Choose the rating in **Business Potential**.
- If you like, write why in **Why this rating?**
- Press **Save** on that row. Each row is saved separately.

**Why did the customer disappear after I saved?**
The list shows only customers not rated yet. Choose **All ratings** in **Rating** to see everyone.

**How do I change a rating?**
Choose **All ratings**, search for the customer, change the rating and press **Save**.

**How do I find customers in one area?**
Choose a **Zone**. The list shows only customers not rated yet. To see rated ones too, choose **All ratings** in **Rating**.

**Who can see the rating?**
Everyone sees the rating. Only Admin and GM see the notes.

**What is the rating used for?**
Target planning. If someone plans ₹0 for a rated customer, the app warns them: red for High, yellow for Medium or Low. They can still submit the plan.

Sources (2026-12-29): `RateCustomersScreen.tsx`; BR-ACC-04, BR-PL-06.

### Log Activity pop-up (`popup_logActivity`, key name settled at build — help editor plan) — agreed 2026-12-29 (Basheer)

Manual checked: Part A "Log what you did" (fixed the same day, rewritten
as short paragraphs: Opportunity picker, logging for a colleague, open
next action, training and events, Relationship Support). Manager box:
Manager Note. Found while checking: any role can pick Manager Note —
Backlog "Log Activity: Manager Note for managers only" (Basheer: change
the code); this help assumes the fix.

**Title:** Log Activity — Help

**What this screen is for**
Record each visit, call, email or meeting with a customer: what happened, and what you'll do next. Your manager and colleagues read it, and the next person to work with the customer starts from it. You can also log training, events and help you gave a colleague.

**How do I log a visit or call?**
- **Select account**: pick the customer. It's already filled in if you came from the page of a customer, project or Opportunity.
- **Type**: Visit, Call, Email, Meeting or Note.
- **Date & Time**: when it happened. Change it if you're logging something from earlier.
- **Opportunity (optional)**: pick the one you talked about. If there was none, leave it on **None — customer-level**. If you came from an Opportunity's page, it's already linked.
- **Notes**: what was discussed and agreed.
- Fill in the **Next Action** tab, then press **Log**.

**What do I write as the next action?**
- Visit, Call, Email, Meeting and Note all need one.
- **Next Action**: what you'll do next, for example "Call to confirm demo date".
- **Next Action Due Date**: it starts as tomorrow. Change it to the real date.
- **Assign Next Action To**: leave it on **Me (default)**, or pick a colleague.
- It shows in **Next Actions** for whoever has to do it.

**Why do I see a yellow box?**
You already have an open next action on this Opportunity. Finish that one first. Until then, the **Date & Time** and **Notes** boxes and the **Next Action** tab are hidden.
- Press **Close next action** and write what happened there. This takes the place of a new entry.
- If you haven't picked an Opportunity, the app looks for an open next action on the project or the customer instead.
- If you're logging for a colleague, it looks for theirs.

**How do I log for a colleague?**
Pick their name under **Logged For**. For your own work, leave it on **Me (default)**.

**How do I log training or an event?**
- Pick the **Type**: Conference/Expo, OEM/Product Training, Certification, Sales Training, Seminar/Trade Show or Other Development.
- **Outcome/Learning**: what you got out of it.
- For Other Development, also write a **Description**.
- Adding a customer is optional, and you don't need a next action.

**How do I log help I gave a colleague?**
- Pick **Relationship Support** as the **Type**. For example, you introduced them to a contact you know.
- Pick the customer, then the **Related Opportunity**. It can be in any SBU or zone.
- **Description**: what you did. You don't need a next action.
- This doesn't change who owns the Opportunity or who gets credit for the sale.

**Manager box:**
To write a note to someone in your team:
- Pick **Manager Note** as the **Type**, and the person under **This Note Is For**.
- Tick **Urgent — notify immediately** to pop it up on their screen. Otherwise they just get a notification.
- You don't need a next action.

Sources (2026-10-25): `LogActivityModal.tsx:26–49, 156–173, 196–236,
283–551`; `DemoApp.tsx:944–956`; `activity/service.py:202–209`;
Business-Rules BR-ACT-02, BR-ACT-10, BR-ACT-11.

### Close Next Action pop-up (`popup_closeNextAction`, key name settled at build) — agreed 2026-12-29 (Basheer)

Manual checked: Part A "Finish a next action" (rewritten the same day:
the follow-up is required except on Won/Lost — the old text said "only
if a new task came out of it" — plus Also close and "This visit produced
a new Opportunity"). Manager box: none.

**Title:** Close Next Action — Help

**What this screen is for**
Use it when you've done a next action. Say what was done and set the next step, so that every customer and Opportunity always has something planned.

**How do I close a next action?**
- The grey box at the top shows the one you are closing.
- On the **Details** tab, choose the **Type** (Visit, Call, Email, Meeting or Note) and check the **Date & Time**.
- Write **What was done?**.
- On the **Follow-up** tab, write the next step in **Follow-up next action** and check the **Due Date**. It starts at tomorrow.
- Press **Complete**.

**Why is the follow-up already filled in?**
- It starts with the words of the next action you are closing. Change it to the real next step.

**Who will do the follow-up?**
- You, unless you pick a colleague under **Assign To**.

**Can I close without a follow-up?**
- Yes, if the Opportunity is Won or Lost. Leave the follow-up box empty.
- Otherwise a follow-up is needed.

**I finished more than one next action in the same visit. What do I do?**
- Tick the others you finished under **Also close**.
- If you came here from Log Activity, you may see **Next actions to close** instead. Tick at least one.

**The visit led to a new Opportunity. What do I do?**
- If the next action isn't on an Opportunity, open the **Follow-up** tab and tick **This visit produced a new Opportunity**. You don't need a follow-up then.
- Press **Complete** and fill in the New Opportunity screen. The next action closes once the Opportunity is saved.
- If the next action was on a project, the new Opportunity is added to that project.

Sources (2026-10-25): `CloseReminderModal.tsx:80–90, 146–168, 333–354,
426–463, 546–614`; `ReminderRow.tsx:98`; `OpportunityDetailScreen.tsx:282–345`
(own rows only).

### Why this change? pop-up (`popup_whyThisChange`, key name settled at build) — agreed 2026-12-29 (Basheer)

Manual checked: Part A, new section "Say why a stage or status changed"
(added the same day; the manual had none). Manager box: none.

**Title:** Why this change? — Help

**What this screen is for**
You changed the stage or status of an Opportunity. Write the reason here, so that anyone who opens it later knows why it moved.

**What do I fill in?**
- On the **Details** tab, write **Why the change?**.
- On the **Follow-up** tab, write the next step in **Follow-up next action** and check the **Due Date**.
- Press **Save**. Your change is saved only then.

**Why does it say it is closing my next action?**
- You have an open next action on this Opportunity. Saving the change closes it, and your follow-up takes its place.
- If you have more than one, pick which one to close under **Next action to close**.

**Why does it say "this is saved as a Note"?**
- You have no open next action on this Opportunity. Your reason is saved as a Note, and you set a next action now.

**Do I always need a follow-up?**
- If the Opportunity is now Won or Lost, no. Leave the follow-up box empty.
- If it is now On Hold, yes. The **Due Date** starts at the re-activation date. You can make it earlier, but not later.
- For any other change, yes.

**What if I press Cancel?**
- You go back to the Edit screen. Your change is not saved yet.

Sources (2026-10-25): `OpportunityDetailScreen.tsx:1623–1636, 2092–2100`;
`CloseReminderModal.tsx:189–192, 287–314, 397–425, 602–613`. The manager box
about products was taken out on 2026-12-28; it is now the next entry (D25).

### Why this change? pop-up, products version (`popup_whyThisChangeProducts`, key name settled at build) — agreed 2026-12-29 (Basheer)

Opens only for a General Manager or Admin (D25). Manager box: none.

**Title:** Why this change? (products) — Help

**What this screen is for**
You changed the products on an Opportunity that is already Won or Lost. Write the reason here, so that anyone can see later why it changed.

**What do I write?**
- Who asked for the change, and why. For example, "The PO shows 2 units, not 1".
- Press **Save**. The products are changed only then.

**Where can I see the reason later?**
- On the Opportunity's page, under **Activity**. It is saved as a Note.

**What if I press Cancel?**
- You go back to the products. Your change is not saved yet.

Sources (2026-12-28): `CloseReminderModal.tsx:533–559`;
`OpportunityDetailScreen.tsx:441–449, 501–507`.

### First activity pop-up (`popup_firstActivity`, key name settled at build) — agreed 2026-12-29 (Basheer)

Manual checked: Part A "Create an Opportunity" step 7 (fixed the same
day; it said Create saves at once). Manager box: none.

**Title:** First activity — Help

**What this screen is for**
Every new Opportunity starts with the conversation that led to it, and a next action. Fill in both here.

**What do I fill in?**
- On the **Details** tab, choose the **Type**, check the **Date & Time** and write **What happened?**.
- On the **Follow-up** tab, write the next step in **Follow-up next action** and check the **Due Date**.
- Press **Create**. The Opportunity, this activity and the next action are saved together.

**Why is some of it already filled in?**
- If you came from a marketing lead, its note is filled in for you.
- If you came from closing a next action, what you wrote there is filled in for you.
- You can change any of it.

**Who will do the next action?**
- The Opportunity's owner, unless you pick someone else under **Assign To**.

**Is my Opportunity saved if I press Cancel?**
- No. You go back to the New Opportunity screen and nothing is saved.

Sources (2026-10-25): `QuickLeadModal.tsx:387–389, 717–728`;
`CloseReminderModal.tsx:316–331, 392–396, 593–604`.

### New Opportunity pop-up (`popup_newOpportunity`, key name settled at build) — agreed 2026-12-29 (Basheer)

Manual checked: Part A "Create an Opportunity" (two lines added the same
day: **+ Add Customer**, and a Repeat Order lead source skips the demo
dates, and the closing date from Negotiation on — `opportunityStatus.ts:22–28`) and Part D "Create an Opportunity for either SBU".
Manager box: the SBU choice for Admin and General Manager.

**Title:** New Opportunity — Help

**What this screen is for**
Use it when a customer shows real interest in buying something. The Opportunity is then tracked from the first conversation to the order.

**How do I create an Opportunity?**
- Give it a **Name** you will recognise, for example "SonoScape P60 for radiology".
- Pick the customer under **Account**. If you started from a customer or a project, it is already filled in.
- If it is part of a tender or building project, pick it under **Project**. Otherwise leave it as None.
- Pick the **Stage** and the **Owner**.
- Check **Win Probability %**. It fills in when you pick the stage, and you can change it.
- Press **Create**. The **First activity** screen opens. Fill it in and press **Create** there to save everything.

**What if the customer isn't in the list?**
- Press **+ Add Customer** and add them. You come back here with the new customer already picked.

**What else is needed as the stage goes up?**
- **Qualified or later:** a **Lead Source**, at least one product and a value.
- **Demo or later:** the **Demo Start Date**.
- **Negotiation or later:** the **Expected Closure Date**.
- **Delivery & Installation or later:** the **PO Number** and **PO Date**. The PO Date can't be a future date.

**How do I add products?**
- Press **+ Add Products**, add each one and press **Done**.
- The value is then worked out for you and shows "(auto)".

**Why is it asking for an expected closure date so early?**
- The win probability is 50% or more. Add the date, or lower the figure if the sale isn't that sure yet.

**The customer is buying the same thing again. Do I need demo dates?**
- No. Pick **REPEAT_ORDER** as the **Lead Source**. The demo dates are not asked for, and nor is the closure date from Negotiation onwards.

**Someone referred this customer. Where do I put their name?**
- Pick **REFERRAL** as the **Lead Source**, then pick your colleague under **Referred By**.
- If the person isn't Cabio staff, tick **External referrer (not Cabio staff)** and type the name.

**What is Fast-Track?**
- Use it when your manager has agreed to skip the demo and closure date steps.
- Tick **Fast-Track this Opportunity**, then pick who agreed under **Approved By** and a **Reason**. That person is notified.
- You can pick the owner's own manager or a General Manager.

**Manager box:**
- If you are an Admin or the General Manager, also pick the **SBU** the Opportunity belongs to. Everyone else creates in their own SBU.

Sources (2026-10-25): `QuickLeadModal.tsx:115, 323–346, 425, 450–663,
715–726`. "SonoScape P60 for radiology" — made-up example.

### Edit Opportunity pop-up (`popup_editOpportunity`, key name settled at build) — agreed 2026-12-29 (Basheer)

Manual checked: Part A "Move an Opportunity forward", "Put an
Opportunity On Hold, or mark it Lost", "Mark an Opportunity Won" — no
gaps. Manager box: none. The form's "this Opportunity is past Demo stage" line
is covered by `docs/Customer-Wording-Implementation-Plan.md`; the help uses
"Opportunity".

**Title:** Edit Opportunity — Help

**What this screen is for**
Keep an Opportunity up to date as the sale moves: its stage, status, value, dates and owner.

**What is the difference between stage and status?**
- **Stage** is how far the sale has got, such as Demo or Negotiation.
- **Status** is whether it is Active, On Hold, Won or Lost.

**How do I move it to the next stage?**
- Pick the new **Stage**, fill in what that stage needs and press **Save**.
- The **Why this change?** screen opens. Your change is saved only after you fill that in.

**What does each stage need?**
- **Qualified:** a **Lead Source**, at least one product and a value.
- **Demo:** the **Demo Start Date**.
- **Negotiation:** the **Expected Closure Date**.
- **Delivery & Installation:** the **PO Number** and **PO Date**. The PO Date can't be a future date.
- If the **Lead Source** is **REPEAT_ORDER**, the demo and closure dates are not needed at these stages.

**How do I add or change products?**
- Not on this screen. Go back to the Opportunity's page and open **Products**. The value is worked out from them.
- Once it is Won or Lost, only a General Manager or Admin can change them.

**How do I put it On Hold?**
- Set **Status** to On Hold, then pick a **Hold Reason** and a future **Reactivation Date**.

**How do I mark it Lost?**
- Set **Status** to Lost and pick a **Loss Reason**.
- If a competitor won, type the **Competitor Name**. Add the **Competing product** if you know it.

**Why can't I pick Won?**
- Won opens only after the Opportunity is saved at **Payment Pending**. Save that first, then press **Edit** again.
- Set **Status** to Won and tick **I confirm full payment has been received**. It also needs a product, the **PO Number** and the **PO Date**.

**Can I reopen a Won or Lost Opportunity?**
- No. If the customer comes back, create a new one.

**Why did the win probability change by itself?**
- It moves to the new stage's usual figure. If you had typed your own figure, that is kept.

**Why is it asking for an expected closure date?**
- The win probability is 50% or more. Add the date, or lower the figure if the sale isn't that sure yet.

**Someone referred this customer. Where do I put their name?**
- Pick **REFERRAL** as the **Lead Source**, then pick your colleague under **Referred By**.
- If the person isn't Cabio staff, tick **External referrer (not Cabio staff)** and type the name.

**What does High Priority do?**
- Tick it to mark an Opportunity as important. After the Demo stage, every Opportunity is high priority automatically.

**What is Fast-Track?**
- Use it when your manager has agreed to skip the demo and closure date steps.
- Tick **Fast-Track this Opportunity**, then pick who agreed under **Approved By** and a **Reason**.
- You can pick the owner's own manager or a General Manager.
- If you untick it later, the approval is removed and the skipped dates are needed again.

Sources (2026-10-25): `OpportunityDetailScreen.tsx:217, 1515–1567,
1624–1635, 1871–2090`; `opportunity/service.py:371`;
`opportunity/validators.py:161`.

### New Stakeholder pop-up (`popup_newStakeholder`, key name settled at build) — agreed 2026-12-29 (Basheer)

Manual checked: Part B "A customer's page (Customer 360)" Stakeholders
tab — covered; Part A had no step, so "Add a contact at a customer" was
added to A2 (Basheer, 2026-10-26). Manager box: none. The app doesn't
stop duplicate contacts; the help says so (Basheer, 2026-10-26).

**Title:** New Stakeholder — Help

**What this screen is for**
Add a person you work with at this customer, such as a doctor, a purchase officer or a biomedical engineer.

**What do I have to fill in?**
- Only the **Name**. The rest can be added later with **Edit**.
- **Designation** is their job, for example "Chief Radiologist".

**How do I know if they are already added?**
- Look through the customer's **Stakeholders** list first. The app doesn't stop you adding the same person twice.

**Do I need to type their WhatsApp number?**
- Only if it is different from their phone number. Tick **Different WhatsApp number?** and type it.
- Otherwise their phone number is used for WhatsApp too.

**What are NPS Score and Sentiment?**
- Both show how the person feels about Cabio. You can leave them blank.
- **NPS Score** is a whole number from -100 to 100.
- **Sentiment** is Promoter (happy with us), Neutral or Detractor (unhappy with us).

**How do I connect them to an Opportunity?**
- Open the Opportunity, go to **Stakeholders** and press **+ Link**.

**I made a mistake. Can I delete the contact?**
- No, a contact can't be deleted. Press **Edit** on the contact and correct it.

(Removing NPS Score is proposed, pending customer buy-in — Backlog "NPS
field range enforcement…"; drop the NPS line if it goes.)

Sources (2026-10-26): `Customer360Screen.tsx:981–1006, 1267–1291`;
`account/stakeholder_schemas.py:7–14`; `account/stakeholder_router.py`
(no delete); `account/stakeholder_service.py:27–47` (no duplicate
check); `OpportunityDetailScreen.tsx:861, 970`.

### New Customer pop-up (`popup_newCustomer`, key name settled at build) — agreed 2026-12-29 (Basheer)

Manual checked: A2 "Add a new customer" — covered, except the
exact-same-name refusal (line added 2026-10-26, Basheer).
Manager box: none (Admin, GM and SBU Managers may also pick any zone;
left out — reps use this screen). First entry written to the
sales-friendly word rules above. The pop-up's own "hospital" messages
are in `docs/Customer-Wording-Implementation-Plan.md`.

**Title:** New Customer — Help

**What this screen is for**
Add a new customer, such as a hospital, clinic, diagnostic centre, medical college or dealer. You can then log visits, add contacts and create Opportunities for them.

**What should I do before adding one?**
- Search for the customer in **Account Management**. They may already be there under a slightly different name.

**What do I have to fill in?**
- Only the **Name** and **Zone**. Your own zone is already filled in.
- To pick another zone, type its first two letters. You see only the zones in your own territory.

**What are the other boxes for?**
- **Parent Customer:** the main hospital or group, if this one is a branch of it.
- **Payer Behavior:** how well they pay.
- **Customer Type:** what kind of customer they are, such as Clinic or Dealer.

**It says "Did you mean …?" What do I do?**
- A customer with a similar name is already in the app.
- If it is the same customer, press **Use this one instead**.
- If yours really is a different one, such as a branch in another town, press **Create Anyway**.
- If you change anything on the screen, press **Create** again.

**Why does it say the name already exists?**
- Two customers can't have exactly the same name. If yours is a different one, add the town to its name.

**Why does it say "No territory assigned yet"?**
- You can't add a customer until you have a territory. Ask your manager to get one set up for you.

**What happens after I press Create?**
- If you came from **Account Management**, the new customer's page opens.
- If you were creating an Opportunity, you go back to it with the new customer already picked.

Sources (2026-10-26; the file is now `AddCustomerModal.tsx`): `AddHospitalModal.tsx:34–43, 102–128, 150–313`;
`account/service.py:130–137` (no territory; exact same name);
`api/routers/master_data.py:136–150` (zone search: own zones, 2
letters); `CustomerDirectoryScreen.tsx:92–103`;
`QuickLeadModal.tsx:710–715`.
