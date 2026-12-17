<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# My Work Redesign and Visit Compliance — Manual E2E Test Plan

**Covers:** `docs/My-Work-Redesign-Implementation-Plan.md`.
**Built:** `02b2566`, `50242ba`, `0e1e258` (17 Dec; on `main` since 17 Dec, `640ab2e`).
**Where:** Dev.

**Written ahead of the build (17 Dec).** The new labels below come from the
plan's decisions, not from code. At P3, Build & Test replaces each with the
exact words in the built code.

**When:** every step must pass by the evening of Saturday 19 Dec (D16). Do
not run section C on a Sunday: nothing can then be "due this week" after
today.

**What this test saves on Dev** (Basheer clicks, Claude watches), all as
Fahad: two Calls that close his next actions on "USG M/c - Test Aug 18"
(Aster MIMS Calicut) and "Now fastack lead" (Aster MIMS Calicut), one Visit
on the customer "new customer", and three "zz E2E Redesign" next actions.
Activities can't be deleted, so these stay on Dev.

## Checked against live data

Checked read-only on Dev, 2026-12-17 (15:52), as General Manager (Haroon
Sidheeq), all three RLS settings set and verified (user id set, role General
Manager, SBU empty, as a General Manager has none).

- **Who sees:** Fahad (Sales Staff, Imaging) sees only his own. Fazal (Area Manager, Imaging) manages Fahad. Arun Adarsh (Area Manager, Critical Care) manages Vivek. Basheer K (SBU Manager, Imaging) and Nishad K V (Area Manager, Critical Care) are used for their own lists. Hide-check: Arun must not be offered Fahad, and Fazal must not be offered Vivek
- **Who can approve:** n/a — nothing on My Work is approved, and the customer plans used here are already approved
- **Who can save:** "Done" and "Log Activity" only on one's own rows; a manager looking at a team member gets no buttons (D5)
- **Existing values:** the counts in the list below

Counts on 17 Dec. "High Priority" includes 70 % and above (D4).

- Fahad: Active 6, On Hold 0, High Priority 5, 70%+ 5, Closing date passed 1, Not visited in 30 days 6; next actions 3, all overdue
- Fazal: Active 8, On Hold 0, High Priority 2, 70%+ 2, Closing date passed 2, Not visited 8
- Basheer K: Active 25, On Hold 1, High Priority 1, 70%+ 1, Closing date passed 4, Not visited 22 (23 from 18 Dec, when "zz NA E2E – from hospital visit" (KIMS Hospital Trivandrum) reaches 30 days)
- Nishad K V: Active 8, On Hold 1, High Priority 1, 70%+ 0, Closing date passed 0, Not visited 8
- Vivek: no Active or On Hold Opportunity; next actions 6, all overdue
- Customers on approved Oct–Dec 2026 plans, all planned Monthly: Fahad 1 ("new customer", never visited); Vivek 3 (Test hospital 2, last visit 29 Oct; KIMS Hospital Trivandrum and Test hospital 3, last visit 13 Dec); Arun Adarsh none

Only Monthly exists on Dev, so Weekly, Bi-weekly, Quarterly, "As needed" and
a customer on two plans (D10, D12) are covered by automatic tests (P5).

## Figures and sources

- People, roles, managers, customers, visits, Opportunities, next actions and their dates — Dev read-only check, 2026-12-17 15:52
- Counts per person — counted by script from that check's output, 2026-12-17
- 7, 14, 31 and 92 days, 30 days, 70%, the tabs and the choices — plan D1–D15
- Oct–Dec 2026 is 2026-Q3, from 1 Oct to 31 Dec — `scripts/quarter.py`
- 100 days in B6 — chosen because three of Fahad's Opportunities were at 112 days and the other three at 49 on 17 Dec
- 20 Dec (Sunday, end of this week) and 28 Dec (a Monday, after this week) — calendar
- "Nothing here.", "No approved customer plan for this quarter.", "Showing", "Log Activity", "Done", "Back to Insights" — today's code, read 2026-12-17
- "zz E2E Redesign …" texts — made-up test data

**Tags:** every step starts with `[Simple]` (one click, type or value check)
or `[Complex: <reason>]`. Basheer runs both, from exact instructions; a step
Claude runs says so. Steps are grouped by login. Saves to Dev are "Basheer
clicks, Claude watches".

**Opportunities:** every Opportunity named has its hospital beside it in
brackets. Three are named by the start of their name only.

## Pre-flight

