# Progress Archive — January 2027

## 1 Jan — Thalassery hospitals on UAT, double check (Plan & Chore 1)
- Basheer asked to double check the zone of the Thalassery hospital on Gopika's plan. `uat_thalassery_check.py` (scratchpad;
  Basheer's yes; read-only, rolled back, 05:32). Confirmed: "Indhira Gandhi Coperative Hospital Thalassery" is under Kozhikode
  (added by Fazal 4 Sep, last changed by Fazal 21 Oct).
- 11 customers matched, all Thalassery: 8 under Kannur, 2 under Kozhikode (the one above and "Micro health laboratories,
  thalassery"), 1 under North Kerala with no district ("Josgiri hospital Thalassery", added by Nishad).
- Possible duplicates: "Coperative Hospital Thalassery" and "Thalassery Co-Operative Hospital" (both Kannur, both added by Fazal),
  perhaps the Indhira Gandhi one too; "Jose giri hospital, thalasseri" and "Josgiri hospital Thalassery".
- **Awaited:** Basheer on asking Fazal, Gopika and Nishad which are the same place, then correcting the zones. Nothing changed on UAT.

## 1 Jan — Customer list on UAT: zones and duplicates (Plan & Chore 1)
- Basheer asked for other inconsistencies like Thalassery. Read-only script in the scratchpad, `uat_customer_zone_check.py` (his yes;
  rolled back, 06:04; full list in `customer_zone_check.txt` there, not in the project). 981 customers read; hits sorted by hand.
- **Wrong district: 3** (two Thalassery ones under Kozhikode; CRAFT Kodungallur under Ernakulam, should be Thrissur).
- **No district: 22** filed at region level: 11 added by Nishad, 4 Shruthi, 3 Arun, 2 Haroon, 1 Fazal, 1 with no name. Of these, two
  Palakkad customers are under North Kerala (Palakkad is in South Kerala) and one Mangalore hospital is under North Kerala.
- **Likely duplicates: 13 sets, 27 records**; 2 more pairs to ask about. The other name matches are different places or chain branches.
- Limits: only towns in the script's own list (general knowledge) are caught; Bangalore's zones are not checked by area.
- Note to Fazal, Gopika and Nishad on Thalassery drafted in chat; not known to be sent. Nothing changed on UAT.

## 1 Jan — "How do I…?" page: four people-changes answers approved (Plan & Chore 2)
- 31 Dec docs batch committed and pushed, `e7324e6`.
- Basheer approved all four answers; now in `docs/How-Do-I-Page-Implementation-Plan.md`, section 7d, so step 1 is done. Words compared by
  script with the draft page he read: 4 of 4 the same; longest 1,440 characters (limit 2,000).
- One line added first, where an Opportunity's **Owner** is changed (joining, New zone): the previous owner's open next action doesn't
  move. Claude's first wording only said "close it"; the code showed closing needs a follow-up, which stays with the person closing
  unless **Assign To** is changed (`_require_follow_up_exemption`; `CloseReminderModal.tsx`), so the line now says to pick the new owner.
- Help has no numbered lists or sub-headings (`HelpText.tsx`: bold and bullets only), so 7d types the numbers and uses bold lines.
- Basheer saw the four answers in the app's own help panel (scratch page `people-changes-app-look.html`, beside the draft page) and chose
  proper numbered steps: D25, in build step 3. No wording loaded so far has a numbered line, so today's help won't change.

## 1 Jan — Keeping customer data right: discussion (Plan & Chore 1)
- Cause read in the code: **New Customer** fills in the person's own main zone and the app accepts a whole region (`AddCustomerModal.tsx:124`,
  `account/service.py:77`). That this explains Nishad's 11 is a guess; the main zone was not checked on UAT.
- After the double-save fix reached UAT (25 Oct), 5 of the 13 likely duplicate sets got a new copy, so the 8 Oct condition for looking at more
  safeguards is met, if the team confirms they are duplicates.
