<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# In-App Help Editor — Manual E2E Test Plan

**Covers:** `docs/In-App-Help-Editor-Implementation-Plan.md`.
**Built:** 28 Dec 2026, `9272503`, `2e46fcd`, review fixes `6341b4b`.
**Where:** Dev.

**Written ahead of the build; rewritten 2026-12-28** for the new layout
(D5), 19 of the 28 texts loaded from the start (D9) and the trial (D13);
corrected the same day after the plan review (D14, D15).
The Help Pages screen doesn't exist yet, so its button labels and messages
below come from the plan (D5, D6, D8). Before the run, Build & Test
replaces each with the exact words in the built code (P6).

**When each part runs:** sections A–E after the build; section F is
Basheer's trial, straight after; section G only when all 38 texts are
loaded (plan step 5).

**What this test saves on Dev:** help text for Insights Dashboard (new)
and a one-word change to Opportunity Pipeline's help, changed back in the
same step. Audit Log entries for these saves stay on Dev permanently.
Insights Dashboard's test help is replaced when the agreed texts load (G).

## Checked against live data

Checked read-only on Dev, 2026-10-22, as Admin (Abdul Latheef P), all
three RLS settings set and verified (role Admin, user id set, SBU NULL —
Admin has no SBU by design). Raw output: session scratchpad
`help_e2e_users_out.txt` (session 307018f2). Not checked again on
2026-12-28; P5 checks it again just before the run.

- **Who sees:** the Help Pages screen: Abdul Latheef P (Admin) and Haroon Sidheeq (General Manager) only. Must NOT see it: Vivek (Sales Staff, Critical Care), Arun Adarsh (Area Manager, Critical Care), Basheer K (SBU Manager, Imaging), Marketing User (Marketing User). The `?` help itself: every signed-in user, on screens that have help.
- **Who can approve:** n/a — nothing in this feature is approved.
- **Who can save:** Admin and General Manager (plan D1): Abdul Latheef P, Haroon Sidheeq. Area Manager, SBU Manager, Sales Staff and Marketing User can't (backend tests cover a direct save attempt; the screens offer no way to try).
- **Existing values:** no help table yet (newest database update in the code is `0077`, 2026-12-28). After the first load, 19 have help: Account Management, Customer 360, Opportunity Pipeline, Opportunity page, Project page, Next Actions, the 8 pop-ups (9 agreed texts: "Why this change?" has two), Product Catalog and User Directory (drafts), My Work and Target & Coverage Planning (they only point to their videos). 18 menu screens have none, Insights Dashboard and Help Pages among them.

Button labels, messages and the order of checks are taken from the code,
not the design doc (for the Help Pages screen, from the built code at P6).

## Figures and sources

- Users and roles above — Dev read-only query, 2026-10-22 (scratchpad
  `help_e2e_users_out.txt`, session 307018f2).
- 37 rows, 19 with help, 18 without; 28 and 9 after the second load —
  implementation plan, "Figures and sources", recounted 2026-12-28 from
  the `DemoApp.tsx` menu lists. With D16 (2026-12-29): 38 rows, 29 and 9
  after the second load.
- Agreed titles, section headings and manager boxes — help catch-up plan,
  section 7, read 2026-12-28.
- Test help text "Test heading" / "Click **Refresh** to reload." / bullets
  "First point", "Second point" / `<b>not bold</b>` — made-up example.
- "Help needs at least one section with a heading and some text." — plan
  D8 (proposed wording; replaced by the built text at P6). The half-filled
  section message — the same, D8 as added 2026-12-28.

**Tags:** every step starts with `[Simple]` (one click/type/verify-a-value)
or `[Complex: <reason>]`. Basheer runs both; a step Claude does itself says
"Claude". Saves to Dev are "Basheer clicks, Claude watches"; Claude reads
the record back in the app.

**Opportunities:** none is named or changed; the pop-up steps open any
Active Opportunity and press **Cancel**; step 18 opens any Won one, also
cancelled.

