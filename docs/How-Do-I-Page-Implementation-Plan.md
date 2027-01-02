# "How do I…?" Page — Implementation Plan

**Status:** Approved by Basheer, 2026-12-31. Steps 1 to 3 built, 2027-01-01
(progress in section 2); step 3 checked in a browser, at all three
widths. Step 4's code pushed, 2027-01-02; its help answers are not entered
yet. Nothing on UAT. Being finished on Dev although new features are paused,
because it helps adoption (Basheer, 2027-01-02).
**Plan review:** architect-reviewer, 2026-12-31, 5 findings and 7 small
ones; all corrected here, three of them decided by Basheer (D21 to D23).
Changed after the review: D11, D16 and D24 (Basheer, 2026-12-31); D25 to
D27 added (Basheer, 2027-01-01).
**Traceability rows:** none (supports the UAT rollout, like Help Pages and
Training Videos).
**Design / discussion:** Progress-Archive 30 Dec 2026 ("People changes
guide") and 31 Dec 2026. Builds on
`docs/In-App-Help-Editor-Implementation-Plan.md` (called the help editor
plan below) and `docs/Training-Videos-Page-Implementation-Plan.md`.

## Decisions

**The page**
- D1. "How do I…?" replaces Training Videos in the menu. It has two tabs,
  FAQs and Videos — Basheer, 2026-12-31
- D2. The FAQs tab has one search box, in the first build, then two parts:
  Common tasks (work that spans screens) and By screen. Search results
  name the screen — Basheer, 2026-12-31
- D3. All 38 help texts are on the page from the start — Basheer, 2026-12-31
- D4. By screen lists only the screens the person can open — Basheer, 2026-12-31
- D5. Marketing Users get the page, with help only for the screens they
  see. They have no Videos tab, as no video is meant for them. They see a
  common task only if it is tagged to one of their screens — Basheer, 2026-12-31
- D6. "What this page is for" and the manager tip stay with the screen,
  and By screen shows them too — Basheer, 2026-12-31

**The questions**
- D7. One FAQ table. Each question is saved once and shown on every screen
  it belongs to; Common tasks and By screen are two views of it — Basheer, 2026-12-31
- D8. Who sees a question: Everyone, Managers (Area Manager, SBU Manager,
  General Manager, Admin), or Admin and General Manager. The server and the
  database both enforce it — Basheer, 2026-12-31
- D9. The `?` on a screen or pop-up stays as today and gains "Related
  questions": the common tasks tagged to that screen — Basheer, 2026-12-31
- D10. Four people-changes questions: three for Admin and General Manager,
  one for Managers — Basheer, 2026-12-31. Wording in 7d — Basheer, 2027-01-01
- D11. The build copies every question as it is. Merging the repeats is the
  last E2E step on Dev, before the loading file is made: Basheer compares
  the similar questions on their real screens and decides each one. The
  answers and titles in 7a and 7b are suggestions for that step. Replaces
  the earlier choice to merge during the build — Basheer, 2026-12-31
- D12. The two changed answers in 7c that send people to the Videos tab — Basheer, 2026-12-31

**Help Pages**
- D13. Help Pages has two tabs, By screen and FAQs, both editing the same
  questions. When a question is on several screens, the editor names them — Basheer, 2026-12-31
- D14. A Hide switch on each question and no Delete. Admin and General
  Manager still see hidden ones there, marked Hidden, and can show them
  again — Basheer, 2026-12-31
- D15. Each question is saved on its own, with its own "changed since you
  opened it" warning. A screen's title, purpose and manager tip are saved
  separately from its questions — Basheer, 2026-12-31
- D25. Help shows numbered steps: a line typed as "1. " appears as a
  numbered step, its second line starting under the words, with a little
  space between steps. Bullets typed straight after a step sit under it.
  The number shown is the one typed. Sub-headings stay as bold lines. Built
  in step 3 — Basheer, 2027-01-01
- D26. The FAQs tab of Help Pages has a search box too. It looks in
  questions and answers. Built in step 3 — Basheer, 2027-01-01
- D27. No limit on the number of questions for a screen (it was 20
  sections). The length limits stay. Built in step 3 — Basheer, 2027-01-01
- D16. The `?` on the "How do I…?" page explains the whole page, FAQs and
  Videos, and everyone gets it, including Marketing Users. Its text is in
  7c — Basheer, 2026-12-31
- D21. If every screen chosen for a question is for Admin and General
  Manager only, Save refuses a wider audience and says why. A common task is
  the exception: it may go to Managers, who then see it under Common tasks
  only — Basheer, 2026-12-31
- D22. The app loads the questions again each time the "How do I…?" page or
  a `?` is opened, so a hidden or corrected answer reaches people without a
  reload. Today help is loaded once, when the app opens — Basheer, 2026-12-31
- D23. Search covers questions, answers, "What this page is for" and the
  manager tips, for everyone — Basheer, 2026-12-31
- D24. The "If you're a Manager" tip shows to everyone, as today, so someone
  who isn't a manager can learn what to ask their manager for — Basheer,
  2026-12-31

**Moving the wording**
- D17. Dev's Help Pages screen is the main copy of the wording. Section 7
  of `docs/User-Manual-And-Help-Catchup-Implementation-Plan.md` is no longer
  updated, and gets a line saying so — Basheer, 2026-12-31
- D18. One loading file is made from Dev just before the UAT move. After
  the move, corrections are made on UAT's Help Pages screen, and Dev's
  wording is never loaded over UAT again — Basheer, 2026-12-31
- D19. Help Pages waits and goes to UAT together with this page — Basheer, 2026-12-31
- D20. The User Manual stays for now — Basheer, 2026-12-31

## Figures and sources

- 38 help texts, 287 sections: 35 "What this page/screen is for" and 252
  questions; 16 manager tips — counted 2026-12-31 by script from
  `backend/alembic/data/help_pages_*.json` (0080's wording wins).
- Dev's texts matched the help plan, 38 of 38, on 29 Dec — Progress-Archive.
  Not rechecked since; step 2 counts again from live Dev.
- 17 titles repeat, on 37 places. 10 are merged (22 places become 10), so
  252 would become 240; 7 stay separate (15 questions, retitled) — same
  count. Merging now comes last (D11), so the page starts with 258: the 252,
  two new ones in this page's own help, and the four people-changes answers.
- Longest screen today has 14 sections; limits are title and heading 100
  characters, text and tip 2,000 — same count; the limit of 20 sections
  was removed in step 3 (D27);
  `domains/help/service.py`.
- Three screens have no "What this page is for": My Work, Target & Coverage
  Planning, Product Catalog (Admin and GM) — same count.
- 9 help texts go to Admin and General Manager only —
  `_ADMIN_ONLY_VIEW_IDS`, `domains/help/service.py`.
- UAT has none of Help Pages: its code is `cc15fab`, its database 0077;
  Dev's is 0080 — session records, 31 Dec 2026.
- Fast-Track example in section 1 — made-up example.
- "Someone in the team is leaving. What do I do?" — title from the 31 Dec
  discussion; agreed answer in 7d.

## 1. In plain terms

Today each screen's help is saved as one block, so a question can't be
shown anywhere else, and the same question is written again on other
screens. After this work each question is saved once, on its own.

**Everyone.** The menu shows **How do I…?** where Training Videos was. The
FAQs tab has a search box, then Common tasks, then every screen the person
can open with its questions. The Videos tab is today's page, unchanged. The
`?` on a screen works as today, with Related questions at the end.

**Admin and General Manager.** Help Pages has two tabs. By screen is
today's list. FAQs lists every question, with who sees it, its screens, and
whether it is a common task. A change to a shared question shows on all its
screens, so the editor names them first.

Example: "Someone in the team is leaving. What do I do?" is written once,
marked as a common task and tagged to User Directory. It shows under Common
tasks and in the `?` on User Directory.

**Hiding.** If the Fast-Track rule changes and its answer is wrong for a
week, the Admin hides it, corrects it and shows it again.

**Why a new table.** A question that belongs to several screens needs its
own row. Two tables, one for screens and one for tasks, would mean writing
some questions twice.

**Environments.** Everything is built and tested on Dev. Dev and UAT have
separate databases, so wording typed on Dev doesn't reach UAT by itself.
The loading file (D18) carries it there once.

### On a phone

- **How do I…?, FAQs:** the two tabs across the top, the search box below
  at full width, then the lists. Each screen name is a row that opens to
  show its questions; each question opens its answer below it. One column,
  rows at least 44px tall.
- **Search results:** one block per question: the question, and its screen
  names in small text below. Pressing it opens the answer in place.
- **Videos:** as today.
- **`?` panel:** full width, as today; Related questions is a small heading
  with rows below it.
- **Help Pages, FAQs tab:** each question is a block: the question, then who
  sees it, its screens and a Hidden mark if hidden, then **Edit** and
  **Hide**.
- **Question editor:** one column: question, answer, who sees it, common
  task, screens, then Preview, Cancel and Save fixed at the bottom.

## 2. Build order

Claude checks with Basheer before each step. Steps 1 to 5 are on Dev only.

**Progress**
- Step 1, 2027-01-01: the four answers agreed (7d).
- Step 2, 2027-01-01: built, `3b09d0e`; Dev database 0081. 252 questions on
  38 screens copied unchanged, every text compared before and after; `?`
  checked by hand on Dev, 5 of 5. Editing in Help Pages was off on Dev
  until step 3. A Marketing User now gets help for their own screens only
  (BR-ORG-05).
- Step 3, 2027-01-01: built, `0f794c7`; **editing in Help Pages is back on
  Dev**, in the two tabs, with search (D26) and numbered steps (D25).
  - A screen with nothing to list for a person shows them no `?`.
  - Saving or hiding a question that is on several screens asks first and
    names them. A screen it is being taken off is marked "(being removed)".
  - Checked in a browser on Dev, 2027-01-01, without saving: both tabs,
    search, Preview, the box naming the screens, and phone width.
  - Help Pages' own help (7c) entered on Dev, 2027-01-01, over the ten old
    questions: 11 saves, each text read back and the same as 7c.
  - Checked at 390, 768 and 1280 by Claude, at Basheer's request,
    2027-01-01: nothing cut off or past the edge. **Step 3 is done.**
- Step 4, 2027-01-02: code pushed, `09d1a06`. Code review (with `7a703f2`)
  done and its 6 points fixed in the same commit. Not yet checked in a
  browser. Left: enter the 7d answers and the changed 7c answers on Dev.
- Steps 5 and 6: not started.

1. **Wording (Plan & Chore).** Agree the four people-changes answers one at
   a time, each with its screens.
2. **Table and move.** Create the FAQ table, copy in Dev's current wording
   unchanged, and switch the `?` to the new table. Compare every text before
   and after. *Checkpoint commit.* **Stops working on Dev until step 3:**
   editing in Help Pages (the list and Preview still work).
3. **Help Pages.** The two tabs, who sees it, screens, common task, Hide,
   numbered steps in help (D25) and search on the FAQs tab (D26).
   *Checkpoint commit.* Nothing stops working.
4. **"How do I…?" page.** The two tabs and search; the menu name, and the
   page in the Marketing User's menu. Then enter the four answers of 7d and the
   changed answers of 7c on the Help Pages screen, and update the User
   Manual where needed. *Checkpoint commit.* Nothing stops working.
5. **Code review, then E2E on Dev** with a written test plan: each role, a
   phone, a Marketing User, and the affected steps of the Help Pages and
   Training Videos test plans. **Last E2E step: the repeated questions.**
   Basheer goes through the 17 repeated titles in Help Pages. To merge, add
   the other screens to one question and hide the others; to keep both,
   retitle them if needed. After it passes, remove the original copy of the
   questions on Dev. *Commit.*
6. **UAT, only with Basheer's yes.** Make the loading file from Dev and run
   it on Dev first (it must change nothing). Then rehearse every database
   update from 0078 on a throwaway database that starts like UAT, and compare
   the result with the file. Only then move Help Pages and this page together,
   and compare UAT's texts with the file.

## 3. What could be affected

Code read 2026-12-31.

- (a) **Screens that request help:** the header `?` (`DemoApp.tsx`), the `?`
  on nine pop-up versions (`FormModal`, `FormHelp`), Help Pages. Check
  before and after: a screen with a manager tip, a screen with no purpose
  text (My Work), Product Catalog as Admin and as Sales Staff, a pop-up on a
  pop-up (New Customer inside New Opportunity).
- (b) **Links that open these screens:** none found for help. "Open Training
  Videos" is written in two answers (7c).
- (c) **Others that reuse the data:** the Audit Log's table filter, record
  names and the way it shows a help page's sections. Old "Help Page"
  entries must still read properly after the change.
- (d) **Training Videos:** the list and player move into a tab. Check that
  leaving the tab or page still stops the video, and that a Marketing User's
  app never asks for the video list (the server refuses it).
- (e) **Marketing Users:** the server sends them every non-Admin help text
  today; it will send only the help of Marketing Leads and of the "How do
  I…?" page. Check that the `?` on both works for them.

**Main risks**
- *Wording lost in the move.* Questions are copied, not moved. The originals
  stay in Dev's database until the Dev E2E passes, and every text is
  compared. The originals don't get edits made after step 2.
- *Someone sees help not meant for them.* Tests for each role on both the
  server and the database.
- *A shared question is changed for one screen and becomes wrong on
  another.* The editor names the screens (D13).

## 4. Not in this plan (with reasons)

- Guided tours, category trees, article versions, attachments: the larger
  products have them, but about 250 questions don't need them. The Audit Log keeps
  earlier wording.
- Retiring the User Manual (D20).
- Matching misspelt words in search: it finds the words as typed.
- A time limit for Save on a very weak connection:
  `docs/Backlog.md` "Help Pages: Save can stay locked on a very weak
  connection".

## 5. Business rules and records to update

- BR-ACT-12: the page's new name; a Marketing User gets the page but no
  videos. Its "not built" note is also out of date, here and in
  `docs/Business-Rule-Implementation-Matrix.md`.
- BR-ORG-05, Reach: a Marketing User gets help for their own screens only.
- Help editor plan: D8 (no removal; now Hide), D10 (when others see an
  edit), D11 and D16 point here.
- User Manual and Help Catch-up plan, section 7: the line from D17.
- Training Videos plan: D11 and D12 (who gets the page, menu name).
- `docs/Physical-Schema.sql` regenerated after each database update.
- `docs/Deployment-Topology.md`: Help Pages and this page move together.

## 6. Technical addendum

**Table `help_faq`** (next free migration after `0080`): `id` uuid PK;
`question` varchar(100); `answer` text; `audience` varchar with a CHECK
(`EVERYONE`, `MANAGERS`, `ADMIN_GM`); `is_common_task` boolean; `screens`
jsonb, a list of `view_id`s; `is_hidden` boolean; audit fields. A CHECK or
service rule: a question has at least one screen or is a common task. A
question marked common task shows in a screen's Related questions, not among
its own questions.

**Access.** Visible when the audience matches, it isn't hidden, and at least
one of its screens is allowed or it is a common task. For a Marketing User,
one of its screens must be `marketingLeads` or `trainingVideos`. RLS read policy carries
audience, hidden and the Marketing User rule; insert and update for Admin
and General Manager; no delete policy. The service also removes screens the
role can't open from `screens` in the reply, so the shared Cancel answer
doesn't reveal the Admin-only version. RLS, policies and grants are in the
same migration (UAT turns RLS on by itself). Policies use
`cabio_app_role_name()`.

Saving enforces D21, so the server and the database rule can't disagree.
`manager_note` goes to everyone who can open the screen, as today (D24).

**`help_page`** keeps `view_id`, `title`, `manager_note`, and gains `purpose`
(nullable text) and `question_order` (jsonb list of question ids). The order
lives here, not on the question, so moving a question doesn't change it, add
Audit Log entries for others or set off its "changed" warning; a question
missing from the list shows last. Tagging a question to a screen with no
`help_page` row creates the row, or the `?` wouldn't appear. The heading "What this page/screen is for" comes from the
app. `sections` stays until step 5 with a default of `[]`, then a second
migration drops it. With no purpose text, a screen's first question is shown
open, as today; Product Catalog's Admin part stays closed.

**Copying (step 2).** Reads live `help_page.sections`, not the JSON files.
One row per question, each tagged to its own screen; no merges or new
titles, so nothing depends on a heading being unchanged. Two questions may
have the same title.
Audience: `ADMIN_GM` for questions only on `_ADMIN_ONLY_VIEW_IDS` screens,
otherwise `EVERYONE`. The new table's audit trigger is created after the
copy. `help_page`'s trigger is already on, so filling `purpose` leaves
entries marked "Direct database access (no logged-in user)"; expected.

**Loading file (step 6).** A script exports Dev's `help_page` and `help_faq`,
with ids but without who created or changed them (Dev's user ids don't exist
on UAT), to `alembic/data/`. A migration makes both tables match the file:
it adds, changes where different, and removes questions not in the file.
Questions hidden by the merging go across too, still hidden. The
removal is safe only on this one move, when UAT's rows are minutes old. On
UAT the updates run in order in one move: 0078 to 0080, copy, drop, load.

**Endpoints.** `GET /help-pages` (screens: title, purpose, tip), `PUT
/help-pages/{view_id}`; `GET /help-faqs`, `POST /help-faqs`, `PUT
/help-faqs/{id}`; one endpoint to save a screen's question order. Hidden
questions go only to Admin and General Manager. Add `/help-faqs` to
`OPEN_PREFIXES` in `test_marketing_user_server_check.py`; `/training-videos`
stays closed to Marketing Users.

**Frontend.** `TrainingVideosScreen` becomes the Videos tab, mounted only
while selected. The view id `trainingVideos` stays, so saved help keeps its
key. By screen uses the person's own menu (`getNavSections`,
`MARKETING_NAV_SECTIONS`), plus record pages and pop-ups, from
`helpScreens.ts`, and leaves out a screen with no help for that person.
`HELP_SCREEN_GROUPS` joins the Admin and Marketing menus, so it must list
"How do I…?" once, not twice. Search runs in the app over the loaded questions. Also:
`HelpDrawer`, `FormHelp`, `HelpPagesScreen`, `useHelpPages`,
`services/helpPages.ts`, `types/api.ts`, `navSections`, `DemoApp`.
Numbered steps (D25) go in `HelpText` (an `ol`, each item's `value` the typed
number; bullets directly after an item nest in it), with the typing hint on
`HelpPagesScreen`. No text in `help_pages_*.json` has a line starting with a
number and a full stop (checked 2027-01-01), so today's help looks the same.

**Audit.** `trg_audit_help_faq`; `help_faq` in `_TABLE_SPECS` (label
`question`), in `AuditLogScreen` `TABLE_OPTIONS` ("Help Question") and in
`AUDITED_TABLES`. `screens` shown as screen names. Keep the display of old
`sections` entries.

**Tests.** Read and save for each role on the service and on RLS; hidden;
Marketing User; admin-only screens removed from replies; the copy keeps
every text identical; sharing one question on two screens; the load
changes nothing on a matching database; search; each nav id has a By screen
entry, once; Marketing User sees no Videos tab; the load removes a question
not in the file; D21's refusal; reordering leaves the questions unchanged;
numbered steps, including bullets under a step and numbers that carry on
after a sub-heading (7d, first answer).
`test_help_pages.py` saves every loaded text in the old sections form, so it
changes in step 2; `test_persistence.py` counts.

## 7. Wording

### 7a. Ten merged answers: suggestions for the last E2E step (D11)

1. **Why does it say "No territory assigned yet"?** (Account Management, New
   Customer)
   You can't add a customer until you have a territory. Ask your manager to
   get one set up for you.

2. **How do I log a visit or call?** (Opportunity page, Log Activity)
   - Press **+ Log** at the top of the app, or open **Activity** on an
     Opportunity's page and press **+ Log** there.
   - **Select account**: pick the customer. It's already filled in if you
     came from the page of a customer, project or Opportunity.
   - **Type**: Visit, Call, Email, Meeting or Note.
   - **Date & Time**: when it happened. Change it if you're logging
     something from earlier.
   - **Opportunity (optional)**: pick the one you talked about. If there was
     none, leave it on **None — customer-level**. If you came from an
     Opportunity's page, it's already linked.
   - **Notes**: what was discussed and agreed.
   - Fill in the **Next Action** tab, then press **Log**.
   - To read or reply to comments on an entry, open **Comments** under it on
     the Opportunity's page.

3. **What still has to be done?** (Opportunity page, Project page)
   - Open **Next Actions**. It shows everyone's next actions. On a project's
     page, it also includes those on its Opportunities.
   - **Pending** shows the open ones and **Completed** shows the finished
     ones.
   - When you've done one of yours, press **Mark to complete**. You can't
     close a colleague's.

4. **How do I close a next action?** (Next Actions, Close Next Action)
   - Press **Mark to complete**. The grey box at the top shows the one you
     are closing.
   - On the **Details** tab, choose the **Type** (Visit, Call, Email, Meeting
     or Note) and check the **Date & Time**.
   - Write **What was done?**.
   - On the **Follow-up** tab, write the next step in **Follow-up next
     action** and check the **Due Date**. It starts at tomorrow. If the
     Opportunity is Won or Lost, you can leave the follow-up empty.
   - Press **Complete**.

5. **What is the "Trade-Ins / Returns" row?** (Pipeline Report, Sales Report)
   Old equipment we take back from customers. Its value is deducted from the
   total.

6. **Whose Opportunities do I see?** (Pipeline Report, Sales Loss Report,
   Stagnant Opportunities, Opportunities On Hold)
   Your own. Area and SBU Managers also see their team's. Admin and GM see
   everyone's.
   *Changed: the managers' line is added, so the answer is complete on its
   own. "The longest idle is first. Press one to open
   it." moves to "What this page is for" on Stagnant Opportunities.*

7. **What do the tags mean?** (Marketing Leads, Marketing Lead Queue)
   - **NEW**: the salesperson has not seen it yet.
   - **SEEN**: they have seen it.
   - **CONVERTED**: it is now an Opportunity.
   - **DISCARDED**: it will not be followed up. The reason is shown.

8. **What if I press Cancel?** (both "Why this change?" pop-ups)
   You go back to where you were. Your change is not saved yet.

9. **Someone referred this customer. Where do I put their name?** (New
   Opportunity, Edit Opportunity)
   - Pick **REFERRAL** as the **Lead Source**, then pick your colleague under
     **Referred By**.
   - If the person isn't Cabio staff, tick **External referrer (not Cabio
     staff)** and type the name.

