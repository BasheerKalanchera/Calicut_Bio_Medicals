# Progress Archive — January 2027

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