## Pre-flight

- P1. [Simple] Basheer restarts the Dev backend after the feature's last backend change and confirms it's running. —
- P2. [Simple] Frontend running; a normal window plus a private window, so two people can be signed in at once. —
- P3. [Complex: automated checks] Claude runs `/code-review` (high: new table, access rules, migration) on the feature's commits, fixes findings, then runs full backend pytest, ruff, `npx tsc --noEmit` and `npm run lint`, and reports counts plainly, including failures that existed before. — **Pass** 28 Dec: reviews of steps 1–2 and of `6341b4b` done; pytest 2097 passed, 10 skipped; ruff and tsc clean; 135 frontend tests; lint 0 errors, 134 warnings.
- P4. [Complex: read-only DB check] Claude confirms Dev's `alembic current` is the help migration (head) and `docs/Physical-Schema.sql` was regenerated after it. — **Pass** 28 Dec: Dev at `0078`; schema doc committed in `9272503`.
- P5. [Complex: read-only DB check] Claude re-runs the user and role check just before step 1 (including the hide-check people) and records any difference from the section above. — **Pass** 28 Dec: users and roles as above (a second Marketing User, "Marketing Test User", also exists).
- P6. [Complex: code read] Claude reads the built Help Pages screen and help panel and replaces every planned label and message in this plan with the built wording, noting each change here. — **Pass** 28 Dec: one label differed (step 19, the manager box field); other labels and both refusal messages match.
- P7. [Complex: text comparison] Claude compares the title, sections and manager box of the 19 loaded texts on Dev, word for word, with section 7 of the help catch-up plan, and lists any difference; checks that no note of ours was loaded (New Stakeholder's "Removing NPS Score is proposed…"), and that paragraphs and bullets kept their own lines. — **Pass** 28 Dec: 19 of 19 match; only our two internal notes (Account Management, New Stakeholder) are left out, as intended.

## A — The `?` help everyone sees (private window, as Vivek)

1. [Simple] Open **Opportunity Pipeline**, press **?**. **Expected:** title "Opportunity Pipeline — Help"; sections What this page is for, Kanban and List, What each card shows, Search and filters, Arriving from a report; an "If you're a Manager" box at the bottom. — **Pass** 28 Dec.
2. [Simple] Open **Account Management**, press **?**. **Expected:** title "Account Management — Help"; under **Add a customer**, "+ Add" is in bold; lists show as bullets, not dashes; no stars show anywhere. — **Fail** 28 Dec: bullets not showing. Fixed in `HelpText.tsx` (not committed yet); **Pass** on re-check (Claude, signed in as Demo Rep, Sales Staff).
3. [Simple] **Account Management**, **Projects tab**, open any project, press **?**. **Expected:** title "Project page — Help"; sections What this page is for, Overview, Opportunities, Activity, Next Actions. — **Pass** 28 Dec.
4. [Simple] Open **Product Catalog**, press **?**. **Expected:** the draft help: sections What this page is for, Finding a product, On the product's page, Using a product in an Opportunity; the "If you're a Manager" box starts with "General Manager and Admin:". — **Pass** 28 Dec.
5. [Simple] Open **Insights Dashboard**. **Expected:** no **?** button (no help yet). — **Pass** 28 Dec.
6. [Complex: eight pop-ups] Open each pop-up, type a word into its first text box where it has one, press the **?** in its title bar, then close the help: **Log Activity** (**+ Log**, top bar); **Close Next Action** (**Next Actions**, **Mark to complete** on any row); **New Opportunity** (**+ Lead**, top bar); **First activity** (**+ Lead**, fill the required boxes, **Create**); **Edit Opportunity** (any Active Opportunity's page, **Edit**); **Why this change?** (same, change **Stage**, **Save**; its products version is step 18); **New Stakeholder** (any customer's page, **Stakeholders** tab, **+ Add**); **New Customer** (**Account Management**, **+ Add**). Press **Cancel** on each afterwards; nothing is saved. **Expected:** each opens its own help, titled with the pop-up's name, on top of the pop-up; closing the help leaves the pop-up open with the typed word still there. — **Pass** 28 Dec.
7. [Complex: pop-up on a pop-up] **+ Lead**, start adding a new customer from inside it, press **?** on **New Customer**. **Expected:** "New Customer — Help", not New Opportunity's; closing it leaves both pop-ups open. **Cancel** both. — **Pass** 28 Dec.
8. [Complex: pop-up on a pop-up] **Next Actions**, **Mark to complete** on a customer's own next action (not an Opportunity's), fill the required boxes, tick **This visit produced a new Opportunity**, press **Complete**. On **New Opportunity**, press **?**. **Expected:** "New Opportunity — Help", on top; closing it leaves both pop-ups open. **Cancel** both; the next action is still open. — **Pass** 28 Dec.

