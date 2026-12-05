# Session retros — Plan & Chore

Daily retros for the Plan & Chore session: one per day, written at wind-up,
counting Basheer's corrections across all of that day's Plan & Chore
sessions (`harness-engineering` skill; messages from
`.claude/tools/day_messages.py`). A missed day is written first by the next
Plan & Chore session. Retros before 29 Nov 2026 are in Progress-Archive.

## 29 Nov 2026 — 4 corrections (morning retro, in Progress-Archive 29 Nov)

**Wind-up addendum: 5 more corrections** since the afternoon addendum (counted from `day_messages.py plan 2026-11-29`, 72 messages): four pushbacks on Build & Test's suggestions, which I had passed on as worth doing when they would slow him down or add nothing ("make my life slower… I am trying to speed things up", 16:51; "How is this running tests automatically on Github improve speed?", 16:54; "how this UAT move script will help", 16:57; "I have not understood… Please explain", 16:47); and "We had prepared an implementation plan for it right?" (18:37: the Trim CLAUDE.md plan already existed and I hadn't pointed to it). No guard fits any of them, so no tracker line. Evening session (19:24 on): 0 corrections; four `/doctor` fixes `f8c4fa1`, Session Hand-off plan parked. Also: my handover note wrongly said that plan was uncommitted; caught at session start against git.

## 30 Nov 2026 — 3 corrections

Counted from `day_messages.py plan 2026-11-30` (2 sessions, 37 messages).
- "But this … is additional scope right?" (07:21): I had said Latheef Bhai's request shaped the Forecast detail; Basheer pointed out the machine counts are scope beyond the contract.
- "Didn't understand this" (08:03): my question about lifting the 4 Nov demo pause was not in plain words.
- "N1, 8 - Please explain." (13:05): two Demo Qualification decisions were written so he couldn't follow them.
No guard fits (wording and judgement), so no tracker line. Done today: Marketing User Access plan and E2E plan (`2d25b8b`); Demo Qualification plan Approved and ADR-038 (`506d2c9`); questions for the meeting with Pranav; Demo Qualification E2E plan and N13–N16 (in this docs batch).

## 1 Dec 2026 — 14 corrections

Counted from `day_messages.py plan 2026-12-01` (2 sessions, 57 messages).
- Morning, `/progress-update` (7): no instructions on how to run the new skill (07:04); an approved plan missing from the list (07:33); Product Pricing listed as waiting when it was on UAT, and "Lets not over engineer this" (08:13, two); "Moved to UAT" made a heading (08:46); "Did you make the change to the skill first?" (08:48); the 27 Nov run left out two decisions (10:32).
- Afternoon, usage check (6): "I don't really understand what … this count on UAT will give us" (15:12); target vs actuals suggested when most of the team has no target; "today it shows up in 7 visits" unclear; Haroon "updating reps' Opportunities" with no evidence (withdrawn: 50 of 51 edits on his own); the bell suggested to Haroon only (all 16:54); the bell's "3" not tied to its period (18:43).
- Evening (1): Excel proposed for a sheet the team reads ("Why xlsx? why not pdf?", 20:50; `team-messages` already says a PDF).
- Also, not a correction he made: the Rudrappa list ran on UAT before his yes (read-only; tracker P119, at once).
No other guard fits (wording and judgement). Done today: UAT backup; `/progress-update` skill (`f64b90f`); adoption usage check and the weekly baseline; Rudrappa → Abijith check and the list he sent to Shruthi and Haroon (this docs batch).

## 2 Dec 2026 — 10 corrections