10. **What is Fast-Track?** (New Opportunity, Edit Opportunity)
    - Use it when your manager has agreed to skip the demo and closure date
      steps.
    - Tick **Fast-Track this Opportunity**, then pick who agreed under
      **Approved By** and a **Reason**. That person is notified.
    - You can pick the owner's own manager or a General Manager.
    - If you untick it later, the approval is removed and the skipped dates
      are needed again.

Checked in the code, 31 Dec: both lead screens show the discard reason
(`MarketingLeadEntryScreen.tsx:96`, `MarketingLeadReviewQueueScreen.tsx:190`);
the approver is notified on New and on Edit (`opportunity/service.py:441,
552`); **+ Log** is at the top of the app and in Activity (`DemoApp.tsx:532`,
`ActivityTimeline.tsx:256`).

### 7b. Seven kept separate, with new titles: suggestions for the same step

| Today's title | New titles |
|---|---|
| What do I see at the top? | What do I see at the top of a customer's page? · What do I see at the top of an Opportunity's page? |
| How do I learn this screen? | How do I learn My Work? · How do I learn Target & Coverage Planning? |
| How do I choose what to see? | How do I choose what to see in Sales Loss Report? · …in Margin Report? · …in Product Performance? |
| Are trade-ins included? | Are trade-ins included in Margin Report? · Are trade-ins included in Product Performance? |
| What happens after I press Create? | What happens after I create a marketing lead? · What happens after I create a customer? |
| What do I fill in? | What do I fill in when I change the stage or status? · What do I fill in for the first activity? |
| What do I have to fill in? | What do I have to fill in for a new stakeholder? · What do I have to fill in for a new customer? |

