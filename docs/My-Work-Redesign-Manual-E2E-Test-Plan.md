<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# My Work Redesign and Visit Compliance — Manual E2E Test Plan

**Covers:** `docs/My-Work-Redesign-Implementation-Plan.md`.
**Built:** `02b2566`, `50242ba`, `0e1e258` (17 Dec; on `main` since 17 Dec, `640ab2e`).
**Where:** Dev.

**Labels checked against the built code on 18 Dec (P3).** Written ahead of
the build on 17 Dec.

**When:** every step must pass by the end of today, Friday 18 Dec (D16). Do
not run section C on a Sunday: nothing can then be "due this week" after
today.

**What this test saves on Dev** (Basheer clicks, Claude watches), all as
Fahad: two Calls that close his next actions on "USG M/c - Test Aug 18"
(Aster MIMS Calicut) and "Now fastack lead" (Aster MIMS Calicut), one Visit
on the customer "new customer", and three "zz E2E Redesign" next actions.
Activities can't be deleted, so these stay on Dev.

## Checked against live data

Checked read-only on Dev, 2026-12-18, by running the screen's own server code
as each person, all three RLS settings set and verified (first checked
2026-12-17).

- **Who sees:** Fahad (Sales Staff, Imaging) sees only his own. Fazal (Area Manager, Imaging) manages Fahad; Fazal is also offered Demo Rep and Demo Manager. Arun Adarsh (Area Manager, Critical Care) manages Vivek. Basheer K (SBU Manager, Imaging) and Nishad K V (Area Manager, Critical Care) are used for their own lists. Hide-check: Arun must not be offered Fahad, and Fazal must not be offered Vivek
- **Who can approve:** n/a — nothing on My Work is approved, and the customer plans used here are already approved
- **Who can save:** "Done" and "Log Activity" only on one's own rows; a manager looking at a team member gets no buttons (D5)
- **Existing values:** the counts in the list below

Counts on 18 Dec, with ₹ totals in lakhs. "High Priority" includes 70 % and above (D4).

- Fahad: All 6 (95), High Priority 5 (78), 70%+ 5 (78), Closing date passed 1 (20), Not visited 6 (95); next actions 3, all overdue
- Fazal: All 8 (139), High Priority 2 (24), 70%+ 2 (24), Closing date passed 2 (24), Not visited 8 (139); next actions 3, all overdue; no planned customer
- Basheer K: All 26 (231.50), one of them On Hold, High Priority 1 (10), 70%+ 1 (10), Closing date passed 4 (15), Not visited 22 (201.50); 23 from 19 Dec, when "zz NA E2E – from hospital visit" (KIMS Hospital Trivandrum) reaches 30 days
- Nishad K V: All 9 (47), one of them On Hold, High Priority 1 (2.50), 70%+ 0, Closing date passed 0, Not visited 8 (27)
- Vivek: 1 Active Opportunity (6.60), "EDAN iX10 patient monitors" (Demo Hospital, Kottayam)
- Customers on approved Oct–Dec 2026 plans, all planned Monthly: Fahad 1 ("new customer", never visited, no open next action there); Vivek 3 (KIMS Hospital Trivandrum, Demo Hospital, Kollam and Demo Hospital, Kottayam, all visited 17 Dec); Arun Adarsh 1 (aster medicity, visited 17 Dec)

Only Monthly exists on Dev, so Weekly, Bi-weekly, Quarterly, "As needed" and
a customer on two plans (D10, D12) are covered by automatic tests (P5).

## Figures and sources

- People, roles, managers, customers, visits, Opportunities, next actions, dates and ₹ totals — Dev read-only check, 2026-12-18
- Counts per person — from the screen's own server code, 2026-12-18
- 7, 14, 31 and 92 days, 30 days, 70%, the tabs and the choices — plan D1–D15
- Oct–Dec 2026 is 2026-Q3, from 1 Oct to 31 Dec — `scripts/quarter.py`
- 100 days in B6 — chosen because three of Fahad's Opportunities were at 112 days and the other three at 49 on 17 Dec
- 20 Dec (Sunday, end of this week) and 28 Dec (a Monday, after this week) — calendar
- Every label, button and date style below — built code, read 2026-12-18
- A next action due today counts as overdue on both Summary boxes — plan D19; the Insights count includes today too (server code, read 2026-12-18)
- "zz E2E Redesign …" texts — made-up test data

