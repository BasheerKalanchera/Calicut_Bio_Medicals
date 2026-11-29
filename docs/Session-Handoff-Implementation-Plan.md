# Direct Hand-off Between Sessions — Implementation Plan

**Status:** Draft, 2026-11-29.
**Traceability rows:** none (how Claude works, not an app feature).
**Design / discussion:** chat 2026-11-29 (Plan & Chore); test result in
Progress-Archive 29 Nov, Plan & Chore section.

## Decisions

- Each session records its own address when it starts, in a small file in the mailbox folder (`.claude/inbox/address-<session>.txt`); a sender reads it and checks the session is still open before sending — proposed
- A hand-off goes as a direct message when the other session is open, and into the mailbox file (as today) when it isn't; the sender tells Basheer which way it went — proposed
- Plan & Chore → Build: once Basheer approves a plan for the parallel build, Plan & Chore sends Build a fixed "start this plan" message without showing it first; his approval of the plan is the yes. Any other message is still shown first — proposed
- Build → Build & Test: after the merge into `main` (Basheer's go, as today), Build sends Build & Test a fixed "ready for pre-E2E review and E2E" message without showing it first; his go for the merge is the yes — proposed
- Build & Test → Build or Plan & Chore: no automatic messages back. Build & Test fixes its own bugs (as today); anything for another session is shown to Basheer first — proposed
- A session that receives a hand-off while busy finishes its current step first, then picks it up — proposed
- A session that receives a hand-off prepares only (reads the plan, the note and git; Build moves into its worktree) and then checks in with Basheer before step 1, as CLAUDE.md "Approved plans, step by step" says. A message from another session is never Basheer's approval of a step or a commit — proposed
- Trial on the next approved plan built by the parallel Build session; Basheer decides afterwards whether it stays — proposed

## Figures and sources

- One other session listed, named "calicut-bio-medicals-02", idle, started 10 h earlier — this session's session list, 29 Nov ~17:00
- Test message picked up and answered "Build & Test" with no click from Basheer; idle again at 17:07 — Build & Test's reply and the idle notice, 29 Nov; Basheer ("I didn't click anything on BT session")
- Two hand-offs per feature (plan → build, build → test) — counted from the flow above, not measured
- Session names are random ("calicut-bio-medicals-f0" for this one) — this session's session list, 29 Nov

## 1. In plain terms

Today, when you approve a plan, you go to the Build window and type a
start, and when the build is merged you go to the Build & Test window and
start the testing. With this change the sessions pass the work on
themselves:

1. You approve a plan in Plan & Chore. Plan & Chore tells Build "start
   this plan".
2. Build reads the plan and gets its copy of the code ready, then asks you
   "start step 1?" — the same question it asks today.
3. After you say go for the merge, Build tells Build & Test "this is
   merged, ready for the review and your E2E".
4. Build & Test starts its review on its own and comes to you for the E2E.

Every approval stays where it is: the plan, each build step, each commit,
the merge and the E2E. What you no longer do is switch windows and type
"start" at each hand-off. If a session isn't open, the message goes into
its mailbox as today, and you're told.

Each session notes its own address when it starts, because the names
Claude Code gives sessions are random and don't say which is which.

### On a phone

No screen changes.

## 2. Build order

1. **Wording and addresses (one commit, shown first).** The start steps of
   the three session skills record the session's address; the
   `session-messages` skill gains "Direct hand-off" (when to send, the two
   fixed messages, the mailbox fallback, finish-the-step-first, prepare
   then check in); one line in CLAUDE.md "Session handoff". Nothing in the
   app changes; Dev is unaffected. Sessions already open pick it up after
   their next restart.
2. **Trial** on the next plan built by the parallel Build session. Result
   recorded in Progress-Archive; Basheer decides whether it stays.

## 3. What could be affected

None — no app code, data or screens; only how Claude sessions pass work
to each other.

## 4. Not in this plan (with reasons)

- One session opening another — not possible; all three must already be
  open.
- Build & Test sending work back automatically — bugs found in E2E are
  fixed by Build & Test itself today, so there's nothing to hand back.
- Removing the mailbox — it's still needed when a session is closed.

## 5. Business rules and records to update

None in the app. Records: CLAUDE.md "Session handoff",
`docs/Process-Rules-History.md` (one dated line), Progress-Archive.

## 6. Technical addendum

- Tools: `ListAgents` (prints this session's own name and the open
  peers) and `SendMessage` (`notify_when_idle: true` so the sender hears
  when the receiver has picked it up). Messages arrive at the receiver's
  next tool round, which is why "finish the current step first" is a rule.
- Address file: `.claude/inbox/address-<plan-and-chore|build-and-test|build>.txt`,
  one line, the name `ListAgents` gives this session; `.claude/inbox/` is
  already git-ignored (`.gitignore:16`). `/build` uses the main folder's
  inbox, as for the mailbox.
- Files: `.claude/skills/session-messages/SKILL.md`,
  `.claude/skills/plan-and-chore/SKILL.md`,
  `.claude/skills/build/SKILL.md`,
  `.claude/skills/build-and-test/SKILL.md`, `CLAUDE.md`,
  `docs/Process-Rules-History.md`.
- A receiving session's permission mode can hold cross-session messages for
  Basheer's click; Build & Test didn't on 29 Nov. If one does, the trial
  records it.