- P1. [Simple] Dev backend restarted since the last backend change of this feature. —
- P2. [Simple] Frontend running; a normal window and a private window ready for switching logins. —
- P3. [Complex: Claude — compares this plan with the built code] Every label, message and mark below replaced with the exact words in the built code. —
- P4. [Complex: Claude — read-only Dev check, announced first] The 17 Dec counts above checked again and updated, with the ₹ totals added. —
- P5. [Complex: Claude — automatic checks] Code review done and its fixes in; backend tests, type check and lint pass. The tests cover: each frequency on its last allowed day and one day over (7, 14, 31, 92); "As needed" never behind; never visited, counted from the first day of the quarter; a Note not counting as a visit; a customer on two plans using the more frequent one. —

## A — Opening screen (Fahad)

1. [Simple] Sign in as Fahad, open My Work. **Expected:** it opens on Summary. Tabs, in order: Summary, My Customers, My Opportunities, My Next Actions. No "Showing" choice, as Fahad is not a manager. —
2. [Simple] Read the six Summary boxes. **Expected:** customers 1, with 1 never visited and 1 behind plan; High Priority 5 (no longer "High priority or 70 %+"); Closing date passed 1; Not visited 6; Overdue 3; due this week 0. —
3. [Complex: six boxes, each opening a tab] Click each box in turn, going back to Summary each time. **Expected:** each opens its own tab with that choice already picked, and the count on the choice is the same as on the box. —

## B — The lists (Fahad)

1. [Simple] My Customers. **Expected:** "new customer", planned visits Monthly, Last visit "Never", marked "Behind plan" (more than 31 days since 1 Oct). —
2. [Simple] Leave My Work, come back, and tap My Opportunities itself, not a Summary box. **Expected:** the drop-down is on "All (6)" and six Opportunities show, highest chance first, then highest value (D17): the 98 % one (Al Shifa Hospital Perinthalmanna) on top, "USG M/c - Test Aug 18" (Aster MIMS Calicut), 35 %, last. —
3. [Simple] Open the drop-down. **Expected:** All (6), High Priority (5), 70%+ (5), Closing date passed (1), Not visited in 30 days (6). No "70 %+ only" tick box anywhere. —
4. [Complex: four choices compared with the list] Pick each of the other four. **Expected:** the rows match the count each time. "USG M/c - Test Aug 18" (Aster MIMS Calicut), 35 %, is missing from High Priority and 70%+. Closing date passed shows only "Test Gate override oppotunity (renamed for TC-19/22)" (Maulana). —
5. [Simple] Look for the days box. **Expected:** it shows only on the "Not visited" choice, at 30. —
6. [Simple] On "Not visited", type 100. **Expected:** three rows: the two at Al Shifa Hospital Perinthalmanna (names starting "New Fastrack" and "Test fast track") and "Test Gate override oppotunity (renamed for TC-19/22)" (Maulana). The count on the choice becomes 3. —
7. [Simple] Tap Summary. **Expected:** the Not visited box is back to 30 days and 6. —
8. [Simple] Tap My Next Actions itself. **Expected:** it opens on "All (3)". The drop-down offers All (3), Overdue (3), Due this week (0), Due later (0). —
9. [Simple] Pick "Due this week", then "Due later". **Expected:** both say "Nothing here." —

## C — Acting on the lists (Fahad; Basheer clicks, Claude watches)

1. [Complex: save to Dev, then counts checked] My Next Actions, "All". On "zz E2E MyWork C2 follow-up" (the Opportunity "USG M/c - Test Aug 18" (Aster MIMS Calicut)), click "Done". Type Call, what was done "zz E2E Redesign C1 call", follow-up "zz E2E Redesign C1 this week", due Sunday 20 Dec. **Expected:** All 3, Overdue 2, Due this week 1, Due later 0. In My Opportunities, Not visited is 5. —
2. [Complex: save to Dev, then counts checked] Same list, on "due today counts as overdue" (the Opportunity "Now fastack lead" (Aster MIMS Calicut)), click "Done". Type Call, "zz E2E Redesign C2 call", follow-up "zz E2E Redesign C2 later", due Monday 28 Dec. **Expected:** All 3, Overdue 1, Due this week 1, Due later 1. Not visited is 4. —
3. [Simple] Read My Next Actions, "All", from the top. **Expected:** the overdue one first ("zz E2E MyWork C6 next Monday"), then "C1 this week", then "C2 later". The last one's due date reads "28 Dec 2026". —
4. [Complex: save to Dev, then three places checked] My Customers, on "new customer", click "Log Activity". Type Visit, notes "zz E2E Redesign C4 visit", next action "zz E2E Redesign C4 next visit", due Monday 28 Dec. **Expected:** Last visit shows today's date (like "18 Dec 2026") and 0 days ago, and the "Behind plan" mark is gone. Summary: 0 never visited, 0 behind plan. My Next Actions: All 4, Due later 2. —