- **Basheer:** a big build is too much for about 5% of customers; prefers a one-time clean-up and a periodic check by managers or Admin.
- **Suggested, not yet agreed:** (1) zone notes, one per person (fixes 25 of 38 problems); (2) clean up only the 6 duplicate sets with
  Opportunities, Radians and Thalassery Co-operative first; (3) one small app change, no whole region as a customer's zone (needs
  Haroon); (4) a monthly run of the check, new cases to each manager. Duplicate plan parts B, C, D, the town check, manager
  notification and Admin approval left out for now.
- Full list kept outside the project: `C:\Backups\CabioUAT\data_consistency_reports\drafts\Customer-Zone-Check-2027-01-01.txt`.

## 1 Jan — UAT backup (Plan & Chore 1)
- `cabio_uat_2027-01-01_0644.dump`, 1,347,419 bytes, 577 entries; Basheer's yes. 17 Dec dump pruned, 14 kept. Copied to Google Drive (Basheer).
  Docker didn't close within 30 seconds after the backup, so the script forced it, as on 31 Dec.

## 1 Jan — Targets and plans, ninth check, morning (Plan & Chore 1)
- `scripts/uat_q4_planning_progress.py` run on UAT for 2026-Q4 (Basheer's yes; read-only, rolled back, 06:51; amounts kept
  out of this file). Ravi Kumar left out.

| January–March 2027 | 31 Dec, 16:22 | 1 Jan, 06:51 |
|---|---|---|
| Targets set | 11 of 12 (Nandana missing) | 11 of 12 (Nandana missing) |
| Plans approved | 8 (Fahad, Shruthi, Nishad, Om, Arun, Vivek, Naeem, Gopika) | 10 (the same 8, Abijith and Dhanushma) |
| Plans waiting for approval | 2 (Fazal, Abijith) | 1 (Fazal) |
| Plans rejected | 0 | 0 |
| Plans in draft | 0 | 0 |
| Not started | 2 (Dhanushma, Nandana) | 1 (Nandana) |

- Abijith's plan was corrected to lakhs on 31 Dec and equals the target; so does Dhanushma's. Naeem's plan still has nothing under
  My Team. AJ Hospital is still on both Fazal's and Fahad's plans, amounts unchanged. Brands: 9 with a target, 10 without, as before.

## 1 Jan — Payment terms: sales re-checked on UAT (Plan & Chore 1)
- Basheer asked for new instalment cases since 11 Nov. Scratchpad `uat_payment_terms_check.py` (his yes; read-only, rolled back, UAT at
  0077): 91 sales at Order or later, or Won (28 open, 63 Won); payment wording found by words, every hit read by hand.
- **Won with "full payment received" ticked, but the sale's own notes say money is still due: 12 of 24** (full value 116.29 L; the amount due
  isn't known): AMS Kochi CTG F6; BMH Calicut Oxymag and H100B; Cortex Spine P9 Elite; EMS Cherpulassery; Eranad anaesthesia machine and E2;
  Gulf Laboratory; IQRAA Padne; Malabar Hospital Manjeri E1; Orchid anaesthesia machine; SABA S50 Elite and E2. Gulf, IQRAA and SABA had been
  moved back on 13 Nov and were marked Won again on 7, 7 and 4 Dec. Aster MIMS Kotakkal CX10: unclear.
- **Won without the tick (39): notes show money due on 7** (93.83 L): Mangala S80, EMC Edavanna, NC Mukkam P11 Elite, Hayath, Nanma,
  Orchid F6, ALMAS Holter (last note 6 Oct). Unclear: 7 more. No payment wording: 19, and 1 more with the tick.
- **New instalment sales:** open, Mihras F3 CTG (advance + 4 months); Won, Eranad ×2 and Orchid anaesthesia (6-month post-dated cheques),
  Slide Diagnostic (1-year EMI, later noted as paid). Bank loan, open: Aarvi.
- Basheer asked if old Won sales can simply be ignored; Claude suggests yes for payment terms, no for money still due. Nothing changed on UAT. **Awaited:** whether to ask the owners about the 19.

