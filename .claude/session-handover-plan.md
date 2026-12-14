# Handover — Plan & Chore session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Build & Test
keeps its own note: `.claude/session-handover-build.md`. Only the Plan & Chore
session edits this note._

- **NOW (14 Dec) — weekly Harness Engineering review, items left** (archive 13–14 Dec; `docs/Process-Improvements.md` "For the next review"). 14 Dec: UAT backup + Drive done. Item 1 built 14 Dec (archive 14 Dec): shell guard check 7, staging only with the commit, 4 tests pass, committed and pushed `adca26a`. Decision 3, rule cut-down: plan `docs/Rule-Cut-Down-Implementation-Plan.md` (Draft); 8 Pointer/Done rules removed from CLAUDE.md (59 → 52), uncommitted, docs batch. Group A breaks counted (plan Progress). Decided 14 Dec (plan Decisions): no "read it first" check (21, 32, 47, 17 deleted; 16 → pre-E2E review line); rule 59 split, B reminder + C scorecard commit check. Nothing built yet. Build order and the four small checks approved 14 Dec (plan Decisions, last line). Step 3 done 14 Dec (plan Progress): rules 21, 32, 47, 17 and 16 deleted, backend-standards line added to the E2E skill section 1; then 27 deleted, 41 merged into 40, 42/43 moved to the session skills (CLAUDE.md 43 bullets, counted); all uncommitted, docs batch. shell_guard.py pointer fixed (message text only, 4 tests pass), committed `596d3d4`; docs batch committed with it 14 Dec, both pushed. **Next:** check in before step (2), the UAT check (rule 13). Basheer: no new rules, don't complicate the harness.
- **DONE (11 Dec) — trainer guides, Opportunity journey and quarter-cycle pages** (archive 11 Dec: links, files, Basheer's approvals; quarter-cycle file `C:\Users\Basheer\AppData\Local\Temp\claude\s\297851268295\scratchpad\sales-cycle\index.html`, live `1796981545-556d`). Guide PDFs in `Desktop\Cabio\`. **Next:** per-rep figures (UAT run, ask first) — on hold until Plan & Chore 2 has recorded the quarter-cycle trial videos with Basheer (Basheer, 11 Dec). Haroon best-practice note (`Desktop\Cabio\haroon-best-practices-note.txt`) sent? not known — asked.
- **Date format sweep** (plan Approved, D10/D11 added 12 Dec; archive 11–12 Dec): Build & Test built it (`1c8c794`, `d08e39b`, `804bf07`) and is running the E2E from Plan & Chore 1's test plan `docs/Date-Format-Sweep-Manual-E2E-Test-Plan.md` (visual check steps added 12 Dec). **Next:** nothing from this session unless Build & Test asks; plan and test plan committed and pushed `82cdf81` (12 Dec, with Build & Test's D9 and P1–P2 Pass); Build & Test's later E2E results go in its own E2E commit.
- **NOW — doc tidy-up 10 Dec, paused at question e** (archive 10 Dec PC section: fixes, a–d answers). **Next:** (e) Haroon on elite V6 / SE-1202E — still open? (f) add waiting line: leadership USG list review, 5 answers (sent 8 Dec); (g) add waiting line: Haroon switching off the 11 unused unpriced products (13 unpriced = 11 + 2 in use). Sweep-log line written 10 Dec as PARTIAL; record e–g in the archive when done.
- **NOW (9 Dec) — start small to improve adoption and data** (archive 9 Dec "Adoption measures…": all runs and findings). Done 9 Dec: four read-only UAT runs; training plan D14 (per-rep lists for trainers); check 3 now from Lead (Basheer; new count not run); notes-vs-fields trial on Vivek's 17 found a won order still at Order. Scratchpad (names people; lost on reboot) `C:\Users\Basheer\AppData\Local\Temp\claude\s\362587301874\scratchpad\`: `uat_vivek_timeline_review.txt`, `uat_clean_opportunity.txt`, `leadership-opportunity-health-whatsapp.txt`. **Asked, not answered:** do the other reps' notes (UAT pull each); closing date required from Qualified on every open Opportunity; Part A opens with the 13 checks then the figures (Q1); week-1 checks (Q3); per-trainer lists — which reps in which sitting. **Then:** D13 → measure set; strategy 8.1 (line 491) pointer, shown first; UAT figures into the Haroon note; WhatsApp note reordered, "1 clean" → "none passes once a manager reads it" (not sent). `scripts/opportunity_quality_check.py` committed `f480723` (pushed).
  **Open decisions:** weekly review per rep (5th My Work tab) after 11 Dec; coverage per rep/zone; rep measure = failing count; check 4 clears only with a Manager Note; 80% rule. **Not sent:** Log Activity "Linked to" message to Build & Test; 8 Dec journal 19/week line removal.