## B — Who sees Help Pages

9. [Simple] As Vivek (still signed in), open the menu. **Expected:** no **Help Pages** and no Administration section. — **Pass** 28 Dec.
10. [Simple] As Arun Adarsh, open the menu. **Expected:** no **Help Pages**. — **Dropped** 28 Dec (Basheer): not run. Same menu check as step 9 (Admin or General Manager, or not); automated tests refuse a save by both kinds of manager.
11. [Simple] As Basheer K, open the menu. **Expected:** no **Help Pages**. — **Dropped** 28 Dec (Basheer): not run. Same menu check as step 9 (Admin or General Manager, or not); automated tests refuse a save by both kinds of manager.
12. [Simple] As Marketing User, open the menu and **Marketing Leads**. **Expected:** only **Marketing Leads** in the menu; no **?** (no help yet); no error message. — **Pass** 28 Dec.
13. [Simple] As Abdul Latheef P (normal window), open the menu. **Expected:** **Help Pages** under Administration. — **Pass** 28 Dec.

## C — The list page (normal window, as Haroon Sidheeq)

14. [Simple] Open **Help Pages**. **Expected:** 37 rows, grouped like the menu, Help Pages itself included, with Customer 360, Opportunity page and Project page under their parent screens, then a "Pop-ups" group of 9, with "Why this change? (stage or status)" and "Why this change? (products)" as two rows. — **Pass** 28 Dec (Claude, as Haroon): 37 rows, 9 pop-ups.
15. [Complex: visual check of every row] Go down the list. **Expected:** 19 rows show **Edit** then **Preview**; 18 show **Add** then "No help yet" to its right, and no **Preview**; **Add** and **Edit** start at the same place on every row. — **Pass** 28 Dec (Claude, as Haroon): 19 Edit + Preview, 18 Add + "No help yet", buttons in one line.
16. [Simple] Press **Preview** on **Opportunity Pipeline**. **Expected:** the same panel as step 1 opens over the list; closing it returns to the list. — **Pass** 28 Dec (Claude, as Haroon).
17. [Simple] Press **Edit** on **Opportunity Pipeline**, then **Cancel**. **Expected:** its five sections and the manager box were filled in; Cancel returns to the list; nothing saved. — **Pass** 28 Dec (Claude, as Haroon): Cancelled; nothing saved.
18. [Complex: second version of a pop-up] Open any Won Opportunity, **Edit** on **Products**, change a quantity, **Save**. On **Why this change?**, type a word and press **?**. **Expected:** "Why this change? (products) — Help", which says nothing about stages or next actions; closing it leaves the pop-up open with the word still there. **Cancel** the pop-up, then **Cancel** on Products; the quantity is unchanged. — **Pass** 28 Dec (Claude, as Haroon): "test usg oder with Buyback" (Al Shifa Hospital Perinthalmanna); quantity still 1.

## D — Adding and changing help (Basheer clicks, Claude watches)