**Tags:** every step starts with `[Simple]` (one click, type or value check)
or `[Complex: <reason>]`. Basheer runs both, from exact instructions; a step
Claude runs says so. Steps are grouped by login. Saves to Dev are "Basheer
clicks, Claude watches".

**Opportunities:** every Opportunity named has its hospital beside it in
brackets. Three are named by the start of their name only.

## Pre-flight

- P1. [Simple] Dev backend restarted since the last backend change of this feature. **Pass** (18 Dec): backend started 18 Dec 05:49, after the last backend change.
- P2. [Simple] Frontend running; a normal window and a private window ready for switching logins. **Pass** (18 Dec).
- P3. [Complex: Claude — compares this plan with the built code] Every label, message and mark below replaced with the exact words in the built code. **Pass** (18 Dec): labels matched; C4 changed to cover D19, E3 count updated to match.
- P4. [Complex: Claude — read-only Dev check, announced first] The 17 Dec counts above checked again and updated, with the ₹ totals added. **Pass** (18 Dec): Fahad's, Fazal's and Nishad K V's counts as before; Vivek's and Arun Adarsh's data had changed, so E1 and F are updated.
- P5. [Complex: Claude — automatic checks] Code review done and its fixes in; backend tests, type check and lint pass. The tests cover: each frequency on its last allowed day and one day over (7, 14, 31, 92); "As needed" never behind; never visited, counted from the first day of the quarter; a Note not counting as a visit; a customer on two plans using the more frequent one. **Pass** (18 Dec): review recorded (17 Dec), no app code changed since `0e1e258`; backend 2044 passed, 10 skipped; ruff, type check and lint clean; screen tests 118 passed; each listed case has a test (Notes are excluded by the activity type table: only Visit, Call, Meeting and Email count).

## A — Opening screen (Fahad)

1. [Simple] Sign in as Fahad, open My Work. **Expected:** it opens on Summary. Tabs, in order: Summary, My Customers, My Opportunities, My Next Actions. No "Showing" choice, as Fahad is not a manager. **Pass** (18 Dec).
2. [Simple] Read the six Summary boxes. **Expected:** "My customers this quarter (Oct–Dec 2026)" 1, with 1 never visited, 1 behind plan and 0 overdue next action; High Priority 5, ₹ 78 lakhs (no longer "High priority or 70 %+"); Closing date passed 1, ₹ 20 lakhs; Not visited in 30+ days 6, ₹ 95 lakhs; Overdue next actions 3; Next actions due this week 0. **Pass** (18 Dec).
3. [Complex: six boxes, each opening a tab] Click each box in turn, going back to Summary each time. **Expected:** each opens its own tab with that choice already picked, and the count on the choice is the same as on the box. **Pass** (18 Dec).

## B — The lists (Fahad)

1. [Simple] My Customers. **Expected:** "new customer", planned visits Monthly, Last visit "Never", marked "Behind plan" (more than 31 days since 1 Oct). **Pass** (18 Dec).
2. [Simple] Leave My Work, come back, and tap My Opportunities itself, not a Summary box. **Expected:** the drop-down is on "All (6)" and six Opportunities show, highest chance first, then highest value (D17): the 98 % one (Al Shifa Hospital Perinthalmanna) on top, "USG M/c - Test Aug 18" (Aster MIMS Calicut), 35 %, last. **Pass** (18 Dec).
3. [Simple] Open the drop-down. **Expected:** All (6), High Priority (5), 70%+ (5), Closing date passed (1), Not visited in 30 days (6). No "70 %+ only" tick box anywhere. **Pass** (18 Dec).
4. [Complex: four choices compared with the list] Pick each of the other four. **Expected:** the rows match the count each time. "USG M/c - Test Aug 18" (Aster MIMS Calicut), 35 %, is missing from High Priority and 70%+. Closing date passed shows only "Test Gate override oppotunity (renamed for TC-19/22)" (Maulana). **Pass** (18 Dec).
5. [Simple] Look for the days box. **Expected:** "Not visited for (days)" shows only on the "Not visited" choice, at 30. **Pass** (18 Dec).
6. [Simple] On "Not visited", type 100. **Expected:** three rows: the two at Al Shifa Hospital Perinthalmanna (names starting "New Fastrack" and "Test fast track") and "Test Gate override oppotunity (renamed for TC-19/22)" (Maulana). The choice reads "Not visited in 100 days (3)". **Pass** (18 Dec).
7. [Simple] Tap Summary. **Expected:** the Not visited box is back to 30 days and 6. **Pass** (18 Dec).
8. [Simple] Tap My Next Actions itself. **Expected:** it opens on "All (3)". The drop-down offers All (3), Overdue (3), Due this week (0), Due later (0). **Pass** (18 Dec).
9. [Simple] Pick "Due this week", then "Due later". **Expected:** both say "Nothing here." **Pass** (18 Dec).

