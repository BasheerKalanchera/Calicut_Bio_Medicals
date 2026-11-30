# Handover — Plan & Chore session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Build & Test
keeps its own note: `.claude/session-handover-build.md`. Only the Plan & Chore
session edits this note._

- **30 Nov:** Marketing User Access plan + E2E plan, demo paper D12–D16, Forecast machine counts — committed and pushed `2d25b8b` (archive 30 Nov). Build & Test builds Activity Type table, then Marketing User Access (message 08:14). Message "both Marketing User files in `main`" sent to Build & Test 10:50 (Basheer yes). Demo planning (Basheer lifted the 4 Nov pause): `docs/Demo-Qualification-Implementation-Plan.md` Approved 30 Nov (N1–N12; N8: report its own plan); Configuration screen direction → ADR-038; committed and pushed `506d2c9`. E2E plan `docs/Demo-Qualification-Manual-E2E-Test-Plan.md` written (56 steps + 3 pre-flight, 9 "zz DQ" test Opportunities; Dev checked 30 Nov; not committed); Q1–Q4 decided → plan N13–N16 (not committed); checklist questions are placeholders until Pranav meeting (question doc https://claude.ai/artifact/D9TeYkwg75w3C6m8Es1YrP — Basheer types answers; then file them). Day wound up 30 Nov 20:17; retro written. **Next:** docs batch commit (if not done at wind-up); message to Build; then Stage moves + stage-limit alerts plan.
- **Parked (Basheer, 29 Nov):** Session Hand-off plan (`docs/Session-Handoff-Implementation-Plan.md`, Draft, committed in `8dbafc4`) — 8 decisions put to him with recommendations (all "yes"); waits until he picks it up again.
- **Waiting on Haroon:** switching off 11 unsold products; answers on elite V6 and SE-1202E — then a read-only UAT check (Basheer's yes). 5 price-sheet questions (Backlog "Waiting on people").
- **Parked to 30 Nov (Basheer):** My Work timing — F12 on laptop + read-only UAT timing for Basheer, Haroon, Fahad (his yes); slow for Admin/GM, fast for Fahad (archive 29 Nov).
- **Open from 25–27 Nov** (archive those days): duplicates note for the team and the weekly-check message with its table (status not recorded); architecture picture in the repo root → `docs/`? (asked, not answered); Backlog entry "competitor's machine into installed equipment on a loss" (offered, not answered); sample list waits on Cabio's PO/invoice analysis; Sessions 2a/2b second half of Dec.
- **23 Nov** (archive 23 Nov): switch off the 13 unsold products once Product Deactivate is on UAT; Backlog "Q1–Q6" → "Q1–Q5" fix (offered, not answered). **21–22 Nov:** Basheer to tell Haroon about Manager Note D5.
- **19 Nov:** Basheer's three answers (top 5 without Customer Wording; activity privacy rule — his call or Haroon's?; Activity Type table to /build next), then the Sales Loss Report plan. Case studies: good-example case studies (Backlog "Opportunity data habits").
- **17–18 Nov** (archive), open with Basheer: Traceability row 3 "hospital account" → customer wording?; the two wrong UAT product descriptions (OxyMag, Servo i) to the Backlog? Still untracked: Forecast plan; `Operational-and-Financial-Levers.md`; `target-vs-actuals-mockup.html`.
- **Training sessions for Haroon's team** (plan `docs/Target-Plan-Training-Implementation-Plan.md`, Draft; archive 5–10 Nov). Open: Naeem and Gopika pv not on Dev; Irfan leaving? (Basheer asking Haroon); Session 3 question; instalments; 9 tidy-up fixes (archive 6 Nov); Haroon's questions 12, 13, 15, 17–21 and screen suggestions, then the four fixes' own plan.
- **Waiting on Basheer:** price fields on products (5 questions); NPS hide/delete and Neutral/Passive; Traceability beyond-contract row 3 wording; demo qualification paper to send, P1 filter yes/no, Requested-list client diff; Backlog B5's three answers, then B6, B7 and the three yes/no plans (archive 13 Nov); Marketing User sweep plan and season-percentages carry-over (yes/no each); Chrome tab refresh to confirm SQL "Untitled query" is gone.
- **Also urgent:** doc set for running 2–3 sessions in parallel, including the archive split (three decisions open).
- **Payment terms plan APPROVED 12 Nov;** build waits for Basheer's review with the Cabio leadership team; E2E plan after that. UAT fill-in list (7 Opportunities) with Haroon; Ambalpadi waits on Fahad (EMIs to Cabio or a lender?); 5 bank-loan customers not yet checked. Open on UAT: IQRAA value/lender, Gulf 5L line, SABA S50 Elite (archive 12–13 Nov).
- Forecast plan (written by Antigravity; committed `8490bc9`): who reviews and finishes it? Open. At review, line 110 → BR-FIN-09. Parked to 5 Nov (Basheer): `docs/Marketing-Lead-To-Project-Implementation-Plan.md`, Draft; **next:** discuss D1–D9.
- Backlog: remove Audit Trail Redesign and Milestone 2, move the Target vs Actuals Marketing User bullet into the sweep entry (check `git diff docs/Backlog.md` first). Annual SBU card: ignore quarters before 2026-Q3? (Basheer).

## 3 Nov — papers with Haroon; scorecard republish

- Overdue next actions paper `docs/Discussion-Overdue-Next-Actions-2026-11.md`
  (Q1–Q6), committed and pushed `58e7de2`. Already sent to the Cabio
  leadership team (Basheer, 6 Nov). **Next:** record their answers.
- Salesperson Performance paper section 10 (`d5b6a96`). 10.4 answered 9 Nov
  (archive 9 Nov). Product-cost question: Basheer checking with him.

## Build queue for `/build` (all Approved, E2E plans written)

- Next: Activity Type table (Approved 31 Oct, D1–D12; E2E plan
  `docs/Activity-Type-Table-Manual-E2E-Test-Plan.md`, 35 steps, Dev data
  checked 31 Oct 15:20 IST; `8c7a445`). Demo Qualification (Approved
  30 Nov): built by Build, not Build & Test (Basheer, 30 Nov); E2E plan
  written 30 Nov (Q1–Q4 decided, N13–N16); no message sent yet. Simpler table and Planning tabs
  are built and in `main`. Plan & Chore confirms plan and step before
  each `/build` starts.

## Rollout: when planning counts — to plan (Basheer, 30 Oct)

- Backlog "Rollout: when planning starts to count" holds Q1–Q3 (decided).
  App counts from Oct–Dec today (`FIRST_SAVED_PERIOD`, service.py:649).
  Still to add Q2 to Simpler Table plan Decisions, its E2E plan,
  Business-Rules. **Next:** Q4 (exit criteria); then ADR.

- After the 25 Oct UAT move (archive): Duplicate hospitals step 19 on UAT; Audit Trail plan step 5 cautions.

## User Manual and help catch-up

- Moves a day or two after the app (User Manual plan D15). **Next:** Basheer
  reviews draft PDF `Desktop\cabio\Cabio-Sales-OS-User-Manual.pdf`.

## In-app help (help plan step 3a) — in progress 2026-10-22

- Step 3b (help editor) is Build & Test's plan (`4aadacc`), not yet built.
- Help wording into the help plan's section 7: 11 of 32 agreed (`8c853d4`;
  30 → 32 by D17, 28 Nov). Every reply closes with "Help wording: N of 32
  (P %)" (Basheer, 25 Oct). Help editor E2E plan still says 30: its save
  guard refuses any edit until it gets a phone-layout step — fix at build.
  **Next:** word-rules pass over the 10 earlier entries, then next screen.

## Harness Engineering

- Code and UI checks trial (Basheer, 28 Oct): Backlog "Code and UI checks
  — minimal-effort trial". Cap one day; show scope first.

## Chores

- UAT User Manual says "SBU Target & Plans" (now three cards, D75): on hold until Part 2 E2E passes.
- Delete Dev test data from Duplicate hospitals Part A (five "zz Test
  duplicate guard…" hospitals, "zz Test contact") and "kims" (Rudrappa,
  Dev role check 25 Oct); read-only check first.