- **NOW — weekly usage check 8 Dec: steps 1–4 done** (archive 8 Dec "Weekly usage check"). Scripts and outputs: `C:\Users\Basheer\AppData\Local\Temp\claude\s\355491724447\scratchpad\usage\`. **Offered, not answered:** read the 5 Opportunities saved after each burst (UAT read-only) to guess the rule; Backlog: server logs the refusal message.
- **PARKED (Basheer travelling, 6 Dec) — mistakes not going down / software factory** (archive 6 Dec): per-session rate flat ~3 since 10 Nov. Proposed next: no new written rules; target top 3 mistake kinds with machine checks, starting with a fresh checker on replies, one-week trial, weekly per-session count. Factory paper only after the rate drops. **Open:** keep transcripts beyond 30 days (`cleanupPeriodDays`; oldest left 6 Nov) — asked, not answered.
- **4 Dec open:** Backlog line 1773 wording fix (asked, not answered); `.scratch` trial videos (3 Dec) deletable, `.scratch/c_drive_advisor.py` (26 Nov) owner unknown — ask.
- **NOW (Plan & Chore 1) — Explainer video 4 "Add a New Customer"** (archive 7 Dec, "Plan & Chore, second session" entry): draft at `Desktop\Cabio\Explainers\drafts\04-add-customer\04-Add-Customer-enIN.mp4` (115.4 s); Basheer: "This is good" (7 Dec) — moving it out of drafts not yet asked. **Next (Basheer, 8 Dec):** more polish to look professional before it moves out of drafts — his changes to come. Don't delete the `.scratch` videos.
- **Adoption first (Basheer, 1 Dec; all pushed `c740c97`; open: anonymise the 3 customer names in the archive baseline entry? asked, not answered):** builds to 10 Dec, training from 11 Dec, new features to UAT only after usage rises; weekly usage check vs the 1 Dec baseline (archive 1 Dec, Backlog). Training mode and content decided 8 Dec (training plan); first weekly check done 8 Dec; next check ~15 Dec (new Render key). Raw outputs in the 1 Dec scratchpad (name people — never in the repo).
- **Probe sets paper (archive 2, 7, 8 Dec):** v2 page shown to Cabio leadership 7 Dec evening (Basheer); older page, MP4, GIF and online copy keep the old arrows. Q1–Q3 answered 8 Dec (Backlog entry); fixed sets stay (BR-CAT-08). USG list review message sent to leadership 8 Dec — waiting for 5 answers. **Next:** Q4–Q8 one by one (Q6 answered by the list? asked); B/W category + L741 removal = UAT/Dev catalogue change, show first. Both Sales OS changes: wait (decided).
- **Pranav checklist:** not sent yet; Haroon to follow up (Backlog waiting line, 10 Dec). Question doc https://claude.ai/artifact/D9TeYkwg75w3C6m8Es1YrP; answers → Demo Qualification plan and E2E plan.
- **Waiting on Haroon:** switching off 11 unsold products; answers on elite V6 and SE-1202E — then a read-only UAT check (Basheer's yes). 5 price-sheet questions (Backlog "Waiting on people").
- **Waiting items** (Target-Plan training opens; "Waiting on Basheer" list) moved to the archive (10 Dec PC section, "Moved from the handover note").
- **Also urgent:** doc set for running 2–3 sessions in parallel, including the archive split (three decisions open).
- Backlog: remove Audit Trail Redesign and Milestone 2, move the Target vs Actuals Marketing User bullet into the sweep entry (check `git diff docs/Backlog.md` first). Annual SBU card: ignore quarters before 2026-Q3? (Basheer).

## Rollout: when planning counts — to plan (Basheer, 30 Oct)

- Backlog "Rollout: when planning starts to count" holds Q1–Q3 (decided). App counts from Oct–Dec today (`FIRST_SAVED_PERIOD`, service.py:649).
  Still to add Q2 to Simpler Table plan Decisions, its E2E plan, Business-Rules. **Next:** Q4 (exit criteria); then ADR.

## In-app help (help plan step 3a) — in progress 2026-10-22

- Step 3b (help editor) is Build & Test's plan (`4aadacc`), not yet built.
- Help wording into the help plan's section 7: 11 of 32 agreed (`8c853d4`;
  30 → 32 by D17, 28 Nov). Every reply closes with "Help wording: N of 32
  (P %)" (Basheer, 25 Oct). Help editor E2E plan still says 30: its save
  guard refuses any edit until it gets a phone-layout step — fix at build.
  **Next:** word-rules pass over the 10 earlier entries, then next screen.

## Harness Engineering

- Code and UI checks trial (Basheer, 28 Oct): Backlog "Code and UI checks — minimal-effort trial". Cap one day; show scope first.

## Chores

- UAT User Manual says "SBU Target & Plans" (now three cards, D75): on hold until Part 2 E2E passes.
- Delete Dev test data from Duplicate hospitals Part A (five "zz Test
  duplicate guard…" hospitals, "zz Test contact") and "kims" (Rudrappa,
  Dev role check 25 Oct); read-only check first.