## C — Acting on the lists (Fahad; Basheer clicks, Claude watches)

1. [Complex: save to Dev, then counts checked] My Next Actions, "All". On "zz E2E MyWork C2 follow-up" (the Opportunity "USG M/c - Test Aug 18" (Aster MIMS Calicut)), click "Done". Type Call, what was done "zz E2E Redesign C1 call", follow-up "zz E2E Redesign C1 this week", due Sunday 20 Dec, then "Complete". **Expected:** All 3, Overdue 2, Due this week 1, Due later 0. In My Opportunities, Not visited is 5. **Pass** (18 Dec).
2. [Complex: save to Dev, then counts checked] Same list, on "due today counts as overdue" (the Opportunity "Now fastack lead" (Aster MIMS Calicut)), click "Done". Type Call, "zz E2E Redesign C2 call", follow-up "zz E2E Redesign C2 later", due Monday 28 Dec, then "Complete". **Expected:** All 3, Overdue 1, Due this week 1, Due later 1. Not visited is 4. **Pass** (18 Dec).
3. [Simple] Read My Next Actions, "All", from the top. **Expected:** the overdue one first ("zz E2E MyWork C6 next Monday"), then "C1 this week", then "C2 later". The first one's due column reads "… days overdue", the second "Sun 20 Dec 2026", the last "28 Dec 2026". **Pass** (18 Dec).

3b. [Simple] In the private window, sign in as Fazal, open My Work, My Customers, and pick Fahad in "Showing". Run before step 4, which removes the mark. **Expected:** "new customer", Last visit "Never", marked "Behind plan", with no "Log Activity" button. **Pass** (18 Dec).

4. [Complex: save to Dev, then three places checked] My Customers, as Fahad in the normal window, on "new customer", click "Log Activity". Type Visit, notes "zz E2E Redesign C4 visit", next action "zz E2E Redesign C4 next visit", due today, later than the time now, then "Log". **Expected:** Last visit reads "18 Dec 2026 · 0 days ago", Next action due reads "Today" with the time, and the "Behind plan" mark is gone. Summary: 0 never visited, 0 behind plan, 1 overdue next action (D19), and Overdue next actions 2. My Next Actions: All 4, Overdue 2, Due later 1. **Pass** (18 Dec).

## D — Phone and tablet (Fahad)

Each at 390, 768 and 1280 px wide. Run after section C, so most lists have rows.

1. [Complex: phone layout] Summary. **Expected:** the four tabs stay in one row that slides sideways; every box's words and figures fit, the "behind plan" words included. **Pass** (18 Dec). Measured by Claude in page frames at 390, 768 and 1280 px.
2. [Complex: phone layout] My Customers. **Expected:** a block per customer on the phone, with a "Planned visits" line; nothing runs past the card. **Pass** (18 Dec). Measured by Claude in page frames at 390, 768 and 1280 px.
3. [Complex: phone layout] My Opportunities: open the drop-down, pick every choice, scroll the list. **Expected:** the drop-down is full width on the phone, under the tabs, and stays put while the list scrolls; its longest choice can be read in full; the days box fits. **Pass** (18 Dec). Measured by Claude in page frames at 390, 768 and 1280 px.
4. [Complex: phone layout] My Next Actions: open the drop-down, pick every choice. **Expected:** as in D3; an overdue row and a later row both read clearly in "All". **Pass** (18 Dec). Measured by Claude in page frames at 390, 768 and 1280 px.