### 7c. Answers that change because the screens change

- **How do I learn this screen?** (My Work) "Open **How do I…?** in the menu, press
  **Videos** and watch **My Work for Sales Staff**."
- **How do I learn this screen?** (Target & Coverage Planning) The same
  opening, then the same two videos.
- **This page's own help** (agreed, D16; replaces Training Videos' help;
  checked against the real screen once built):
  - Title: **How do I…? — Help**
  - Purpose: Answers to common questions about the app. If you see a
    **Videos** tab, it has short videos that show how to use the app. Names
    and figures in the videos are examples only.
  - **How do I find an answer?**
    - Type a word in the search box, for example "visit". Each result shows
      which screen it is about.
    - Or look under **Common tasks**, for work that uses more than one
      screen.
    - Or look under **By screen** and press the screen's name.
    - Press a question to see its answer.
  - **What if I can't find my answer?** Ask your manager.
  - **How do I watch a video?**
    - Open the **Videos** tab, press the video's title and wait for it to
      load.
    - Press **▶ Play**. It opens in full screen where your phone or browser
      allows it.
    - Press **Close** to go back to the list.
  - **What if a video doesn't load?** Check your internet connection and
    press **Try again**.
  - **Why did the video stop?** It stops when you leave the **Videos** tab.
    Open the tab again to watch it.
  - Manager tip: Videos tagged **Managers** are for managers only. Your team
    does not see them.