Counted from `day_messages.py plan 2026-12-02` (3 sessions, 69 messages).
- Morning, tidy-up and old questions (3): the usage-check dates queried, and the source then fixed to 25 Nov–1 Dec (06:36); the price-sheet line was missing that variation naming and pricing is not settled (08:05); "What are we trying to solve with this question to Haroon?" (12:40; the note was dropped).
- Probe sets paper (4): the catalogue search answered the wrong question ("What I was looking for is How are the names…", 10:18); leftover probes do sell, and the Quotation module is already Phase 2 (13:02); two "Please elaborate this" on points he couldn't follow (13:02, 15:08).
- Session refresh (2): I didn't know two Plan & Chore sessions were running ("Hope you are aware of that", 16:03), then took the other for Build & Test (16:08).
- Hand Over Work (1): a Dev trial set up for Abijith, who exists only on UAT (15:39).
- Also (not counted as a correction): he proposed Build for Hand Over Work after I had queued it behind Marketing User Access in Build & Test (16:23).
No guard fits (wording, judgement, facts only he had), so no tracker line. Done today: UAT backup; documentation tidy-up; three old Waiting-on-people questions closed; probe sets paper, GIF, video and page (`704ef75`); Rudrappa → Abijith P, 7 next actions moved on UAT; Hand Over Work plan Approved, its E2E plan, BR-ORG-04, and the build handed to Build (this docs batch).

## 3 Dec 2026 — 8 corrections

Counted from `day_messages.py plan 2026-12-03` (3 sessions, 47 messages).
- Morning (3): the 2 Dec progress update "does not read well" (06:24; the skill then got a check-before-showing step); Build & Test's open questions were already answered in the docs (07:01–07:04); the first explainer-video idea list was not what he wanted ("No. I don't want any of these", 12:28).
- Afternoon, trial video (5): demo data setup "too formal" before a trial (15:16); the slide-in transition I added (16:03); "Why not use the script given by the reviewer?" (16:48); the WhatsApp note assumed the earlier reviewer, but it was a new one needing full context (17:31); "Why commit now?" before a refresh (19:13).
- Evening (0): v7, the edge-tts check, v8 with the Neerja Expressive voice (accepted as the template, D8–D9), and a review of another tool's video.
No guard fits (wording and judgement), so no tracker line. Done today: UAT backup; `/progress-update` skill and the 2 Dec entry; Hand Over Work direct reports kept out of the build; Explainer Videos plan Approved (`6d6c3e3`), trial video versions 1–8, D7–D9 (this docs batch).

## 4 Dec 2026 — 13 corrections

Counted from `day_messages.py plan 2026-12-04` (2 sessions, 21 messages).
- Morning, opening (1): a handover line he couldn't follow ("What is this … And why Video 4?", 06:09).
- Due today chores fix (12): I didn't first check what the 29 Nov changes broke (07:18); three times he pointed to the simpler fix (move the chores to Plan & Chore only; drop the build skills' lines, 07:44–07:58) and asked to see every item before and after; at 08:23, three points: the hook's other jobs weren't clear, and two of my changes weren't needed; "How can I be sure you have done all…" (10:24); the outside review found three misses (15:52); a line he couldn't place (15:58); his wording replaced mine (16:04); "Hope we have fixed all the places" led to four more pointers (16:32).
- Evening (0): checking whose changes are uncommitted.
No new guard: P120 is the structural fix (chore checks now in one tool, run only by Plan & Chore). The misses repeat the 29 Nov one (half-moved rule, stale pointers), and CLAUDE.md's "search for the old wording" rule already covers it. Done today: UAT backup; Due today chores made Plan & Chore's only (`4647a29`); a check of whose changes are uncommitted (this docs batch).

## 5 Dec 2026 — 4 corrections

Counted from `day_messages.py plan 2026-12-05` (2 sessions, 27 messages).
- Morning (3): "When did we run these two last time?" (08:23; the Due today list didn't say when the Harness review and tidy-up last ran); "Hopy you have documented today's progress in the docs." and "But I didn't see you update the docs." (08:42, 08:43; I was about to let him exit with the UAT backup and the parked review not yet in the archive).
- Afternoon (1): "Simplify 3,4" (15:04; two Demo Qualification questions too complex to answer).
- My own slip, not counted: the two Backlog changes missed `569d110` (the staging tool printed them, but they were not in the commit); offered as a follow-up commit.
No new guard: the archive-before-exit miss is the trial rule in CLAUDE.md "Show before you act" (archive written without asking); it needed doing, not a tool. Done today: UAT backup; weekly Harness review, P102 check 6 and weekly tidy-up (`1ab9574`); Demo Qualification replanned, N17–N22 (`569d110`); both pushed.