## D — Phone and tablet (Fahad)

Each at 390, 768 and 1280 px wide. Run after section C, so most lists have rows.

1. [Complex: phone layout] Summary. **Expected:** the four tabs stay in one row that slides sideways; every box's words and figures fit, the "behind plan" words included. —
2. [Complex: phone layout] My Customers. **Expected:** a block per customer on the phone, with a "Planned visits" line; nothing runs past the card. —
3. [Complex: phone layout] My Opportunities: open the drop-down, pick every choice, scroll the list. **Expected:** the drop-down is full width on the phone, under the tabs, and stays put while the list scrolls; its longest choice can be read in full; the days box fits. —
4. [Complex: phone layout] My Next Actions: open the drop-down, pick every choice. **Expected:** as in D3; an overdue row and a later row both read clearly in "All". —

## E — Manager looking at a team member (Fazal)

1. [Simple] Sign in as Fazal, open My Work, open "Showing". **Expected:** Me and Fahad only; not Vivek. —
2. [Simple] Pick Fahad, open each tab. **Expected:** Fahad's lists as they were at the end of section C, with no "Done" or "Log Activity" button. Pick Me: Fazal's own lists, with buttons. —
3. [Simple] Menu → Insights → Overdue tab. On Fahad's row, click the overdue next actions count. **Expected:** My Work opens on My Next Actions, on the "Overdue" choice (1), not "All", with Showing on Fahad and "Back to Insights" above. —
4. [Simple] Click "Back to Insights", then Fahad's past closing date count. **Expected:** My Work opens on My Opportunities, on the "Closing date passed" choice (1), showing Fahad. —

## F — Behind plan for a team member (Arun Adarsh)

1. [Simple] Sign in as Arun, open My Work, My Customers, Showing on Me. **Expected:** "No approved customer plan for this quarter." —
2. [Simple] Open "Showing". **Expected:** Me and Vivek only; not Fahad or Nishad K V. Pick Vivek. —
3. [Simple] My Customers. **Expected:** three customers, all Monthly. Test hospital 2 is first and the only one "Behind plan" (last visit 29 Oct 2026). KIMS Hospital Trivandrum and Test hospital 3 (last visit 13 Dec 2026) have no mark, though both have an overdue next action. The Summary box says 1 behind plan. —
4. [Simple] My Opportunities, "All". **Expected:** 0, "Nothing here." —

## G — On Hold and 70%+ (Nishad K V, then Basheer K)

1. [Simple] Sign in as Nishad K V, My Opportunities, "All". **Expected:** 9 rows. "Test demo lead" (Aster MIMS Calicut), 55 %, is first. The "New ICU Monitor" one (Aster DM) is last, marked "On Hold", though its 70 % is the highest chance (D17). —
2. [Complex: one Opportunity looked for under four choices] Pick each of the other four choices. **Expected:** the "New ICU Monitor" one (Aster DM) is in none of them, though it is at 70 %, its closing date (1 Oct) has passed and nobody has visited for over 30 days. Closing date passed is 0. —
3. [Simple] Compare High Priority with 70%+. **Expected:** High Priority 1, "Test demo lead" (Aster MIMS Calicut), 55 %; 70%+ is 0. —
4. [Simple] Sign in as Basheer K, My Opportunities, "All". **Expected:** 26 rows; only "Imaging department refresh" (Baby Memorial Hospital) is marked "On Hold". —
5. [Simple] Pick High Priority, then 70%+. **Expected:** both show 1, "New Cath Lab Equipment" (Aster MIMS Calicut), 75 %. —
6. [Simple] Open the Opportunities screen and find "New Cath Lab Equipment" (Aster MIMS Calicut). **Expected:** no "High Priority" badge on it, as before: the badge rule has not changed (D8). —
7. [Complex: phone layout] My Opportunities, "All", at 390, 768 and 1280 px. **Expected:** the "On Hold" mark fits beside or under the name of "Imaging department refresh" (Baby Memorial Hospital); nothing runs past the card. —