- **Help Pages' own help** (agreed by Basheer, 2027-01-01; replaces the
  text of 2026-12-29, which describes the old screen). As typed in Help
  Pages. All ten questions: Admin and General Manager, on Help Pages only.
  The "Common task" tick box is left out until step 4, when common tasks
  first show somewhere; its answer is added then.

```
Title: Help Pages — Help

[What this page is for]
Write and change the help people see when they press **?** on a screen. Only Admin and General Manager can open this page.

[1. What are the two tabs for?]
- **By screen** lists every screen. Use it to change one screen's help.
- **FAQs** lists every question, with a search box. Use it to find a question when you don't know its screen.

[2. How do I change the help for a screen?]
1. On **By screen**, find the screen and press **Edit**, or **Add** if it has no help yet.
2. Change the title, what the page is for, or the tip for managers.
3. Press **Preview** to see how it will look, then **Save**.

Each question below is saved on its own.

[3. How do I add or change a question?]
1. Press **Add question**, or **Edit** beside a question.
2. Write the question and the answer.
3. Choose who sees it and its screens.
4. Press **Save**.

[4. How do I change the order of the questions?]
On **By screen**, open the screen and use **Move up** and **Move down**. The new order is saved at once.

[5. How do I remove a question?]
- To take it off one screen, press **Edit**, remove that screen from **Screens** and save.
- To take it off everywhere, press **Hide**. Press **Show** to bring it back. Questions can't be deleted.

[6. What if a question is on several screens?]
A change shows on all of them. The app names the screens and asks you before it saves.

[7. Who sees a question?]
The people you choose in **Who sees it**, if they can open one of its screens. Admin and General Manager see every question.

[8. How do I make bold words, bullet points or numbered steps?]
- Bold: type two stars before the words and two stars after them.
- Bullet point: start the line with a dash and a space.
- Numbered step: start the line with the number, a full stop and a space.

[9. How long can the help be?]
A title or question can have 100 characters. An answer, what the page is for, and the tip for managers can have 2,000 each. A screen can have any number of questions.

[10. What if someone else changed the same help?]
You see a warning. Press **Save** again to replace their version with yours, or **Cancel** to keep theirs.
```