## 1 Jan — Journal entry skill: late docs batches (Plan & Chore 2)
- Basheer asked how `/progress-update` copes when a day's docs batch is committed the next morning (31 Dec's were, on 1 Jan). With his yes,
  the skill's "Gather" part now counts a docs batch under the day in its title, and uses the handover notes as they stood that day.

## 1 Jan — "How do I…?" page: step 2 recorded in the plan (Plan & Chore 2)
- Message from Build & Test, passed on by Basheer: step 2 is built (`3b09d0e`, Dev database 0081), please update the plan. Checked against the
  commit, then the plan's status and progress and the help editor plan's status updated. Step 3 waits for Basheer's yes.

## 1 Jan — "How do I…?" page: step 3 recorded in the plan (Plan & Chore 2)
- Message from Build & Test, passed on by Basheer: step 3 is built (`0f794c7`), not yet checked in a browser. Checked against the code, then
  the plan and the help editor plan updated; Basheer's two choices of 1 Jan added as D26 (search on the FAQs tab) and D27 (no limit of 20).
- One case differs from the message: taking a question off its only screen (possible for a common task) saves without asking
  (`QuestionEditor.tsx` asks only when more than one screen is touched). Told Basheer.

## 1 Jan — "How do I…?" page: step 3 browser check on Dev (Plan & Chore 2)
- Read-only, asked for by Basheer; help saves were blocked in the test tab and none was sent. As Vivek: `?` on My Work and Opportunity Pipeline fine,
  Help Pages not in the menu. As Haroon: 38 screens, 252 questions; search (answer text, no match, clear), Preview with numbered steps, the box
  naming screens with "(being removed)", and unsaved title kept while a question is open all worked.
- Noticed: the FAQs tab shows questions in no clear order (Stagnant Opportunities, Opportunity page, Opportunity Pipeline…).
- At phone width (390) nothing ran off the side on both tabs and both editors.
- Left: one real save and a look at 390, 768 and 1280, by Basheer. New wording for Help Pages' own help drafted and shown, as the text
  agreed 29 Dec describes the old screen. **Approved by Basheer, 1 Jan**; in the plan, 7c.
- Entered on Dev the same day with Basheer's yes, as Haroon: 11 saves (the purpose and ten questions, typed over the ten old ones), all read back after
  a reload and the same as the plan. First real saves on the new screen; no errors. Build & Test had saved nothing there. Four old answers have no
  question of their own now: "No help yet", how sections open, "Tip for managers", leaving without saving.
- Widths 390, 768 and 1280 checked by Claude at Basheer's request: both tabs, both editors, and `?` with all ten questions open; nothing past the edge.
  Only cut text on Help Pages: a long question in its one-line box at 390 (normal for a text box). Seen at 390 in the top bar, not part of this step: the name shows as
  "Har…" and the logo and Sign out are very small. Build & Test's step 4 edits were already in the running app, so the `?` panel was its unfinished version.