## E — Manager looking at a team member (Fazal)

1. [Simple] Sign in as Fazal, open My Work, open "Showing". **Expected:** Me, Fahad, Demo Rep and Demo Manager; not Vivek. **Pass** (18 Dec).
2. [Simple] Pick Fahad, open each tab. **Expected:** Fahad's lists as they were at the end of section C, with no "Done" or "Log Activity" button. Pick Me: Fazal's own lists, with buttons. **Pass** (18 Dec).
3. [Simple] Menu → Insights → Overdue tab. On Fahad's row, click the overdue next actions count. **Expected:** My Work opens on My Next Actions, on the "Overdue" choice (2), not "All", with Showing on Fahad and "Back to Insights" above. **Pass** (18 Dec).
4. [Simple] Click "Back to Insights", then Fahad's past closing date count. **Expected:** My Work opens on My Opportunities, on the "Closing date passed" choice (1), showing Fahad. **Pass** (18 Dec).

## F — A team member's customer plan (Arun Adarsh)

1. [Simple] Sign in as Arun, open My Work, My Customers, Showing on Me. **Expected:** one customer, aster medicity, Monthly, last visit "17 Dec 2026 · 1 day ago", no "Behind plan" mark. **Pass** (18 Dec).
2. [Simple] Open "Showing". **Expected:** Me and Vivek only; not Fahad or Nishad K V. Pick Vivek. **Pass** (18 Dec).
3. [Simple] My Customers. **Expected:** three customers, all Monthly, all "17 Dec 2026 · 1 day ago", none marked "Behind plan", no "Log Activity" button. KIMS Hospital Trivandrum is first and reads "2 days overdue" under Next action due, yet has no mark; Demo Hospital, Kollam reads "—"; Demo Hospital, Kottayam reads "Thu 24 Dec 2026". The Summary box says 3, 0 behind plan, 1 overdue next action. **Pass** (18 Dec).
4. [Simple] My Opportunities, "All". **Expected:** 1, "EDAN iX10 patient monitors" (Demo Hospital, Kottayam), 98 %, with no "Log Activity" button. **Pass** (18 Dec).

## G — On Hold and 70%+ (Nishad K V, then Basheer K)

1. [Simple] Sign in as Nishad K V, My Opportunities, "All". **Expected:** 9 rows. "Test demo lead" (Aster MIMS Calicut), 55 %, is first. The "New ICU Monitor" one (Aster DM) is last, marked "On Hold", though its 70 % is the highest chance (D17). **Pass** (18 Dec).
2. [Complex: one Opportunity looked for under four choices] Pick each of the other four choices. **Expected:** the "New ICU Monitor" one (Aster DM) is in none of them, though it is at 70 %, its closing date (1 Oct) has passed and nobody has visited for over 30 days. Closing date passed is 0. **Pass** (18 Dec).
3. [Simple] Compare High Priority with 70%+. **Expected:** High Priority 1, "Test demo lead" (Aster MIMS Calicut), 55 %; 70%+ is 0. **Pass** (18 Dec).
4. [Simple] Sign in as Basheer K, My Opportunities, "All". **Expected:** 26 rows; only "Imaging department refresh" (Baby Memorial Hospital) is marked "On Hold". **Pass** (18 Dec). Checked by Claude.
5. [Simple] Pick High Priority, then 70%+. **Expected:** both show 1, "New Cath Lab Equipment" (Aster MIMS Calicut), 75 %. **Pass** (18 Dec). Checked by Claude.
6. [Simple] Open the Opportunities screen and find "New Cath Lab Equipment" (Aster MIMS Calicut). **Expected:** no "High Priority" badge on it, as before: the badge rule has not changed (D8). **Pass** (18 Dec). Checked by Claude on the Pipeline card.
7. [Complex: phone layout] My Opportunities, "All", at 390, 768 and 1280 px. **Expected:** the "On Hold" mark fits beside or under the name of "Imaging department refresh" (Baby Memorial Hospital); nothing runs past the card. **Pass** (18 Dec). Measured by Claude in page frames at 390, 768 and 1280 px.