### 7d. The four people-changes answers (D10)

Approved by Basheer, 2027-01-01. All four are common tasks, entered on the
Help Pages screen at step 4. Each block is as typed in Help Pages: bold,
bullets, step numbers (shown as numbered steps, D25) and bold
lines for sub-headings. Paste each block as it is, with no added
line breaks.

"The app doesn't check this for you" in the third answer must change when
BR-OP-18 (the block on changing SBU with open Opportunities) is built.

**1. Someone in the team is leaving. What do I do?**
Who sees it: Admin and General Manager. Screen: User Directory.

```text
**Before their last working day**
1. Ask their manager who takes over the work, and which zones.
2. In **User Directory**, press the person taking over, add any new zones with **+ Add another zone**, and press **Save**.
3. Press 📤 **Hand over work…** next to the person leaving. Choose who takes the work, check the list and press **Move**. This can't be undone.
4. If anyone reports to the person leaving, press each of them and change **Manager**.

**After their last working day**
5. Press 🚫 next to the person leaving. The pop-up shows any work still with them.
6. If there is some, press 📤 **Hand over work…** and move it first. Then press 🚫 again.
7. Press **Deactivate**. They can't sign in after that.

Past visits, Won and Lost Opportunities and targets stay with the person who left. Ask the manager to check the target of the person taking over.
```

