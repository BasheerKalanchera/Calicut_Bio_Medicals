<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Training Videos Page — Manual E2E Test Plan

**Covers:** `docs/Training-Videos-Page-Implementation-Plan.md`.
**Built:** `8a1cae1`, `98ba3ad`, `6a37745`, `8f1192a`, `39728fb`, `d31f009`, `cc15fab`.
**Where:** Dev.

## Checked against live data

Checked read-only on Dev, 2026-12-26. User list: active users and their
roles. Demo Rep's Opportunities: with Demo Rep's user, role and SBU settings
set and verified.

- **Who sees:** Demo Rep (Sales Staff) 4 videos; Demo Manager (Area Manager),
  Haroon Sidheeq (General Manager) and Abdul Latheef P (Admin) 6 videos;
  Marketing Test User (Marketing User) no page.
- **Who can approve:** n/a — nothing is approved.
- **Who can save:** Demo Rep on their own Opportunity, "SonoScape ultrasound
  for the new wing" (Demo Hospital, Mangaluru), for the documents step.
- **Existing values:** that Opportunity has 0 documents. All six videos are
  uploaded on Dev (Build & Test, 26 Dec).

## Figures and sources

- 4 and 6 videos, 2 "Managers" labels, titles, headings —
  `backend/app/domains/training/videos.py`
- User names and roles — Dev query, 2026-12-26
- Opportunity, hospital, 0 documents — Dev query, 2026-12-26
- Button labels and messages — `TrainingVideosScreen.tsx`,
  `OpportunityDetailScreen.tsx`
- Phone address 10.53.218.1 — this computer's Wi-Fi address on 26 Dec; it can
  change
- 390, 768, 1280 px — test plan template
- 4 MB file limit — `OpportunityDetailScreen.tsx`

**Tags:** `[Simple]` is one click or one check. `[Complex: <reason>]` needs
more care. Steps are grouped by login.

**Phones:** connect the phone to the same Wi-Fi as this computer and open
`http://10.53.218.1:5173/demo`. If it does not open, tell Claude.

## Pre-flight

- P1. [Simple] Restart the Dev backend. — Done (Basheer, 26 Dec)
- P2. [Simple] App open on the computer at `http://localhost:5173/demo`. — Done (Basheer, 26 Dec)

## A — Demo Rep (Sales Staff), computer

1. [Simple] Log in as Demo Rep and open the menu. **Expected:** "Training
   Videos" is the last entry under SALES EXECUTION. — Pass (26 Dec)
2. [Simple] Click Training Videos. **Expected:** the line "Names and figures
   in these videos are examples only."; heading "Targets and planning" with
   "Your target for the quarter" and "Plan your quarter"; "My Work" with "My
   Work for Sales Staff"; "Quarter review" with "Review your quarter". No
   "Managers" label anywhere. — Pass (26 Dec)
3. [Complex: multi-step] Click "Your target for the quarter". **Expected:** a
   black full-page pop-up with the title and Close; "Loading video…", then
   "▶ Play". Click Play. **Expected:** full screen, with sound. — Pass (26 Dec)
4. [Simple] Press Esc once, then Close while it is playing. **Expected:** back
   on the list; no sound carries on. — Pass (26 Dec)
5. [Simple] Click the same video again. **Expected:** "▶ Play" comes at once,
   without downloading again. Close. — Fail (26 Dec): a video opened a second time does not play, computer and phone, until the page is reloaded. Retest after the fix: Pass (26 Dec)
6. [Complex: multi-step] Press F12 → Network → change "No throttling" to
   "Offline". Click "Plan your quarter". **Expected:** "This video couldn't be
   loaded. Check your connection and try again." and "Try again". — Pass (26 Dec, Claude: offline copied by making the page's requests fail, not Chrome's Offline switch)
7. [Simple] Change back to "No throttling" and click "Try again".
   **Expected:** "▶ Play", and the video plays. Close. — Pass (26 Dec, Claude: playing, full screen, not muted; sound not heard)
8. [Complex: multi-step] Reload the page. Set "Offline", then click Training
   Videos in the menu. **Expected:** after a moment, "The list of videos
   couldn't be loaded." with "Try again". Set "No throttling", click "Try
   again". **Expected:** the list appears. — Pass (26 Dec, Claude: offline copied as in step 6)
9. [Complex: cross-screen] Open the Opportunity "SonoScape ultrasound for the
   new wing" (Demo Hospital, Mangaluru) → Documents tab → "+ Add". Choose a
   small picture or PDF under 4 MB with no customer details. **Expected:** it
   is listed; the eye button opens it. — Pass (26 Dec, Claude: a plain dummy picture)
10. [Complex: Claude — cannot be judged by eye] With Demo Rep signed in,
    Claude asks Supabase directly for (a) the managers' video "My Work for
    managers" and (b) the document from step 9. **Expected:** both refused. — Pass (26 Dec: both refused, "Object not found"; Demo Rep's own video came through the same way)
11. [Simple] Click × on that document and confirm "Delete this file?".
    **Expected:** "No documents uploaded yet." — Pass (26 Dec, Claude)
12. [Complex: phone layout] Computer browser at 390, 768 and 1280 px:
    Training Videos list, then one video's pop-up before and after Play.
    **Expected:** titles wrap if needed; Close and Play fully visible; nothing
    runs off the screen. — Pass (26 Dec, Claude: 390 and 768 in a page frame, full window 1284; before Play the Play button covers part of the title inside the video's first picture)

## B — Demo Rep, real phones

13. [Complex: phone layout] Android phone: open Training Videos from the menu.
    **Expected:** the list fits the screen. Tap a video, then "▶ Play".
    **Expected:** full screen with sound. Turn the phone sideways.
    **Expected:** the video fills the width. — Pass (Basheer, 26 Dec)
14. [Complex: multi-step] Android: leave full screen and tap Close while it is
    playing. **Expected:** the list; no sound. — Pass (Basheer, 26 Dec)
15. [Complex: phone layout] iPhone (borrowed): as step 13. **Expected:** Play
    goes to the iPhone's full-screen player with sound, not a small video
    inside the page. — Pending (26 Dec, Basheer: no iPhone test yet; try on a real iPhone once the videos are on UAT, before the team is told). Not yet run (27 Dec): videos on UAT, team already told; a team member with an iPhone is to try it

## C — Demo Manager (Area Manager)

16. [Simple] Open Training Videos. **Expected:** 6 videos; "My Work for
    managers" and "Review your team's quarter" carry a "Managers" label. — Pass (26 Dec, Claude)
17. [Simple] Click "Review your team's quarter", then Play. **Expected:** it
    plays. Close. — Pass (26 Dec, Claude)

## D — Haroon Sidheeq (General Manager)

18. [Simple] Open Training Videos. **Expected:** the menu entry is there; 6
    videos, 2 with "Managers". — Pass (26 Dec, Claude)

## E — Abdul Latheef P (Admin)

19. [Simple] Open Training Videos. **Expected:** the menu entry is last under
    SALES EXECUTION; 6 videos, 2 with "Managers". — Pass (26 Dec, Claude)
20. [Simple] Click My Work, then Opportunity Pipeline, then Training Videos.
    **Expected:** each opens its own screen; no video list left behind on the
    other two. — Pass (26 Dec, Claude)

## F — Marketing Test User (Marketing User)

21. [Simple] Log in and look at the whole menu. **Expected:** no "Training
    Videos"; the menu is as before. — Pass (26 Dec, Claude)