## 1 Jan — Sales review report: Oct–Dec results and Jan–Mar gaps (Plan & Chore 1)
- Three read-only UAT checks (Basheer's yes to each; rolled back): products and prices on sales Won in Oct–Dec 2026, the open pipeline, and
  each person's target, plan, credit share and expected sales. Scripts and saved results in the scratchpad; nothing changed on UAT.
- **Oct–Dec 2026:** 37 sales Won, 600.58 L as entered, about 289.72 L with two wrong prices put right. Area Managers with teams about
  143.90 L against 485.70 L (30%). 16 sales (173.49 L) have notes suggesting payment due. 26 more Won sales (166.81 L) have no Won date.
- **Jan–Mar 2027:** Area Managers' target 610.50 L; expected sales dated in the quarter 72.75 L, so 537.75 L short; another 591.98 L has a passed
  closing date. 211 open Opportunities: 152 with no closing date, 51 passed, 8 in the quarter; 52 have no product.
- 8 wrong unit prices (rupees typed as lakhs, and similar), likely prices checked against the UAT catalog. Karuna's two were corrected during the day.
- Since the 06:51 check: Fazal's plan approved; Nandana's target (50 L) set, plan still not started.
- Report, outside the project: `C:\Backups\CabioUAT\data_consistency_reports\drafts\Sales-Review-2027-01-01.html`; reviewed twice from comments
  Basheer passed on, then "within 1 week" in place of 8 January (Basheer). The two earlier versions in that folder are not to be sent.
- **Awaited:** Basheer sends it to Haroon; the earlier 19-sales payment question is largely covered by its to-do lists. Suggested, not answered:
  a too-high price warning and the gap on Target vs Actuals; Payment Terms on hold until basic details are kept up to date; a separate usage report.
- **Evening:** title changed to name both quarters (Basheer). PDF copy in the same folder, 24 pages, all lists opened. WhatsApp message to Haroon
  drafted in chat, with one question: Nandana's target (50 L) equals Naeem's whole team target; is that intended? Not known to be sent.
- Nandana's target was entered between 06:51 and 15:34 (saved UAT read); who entered it was not checked. Naeem's approved plan is 86.50 L
  against the 50 L target, with nothing under My Team.

## 2 Jan — UAT backup (Plan & Chore 1)
- `cabio_uat_2027-01-02_0610.dump`, 1,354,595 bytes, 577 entries; Basheer's yes. `cabio_uat_2026-12-18_0513.dump` pruned, 14 kept.
  Docker was already running, so the script left it open. Copy to Google Drive: Basheer, awaited.
- Update: copied to Google Drive (Basheer).

## 2 Jan — Sales review report sent to Haroon (Plan & Chore 1)
- Sent by Basheer as the HTML file, `Sales-Review-2027-01-01.html` (drafts folder, outside the project).
- **Awaited:** Haroon on whether Nandana's target (50 L) being equal to Naeem's whole team target is intended.

## 2 Jan — No work on new features for now (Plan & Chore 2)
- Basheer, asked about Demo Qualification point 1: "No work on any new features" until adoption of the current features and data quality go up.
  Recorded in the Backlog ("Adoption first") and the Demo Qualification plan (N20, now parked; the review's open points are not answered).
- Also waiting under this: My Scorecard's plan and the Duplicate Opportunity warning.
- **Payment Terms parked too, and a correction:** the 1 Jan entry (Plan & Chore 1) lists the hold as a suggestion not answered. It was Basheer's own
  point, 1 Jan 11:16: "what is the point in building this now when the basic details are not being kept upto date at opportunity level". Confirmed by
  Basheer 2 Jan: parked until basic Opportunity details are captured properly. Plan and Backlog updated.
- **"How do I…?" page goes on (Basheer, 2 Jan):** Build & Test finishes it on Dev, because it helps adoption. Step 4's code is pushed (`09d1a06`);
  left are the 7c and 7d answers and the Dev test. Plan updated. When it goes to UAT is not decided.

## 2 Jan — UAT: customers in nobody's Jan–Mar plan (Plan & Chore 1)
- Read-only check, Basheer's yes, 2 Jan 08:01 (`uat_unplanned_customers.py`, scratchpad; the first run was too slow and was stopped, then run with faster queries). Full list: `C:\Backups\CabioUAT\data_consistency_reports\drafts\Customers-in-No-Plan-2027-01-02.txt`, never into the project.
- 982 customers: 109 in a Jan–Mar plan, 873 in nobody's. 12 plans, all approved (Om's included); none for Nandana.
- Of the 873: 114 have open Opportunities (124, ₹1,789.78 L); 759 have none (41 never any activity, 347 no contact person). All 982 are Not Classified for Business Potential, so they can't be sorted by it.
- The 124: 17 at Order or later (₹304.84 L), 25 at Qualified to Negotiation (₹354.58 L), 67 at Lead (₹1,005.11 L), 15 on hold (₹125.25 L). Of the 25, 11 have a closing date already past and 13 have none.
- Basheer: customer clean-up comes after the sales review (about 1 week).
- Readable PDF, same folder: `Customers-in-No-Plan-2027-01-02.pdf` (the .txt is the raw list). Checked against the sent sales review report: all 17 at Order or later are in it, as open Opportunities with a passed or missing closing date.
- Basheer, 2 Jan: the 17 should go into the plans too; rating hospitals becomes the first step of the next planning cycle (Backlog).
- Double check on UAT, read-only, 08:42 (`uat_plan_double_check.py`, Basheer's yes): the same 114 customers and 124 Opportunities, none of them in the 12 approved plans (109 customers). Two are probably planned under another copy: Radians Health Care, Thrissur (Arun) and Thiruvalla Medical Mission Hospital (Vivek). The second pair is not yet in the duplicates PDF.
- List for the teams, by team and person (Basheer's idea): `Customers-to-Add-to-Plans-by-Team-2027-01-02.pdf`, same folder; not sent. Plan for the clean-up drafted for Basheer's comments, not started.

## 2 Jan — Commission paid on a sale: Latheef Bhai's request (Plan & Chore 2)

Latheef Bhai asked for commission paid on a sale to be recorded in Sales OS
and deducted, so that it is not missed when incentives are worked out.
Basheer agreed to keep it separate from Payment Terms, as a Phase 2 item
(Backlog "Commission paid on a sale"). Basheer sent Latheef Bhai
four questions the same day: who receives it, who approves it and any limit,
when it is known, and how it affects the rep's incentive. The note also asks
whether Accounts can write the customer and Opportunity name against every
commission payment until this is built. Waiting for the answers.

## 2 Jan — Area Managers' meeting, Monday 4 Jan (Plan & Chore 1)
- Basheer and Haroon discussed the sales review and the customers in no plan, and will walk the Area Managers through the reports on Monday 4 Jan.
  WhatsApp note to the Area Managers' group, asking for a time, sent by Basheer. **Awaited:** their times.
- Two-page PDF for the group, outside the project: `C:\Backups\CabioUAT\data_consistency_reports\drafts\Area-Managers-Meeting-Page-2027-01-04.pdf`.
  PDF and its own WhatsApp note sent to the group by Basheer, 2 Jan. Page 1: the 124 in no plan; page 2: the 98 at customers already in a plan. Goal in it (Basheer's words): get ₹540 L of closures to meet the Jan–Mar target.
- Made from the saved 1 and 2 Jan UAT reads, no new UAT query. The sales review's 203 Opportunities needing a closing date were matched one by one with
  the no-plan list: 105 are in it, 98 (₹1,434.99 L) belong to customers already in a plan. With the 124 in no plan (₹1,789.78 L): ₹3,224.77 L. Against the sales review's 211: 124 + 98 − 15 on hold + 4 in a plan and dated this quarter = 211.
- To ask Nishad: PMSA Cooperative Hospital, Edan CX10 Lead at ₹18 L (catalog 0.85 L).
- Third WhatsApp note sent to the group by Basheer, 2 Jan: how to find the Opportunities to correct (My Work, My Opportunities, list "All";
  Area Managers pick a name under "Showing"). Text only in the chat; steps read from the UAT code, not tried on screen. **Awaited:** corrections before Monday.

## 2 Jan — Brand targets checked on UAT: no change since 1 Jan (Plan & Chore 1)
- Basheer saw a different target on screen and asked what changed. Scratchpad `uat_brand_target_changes.py` (his yes; read-only, rolled back, 13:23).
- No Jan–Mar 2027 brand target was changed on or after 1 Jan. Critical Care's were last saved on 25 Dec; SonoScape's on 29 Dec 11:07, by Haroon.
- The Company target on Target vs Actuals adds up the brand targets; the sales review's and the PDF's figure adds up the Area Managers' own
  targets. They are two different figures, 8.25 L apart.