19. [Complex: multi-step save] As Haroon, press **Add** on **Insights Dashboard**. **Expected:** title "Insights Dashboard — Help" and one section headed "What this page is for", its text empty. Change the heading to "Test heading"; text "Click **Refresh** to reload." then two lines "- First point" and "- Second point"; **Tip for managers (optional)** "Test manager tip." Press **Preview**: Refresh in bold, two bullets, the manager box. Close it, press **Save**. **Expected:** back on the list; the row now shows **Edit** and **Preview**. — **Pass** 28 Dec (Claude, as Haroon).
20. [Complex: cross-role, after reload] As Vivek (private window), reload, open **Insights Dashboard**, press **?**. **Expected:** "Test heading", Refresh in bold, two bullets, and an "If you're a Manager" box with "Test manager tip." — **Pass** 28 Dec (Claude, as Vivek): All as expected.
21. [Complex: unsaved preview] As Haroon, **Edit** Insights Dashboard, add a section "Second heading" with the text "Second text", move it up, press **Preview**. **Expected:** it shows first. Close, press **Cancel**, then **Preview** on the list. **Expected:** "Second heading" isn't there. — **Pass** 28 Dec (Claude, as Haroon).
22. [Complex: safety check] As Haroon, **Edit** Insights Dashboard, add a line `<b>not bold</b>` to the text, **Save**. As Vivek, reload, press **?**. **Expected:** the line shows exactly as typed, angle brackets included, not in bold. — **Pass** 28 Dec (Claude, as Vivek): The line shows with its angle brackets, not bold.
23. [Complex: refusal message] As Haroon, press **Add** on **Audit Log** and press **Save** without typing. **Expected:** refused with "Help needs at least one section with a heading and some text." Fill the text, press **Add section**, give the new section a heading only, **Save**. **Expected:** refused with "Section 2 needs both a heading and some text. Fill in the missing part, or remove the section." **Cancel**; Audit Log still shows **Add** and "No help yet". — **Pass** 28 Dec (Claude, as Haroon): Both messages as written; Audit Log still "No help yet". (From database 0080 every row has help, so this can't be re-run on Audit Log as written.)
24. [Complex: two-person edit] As Abdul Latheef P, **Edit** Opportunity Pipeline, change one word under Search and filters, **Save**. As Vivek, reload, **?**: the changed word shows. Abdul Latheef changes it back, **Save**; Vivek reloads and sees the original. — **Pass** 28 Dec, with Abdul Latheef P's login only (Basheer: one login is enough): "narrow" changed to "shorten", seen through **?** on Opportunity Pipeline, changed back and saved. Vivek's view of a changed text not checked.

## E — Audit Log (as Haroon)

25. [Simple] **Audit Log**, open the table filter. **Expected:** "Help Page" is in the list. — **Pass** 28 Dec (Claude, as Haroon).
26. [Complex: reading several entries] Filter to Help Page. **Expected:** "Added" for Insights Dashboard by Haroon Sidheeq (step 19); "Changed" by Haroon (step 22); two "Changed" for Opportunity Pipeline by Abdul Latheef P (step 24); nothing for steps 21 and 23, and nothing from the first load. Each entry names the page ("Insights Dashboard — Help"), and the old and new text read as headings and sentences, not code. — **Pass** 28 Dec (Claude, as Haroon): Four entries, as expected; nothing for 21 or 23. Text reads as headings and sentences; bold shows as typed stars, and field names (view_id, manager_note) show as on other Audit Log entries.

## F — Basheer's trial of the 19 loaded texts (plan step 4)

27. [Complex: phone layout] As Haroon, **Help Pages** at 390, 768 and 1280 px: go down the whole list, open **Preview** on one row, and open **Edit** on Customer 360 down to **Save** and **Cancel**; then open **User Directory**, press **?** and scroll to the end; then the same on **Why this change?** (products), opened as in step 18. **Expected:** nothing runs past the screen; every button can be pressed; long names don't push the buttons out of line. — **Pass** 28 Dec (Claude, as Haroon): Measured in a frame at all three widths, nothing past the screen edge. Products pop-up opened on "test usg oder with Buyback" (Al Shifa Hospital Perinthalmanna) and cancelled; quantity still 1.
28. [Complex: phone layout] As Vivek, at 390, 768 and 1280 px, press **?** on Account Management, Customer 360, Opportunity Pipeline, Opportunity page, Project page, Next Actions, Product Catalog, My Work and Target & Coverage Planning, and scroll each to the end. On the last two, open **Training Videos** and find each video the help names for Sales Staff. **Expected:** easy to read, bullets lined up, nothing cut off. — **Pass** 28 Dec (Claude, as Vivek): Measured in a frame at all three widths; nothing past the screen. The three videos named for Sales Staff are on Training Videos.
29. [Complex: phone layout] As Vivek, at 390, 768 and 1280 px, press **?** on each of the 8 pop-ups (opened as in step 6), and scroll each to the end. **Expected:** as step 28; the **?** fits in the title bar beside the name. — **Pass** 28 Dec (Claude, as Vivek): All 8 pop-ups, each opened once and measured at all three widths; all cancelled, nothing saved.
30. [Complex: Basheer's judgement] For each of the 38 texts, Basheer says: right length or too long; clear or not; anything missing. For My Work and Target & Coverage Planning: is pointing to the video enough, and should other texts get the same line? Layout corrections go to Build & Test. Basheer corrects wording on the **Help Pages** screen; Claude copies the corrected texts into section 7 of the help catch-up plan. **Ends when** Basheer says the format is right for the remaining texts. — **Pass** 29 Dec (Basheer): "All looks good", after one correction on Customer with No Activity (copied into section 7).

## G — All 38 texts loaded (plan step 5)

Built: `dd85e16` (database 0079) and `5514c23`, `f3df2fb` (database 0080, the last 9). Restart the
Dev backend first.

31. [Complex: read-only DB check] Claude confirms Dev's `alembic current` is 0080, the schema doc needs no change (data only), and all 38 texts match section 7 word for word. The Audit Log now has Help Page entries by "Direct database access (no logged-in user)": expected, they are from this load. — **Pass** 29 Dec (Claude): database at 0080; the load only adds data; 38 of 38 texts on Dev match section 7, leaving out two working notes in section 7 that are not part of the text. Audit Log not opened.
32. [Simple] As Haroon, **Help Pages**. **Expected:** all 38 rows with **Edit** and **Preview**, none with **Add**; Insights Dashboard's **Preview** shows its agreed text, not the step 19 test text; **?** on Help Pages itself shows its own help. — **Pass** 29 Dec (Claude, as Haroon): 38 Edit, 38 Preview, no Add; Insights Dashboard Preview shows the agreed text; Help Pages shows its own help.
33. [Simple] As Vivek, press **?** on Insights Dashboard, Pipeline Report and Product Catalog. **Expected:** each shows its agreed text; **Daily Activity Report** now has a **?** with its agreed text. — **Pass** 29 Dec (Claude, as Vivek): all four panels opened with the agreed title and opening text; Product Catalog shows no Admin part.
34. [Simple] As Marketing User, **Marketing Leads**, press **?**. **Expected:** the agreed Marketing Leads help. — **Pass** 29 Dec (Claude, as Marketing User): the panel opens with the agreed title, opening text and questions.

## H — Product Catalog's Admin and GM help (plan D16, added 2026-12-29)

Built: `2e13600`, `0fb598b`. Run before G. The Admin text is added on Dev by
hand (help catch-up plan, section 7). Restart the Dev backend first. From
this section on, Help Pages has 38 rows (steps 14 and 15 passed on 37), and
Product Catalog's general help has no manager box (step 4 passed with one).

35. [Simple] As Haroon, **Help Pages**, press **Preview** on **Product Catalog (Admin and GM)**. **Expected:** the row is just under Product Catalog; the preview shows "Adding and changing products", "Prices", "Links and inactive products" and no manager box. — **Pass** 29 Dec (Basheer).
36. [Complex: two texts in one panel] As Haroon, **Product Catalog**, press **?**. **Expected:** What this page is for, Finding a product, On the product's page, Using a product in an Opportunity; no "If you're a Manager" box; a line, **For Admin and GM**, then the three sections of step 35. — **Pass** 29 Dec (Claude, as Haroon).
37. [Complex: phone layout] As Haroon, at 390, 768 and 1280 px: **Product Catalog**, **?**, scroll to the end; then **Help Pages**, the two Product Catalog rows. **Expected:** nothing cut off or past the screen; buttons in line. — **Pass** 29 Dec (Claude, as Haroon): measured in a frame at all three widths, nothing past the screen edge; panel scrolls to its end.
38. [Complex: other role] As Vivek, reload, **Product Catalog**, press **?**. **Expected:** the four general sections only: no **For Admin and GM**, no manager box. — **Pass** 29 Dec (Claude, as Vivek).

## I — One heading at a time (plan D17, added 2026-12-29)

Built: `43de5ad`. Screen change only; no backend restart needed. Run before
G. Nothing is saved. From this section on, only the first heading is open
when the panel opens. Headings below are those seen on Dev in steps 1 and 36.

39. [Complex: open and close] As Haroon, **Opportunity Pipeline**, press **?**. **Expected:** **What this page is for** is open with no arrow; under it "Press a question to open it."; Kanban and List, What each card shows, Search and filters, Arriving from a report and **If you're a Manager** are closed, each with a right arrow. Press two of them: both stay open, arrows point down; press one again: it closes. — **Pass** 29 Dec (Basheer).
40. [Simple] As Haroon, **My Work**, press **?**. **Expected:** **Learn this screen** is open; **If you're a Manager** is open too, a plain heading with no arrow and nothing to press; no "Press a question to open it." line. The same on **Target & Coverage Planning**. — **Pass** 29 Dec (Claude, as Haroon).
41. [Complex: two texts in one panel] As Haroon, **Product Catalog**, press **?**. **Expected:** What this page is for is open, the other three general headings closed; under **For Admin and GM**, all three headings are closed and each opens. — **Pass** 29 Dec (Claude, as Haroon).
42. [Complex: pop-up] As Haroon, **+ Log**, type a word in the first text box, press **?**, open two headings, close the help. **Expected:** the help is on top of the pop-up, first heading open and the rest closed; the word is still there. **Cancel** the pop-up. — **Pass** 29 Dec (Claude, as Haroon): typed in Notes.
43. [Complex: unsaved preview] As Haroon, **Help Pages**, **Edit** on **Opportunity Pipeline**, **Add section**, leave it empty, **Move up** until it is first, **Preview**. **Expected:** the empty section doesn't show; **What this page is for** is open and the rest closed. Close it, **Cancel**. — **Pass** 29 Dec (Claude, as Haroon).
44. [Complex: phone layout] As Haroon, at 390, 768 and 1280 px: **?** on **Opportunity Pipeline**, the **Log Activity** pop-up and **Product Catalog**, and **Preview** on one **Help Pages** row. In each, open every heading and scroll to the end. **Expected:** every closed heading is easy to press (at least 44px tall); arrows in line; long headings wrap; nothing cut off or past the screen. — **Pass** 29 Dec (Claude, as Haroon): measured in a frame at all three widths; rows 44px, arrows in line, nothing past the screen, panel scrolls to its end.
45. [Complex: other role] As Vivek, reload, **Product Catalog**, press **?**. **Expected:** the first general heading open, three closed; no **For Admin and GM**. — **Pass** 29 Dec (Claude, as Vivek).