**2. Someone new is joining the team. What do I do?**
Who sees it: Admin and General Manager. Screen: User Directory.

```text
1. Ask their manager for the person's role, SBU, zones and start date, and whether they take over anyone's work.
2. Create their sign-in in Supabase and copy the ID it gives.
3. In **User Directory**, press **Add User** and paste the ID in **Supabase User UUID**.
4. Fill in their name, role, SBU, zones and manager, then press **Create**.
5. If they take over all of a colleague's work, press 📤 **Hand over work…** next to the colleague and move it. If they take only some Opportunities, edit each one and change **Owner**. The previous owner's open next action doesn't move with it. Ask them to close it and, on the **Follow-up** tab, pick the new owner under **Assign To**.
6. Tell their manager the person is ready, so the manager can set their target.
```

**3. Someone is changing zone, manager or SBU. What do I do?**
Who sees it: Admin and General Manager. Screen: User Directory.

```text
All three are changed in **User Directory**: press the person's name, make the change and press **Save**.

**New zone**
1. Add the new zone: press **+ Add another zone**, pick it and press **Save**. Keep the old zone for now.
2. Ask their manager who will look after the customers in the old zone.
3. Give that person the work for those customers:
- **If all their work is in the old zone,** press 📤 **Hand over work…** next to the name of the person who is moving. This moves all their open work, not just one zone's.
- **If they keep some of their work,** open each Opportunity that should go, edit it and change **Owner**. The previous owner's open next action doesn't move with it. Ask them to close it and, on the **Follow-up** tab, pick the new owner under **Assign To**.
4. Press the person's name again. Put the new zone in **Zone**, their main zone. Remove the old one if it is still listed below, and press **Save**.

**New manager**
1. Change **Manager**. From then on, the new manager approves their plans and sets their target.

**New SBU**
1. Before changing anything, press 📤 **Hand over work…** next to their name and move their work to someone in the old SBU. The app doesn't check this for you.
2. Change **SBU**, zones and **Manager** together. The manager must be from the new SBU, or an Admin or General Manager.
3. If anyone reports to them, give those people a new manager.
4. Ask the new manager to set their target.
```

**4. Someone in my team is leaving, joining or moving. What do I do?**
Who sees it: Managers. Screens: My Work, Target & Coverage Planning.

```text
**Tell the Admin or General Manager**
Only they can add people, move work and change zones or managers. Tell them:
- who is leaving, joining or moving, and the date
- who takes over the work, and which zones
- which customer next actions should move: all, only overdue, only not yet due, or none

**After the change is made**
1. In **My Work**, under **Showing**, pick the person who took over. Go through their next actions together, and ask them to close what is no longer needed.
2. In **Target & Coverage Planning**, open **Quarterly**, then **Team Targets**. Press **Set target** or **Change** next to the person.
3. Ask them to make or revise their plan and send it to you for approval.

The target of someone who left doesn't move to anyone. Add it to the others' targets yourself if it still has to be met.
```
