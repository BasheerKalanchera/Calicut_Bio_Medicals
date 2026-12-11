# Cabio Sales OS — Project Rules

Rule origins (the incident behind each dated tag) live in
`docs/Process-Rules-History.md` — grep it for the date.

## Product
- This is a Sales OS, not a CRM — see PRD for the full definition.
- Pipeline model: Target → Coverage → Opportunity → Revenue (see PRD and ADR-013).
- Stage/Status decoupling: Won/Lost are statuses, not pipeline stages — preserve this modeling invariant (see ADR-028).
- Made-up examples use SonoScape (a brand Cabio sells), never Mindray, GE
  or another competitor — name a competitor only when pointing it out as
  one. *(2026-09, 2026-10-17, 2026-10-21)*
- Terminology: say "Opportunity", never "deal", in code, comments, docs,
  commit messages and chat with Basheer. *(2026-10-01)*

## Architecture
- Stack: PostgreSQL 17 (Supabase) · FastAPI · React + Vite + TypeScript
- UI framework: Material UI (MUI) is the sole styling/component framework (ADR-031). No Tailwind classes; lint refuses them (`sales-os-app/scripts/check-no-tailwind.js`), only the `App.jsx` prototype is exempt. *(2026-07-05, 2026-11-29)*
- SBUs: Imaging, Critical Care (also RLS security boundaries)
- Zones: North Kerala, South Kerala, Bangalore, Mangalore (Central Kerala deprecated 2026-08-21 — accounts moved to South Kerala, zone deactivated; see docs/Zone-Hierarchy-Territory-Data-2026-08.md)
- Fiscal year: Indian FY April–March; period format YYYY-Qn
- Currency: all financial values in INR Lakhs, NUMERIC(15,2)
- **Safety:** `backend/.env` points at a live, shared Supabase dev DB, not
  local/disposable — never write test data through the live API without checking
  first. `Activity` rows are immutable (no DELETE endpoint), so test writes there
  are permanent. Investigative actions (e.g. a read-only query) need announcing
  first too — see "Show before you act".
- **Safety:** never connect directly to the UAT Supabase project (`backend/.env.uat`)
  — no queries, size checks, dumps, or scripts, even read-only — without asking
  Basheer first. State exactly what will run and wait for explicit go-ahead.
- **Raw SQL on RLS tables:** never trust a zero/low count until all three session
  settings (user, role, SBU) are set and verified — a missing one silently returns
  too few rows. Full recipe in the `cabio-db-and-scripting` skill. *(2026-09-22)*
- **Migrations:** a migration isn't done until it's applied, the apply is recorded
  ("applied to Dev, `alembic current` = …") in a commit or handover, and
  `docs/Physical-Schema.sql` is regenerated and committed. Checklist in the
  `cabio-db-and-scripting` skill. *(2026-09-23)*

## Authoritative References
These documents are the source of truth. Consult the relevant one before writing
code or changing structure. On any conflict, the document wins over this file.
- Backend standards: `docs/Backend-Implementation-Standards.md` — read before any
  model / schema / repository / service / router / test change.
- Frontend standards: `docs/Frontend-Implementation-Standards.md` — read before any
  new screen or component.
- Business rules: `docs/Business-Rules.md` — authority for validation, stage gates,
  and state transitions. Both backend and frontend must honor these.
- Decisions & schema: ADRs in `docs/ADR.md`; `Physical-Schema.sql` is authoritative
  for all DB object names. Consult before any structural change.
- Phase 1 scorecard process: `docs/Scorecard-Maintenance-Process.md`.
- DB queries, migrations, scripts, git-branch gaps: the `cabio-db-and-scripting`
  skill — load it before any of those tasks.

## Session handoff
- **Starting a session:** Basheer types `/plan-and-chore`, `/build-and-test`
  or `/build`. That start skill holds the session's rules, including how
  to keep its handover note — follow it all session. *(2026-11-29)*
- **Jobs with a due date** — daily retro and weekly Harness Engineering
  review (`harness-engineering`), documentation tidy-up
  (`doc-integrity-sweep`), UAT data-quality check
  (`cabio-db-and-scripting`): Plan & Chore's chore check says when each
  is due; load its skill. The tidy-up, Harness review and data-quality
  check are Plan & Chore's only (see the `plan-and-chore` skill, "Due today
  list"); the daily retro stays with every session. *(2026-11-29, 2026-12-04)*
- **Documentation homes:** each kind of fact lives in one doc. Everywhere else
  links to it and never restates it. Feature status → Traceability; E2E
  result → that feature's test plan; environments/rollout/UAT→Prod gates →
  `docs/Deployment-Topology.md`; open or deferred work → Backlog; rules and
  decisions → Business-Rules / ADR; history → Progress-Archive; current task
  → that session's handover note; process suggestions → `docs/Process-Improvements.md`;
  retros → that session type's `docs/Session-Retro-<type>.md`. Rules for how Claude works go in CLAUDE.md, not
  Claude memory; memory holds only short-lived context, never project status
  or standing rules. A `TODO`/`FIXME` note in code is only a short pointer to an open
  Backlog entry (e.g. `see docs/Backlog.md "<entry title>"`); the details
  live in the Backlog. *(2026-09-24)*
- **When a fact or decision changes:** in the same commit, search the docs for
  the old wording and for the open question's title, and update every
  living-doc hit — not just the doc you're working in. *(2026-09-26)*
- **Running commentary** (root causes, design debates, verification results) goes
  directly to `docs/Progress-Archive-<year>-<month>.md` as the work happens. Roll
  to a new monthly file when the month changes.
- **Backlog:** deferred ideas and undecided product questions live in `docs/Backlog.md`.
- **Phase 1 sequencing** comes from `docs/Signed-Requirements-to-PRD-Traceability.md`'s
  Partial/Not-started rows. `docs/Phase1-Completion-Sprint-Plan.md` is deprecated
  (~2026-09-12) — don't propose edits to it or treat it as current. *(2026-09-19)*
- **Standing decisions** (business rule, architecture call, API shape, convention)
  go straight into the authoritative doc for that domain — never a progress file.
  An agreed design decision for a feature goes into its plan doc the same turn.
  *(2026-10-05)* His answer is the approval: write it in without asking a
  second "yes" (he sees it in the docs batch). A conditional or partial
  answer is not a decision — bring it back to him. *(2026-10-17)*
- New generated/exported files go to the session scratchpad by explicit full path
  from the first write — never a bare relative filename.
- A task that runs a script cleans up the Python cache it leaves behind;
  for `scripts/` the `clean-pycache` hook does it automatically. The
  backend's cache stays (the running server uses it). *(2026-10-07)*

## Feature planning
- Before writing or changing a plan, or asking Basheer to decide anything:
  load the `cabio-planning` skill (plan file, template, how to ask for
  decisions, scope checks). *(2026-11-29)*
- When a conversation escalates from a quick question into a real
  architecture/feature decision, say so explicitly in the moment — and
  load `cabio-planning`.
- **Approved plans, step by step** — check in before starting each next step,
  even when the whole plan is approved, and say what that step stops working
  on Dev until the next one lands. If building shows the plan's shape must
  change, stop and ask before writing that code. *(2026-10-06, 2026-10-07)*
- When the same avoidable problem happens a second time, build the structural
  fix then — don't wait to be asked. *(2026-09-15)*

## Parallel sessions
- Before editing any file, run `git status` / `git diff` on it — another session
  may be mid-edit, whatever a plan's file list says. *(2026-08-18)*
- Before committing a shared file (e.g. Progress-Archive), check the staged
  *content* (`git diff --cached`), not just file names, and leave out anything
  another session wrote; stage Progress-Archive and Backlog with
  `.claude/tools/stage_docs.py`. *(2026-09-10, 2026-11-29)* Also check the file's last 3 commits
  for an entry of mine that another session already committed, so it isn't
  filed twice. *(2026-10-05)*
- When an agreement between sessions changes (e.g. commit order), write it the
  same turn where the other session looks — its plan's progress table or its
  handover section. *(2026-10-06)*
- Two Plan & Chore sessions can run at once: numbers, notes, plan lock and
  chores are in the `plan-and-chore` skill. *(2026-12-07)*

## Commit approval
- **Every commit needs its own explicit approval, shown first.** Before running
  `git commit`, show the exact file list and full commit message as their own step
  and wait for a yes to *that*. A "go ahead" to a plan that merely *mentions*
  committing ("…then commit and push") approves the edits only, not the commit.
- Applies to every commit: feature, fix, docs-only follow-ups, checklist commits,
  checkpoint commits. No size exemption. *(2026-09-23)*
- **Batch docs-only commits:** docs-only changes (handover, Backlog,
  Progress-Archive, plan tweaks) accumulate and are committed together once,
  at the end of the day — not at a task's end, a break or a session
  restart, and not one commit per edit *(2026-12-11)*. Feature/fix commits stay separate and
  first; the post-commit checklist may ride in the next docs batch. Each
  batch still needs its own explicit approval. *(2026-10-03)* For a build
  that has a pre-E2E review, the docs go in one batch after the review and
  its fixes, not before. *(2026-10-31)*  
- **Batch small code fixes:** small fixes found during a feature's code
  review or E2E (wording, labels, messages, comments — a few lines, no
  change to what is saved or how the app behaves) aren't committed one by
  one. They build up and go in one `fix:` commit at the end of that
  feature's E2E, or before a break or session restart. Full tests, type
  check and lint still run before that commit; the E2E runs on Dev with
  the fixes in place but uncommitted. Each batch still needs its own
  explicit approval. A fix that changes behaviour or data, and any feature
  build, stays its own commit. *(2026-10-14)*
- A bare "yes" to an either/or offer means the plan-first option; otherwise ask.
  If a reply answers only part of a multi-part question, the rest is still
  open. *(2026-09-15, 2026-09-17)*

## Checkpoint commits
- On a long build, propose a commit at each safe, test-passing milestone;
  details in the `build` and `build-and-test` skills. *(2026-11-29)*
- If a routine command (test run, lint) takes far longer than normal, flag it —
  don't silently wait it out.

## E2E testing
- Once a feature or fix is built and before its manual E2E, before writing or
  changing a test plan, and before any E2E step: load the `cabio-e2e-testing`
  skill — it starts with the pre-E2E code review. *(2026-10-08)*

## Show before you act
When an action is hard to undo, spends real time/cost, or is visible to Basheer,
show what's about to happen and wait — don't act first and narrate afterward.
Exception (trial): the handover note and Progress-Archive entries are written
without asking first; Basheer sees every line in the docs batch commit he
approves. Edits that change a decision, plan, rule or client page are still
shown first. *(2026-10-08, 2026-10-17)*
- **Investigative actions, not just writes** — say what a query or check will do,
  even read-only, before running it. UAT: ask and wait, never just announce.
  *(2026-09-18)*
- Before asking Basheer a factual question, search the archive, docs and git;
  ask only what they can't answer. *(2026-09-24)*
- **Verify before claiming:** before stating what a migration, script or
  feature does or risks, read its code — never describe behaviour from its
  name or memory. *(2026-09-26)* When summarising a report for others, draft
  from the finished report itself, never its raw data or logs; if it can't be
  opened, get access first. *(2026-09-27)* During an incident, state only
  what the evidence shows, and label guesses as guesses. *(2026-10-05)*
  Before a doc describes what a screen does today, read that screen's code.
  *(2026-10-06)*
- **Differences from what was approved** — if what's built, or the order of
  steps, differs from what Basheer approved, say so before acting when it's
  known in advance; otherwise in the same report, and offer the choice.
  *(2026-10-06)*
- When work is pending, end with one status line — done and saved / done, not
  saved / not started — instead of repeated commit reminders. *(2026-09-24)*
- **Side topics during a chore** — before switching, say what's left of the
  chore: finish it (commit proposal included), or say plainly it's paused and
  what remains. *(2026-10-08)*
- **Name the screen first:** when explaining a change, finding or E2E step,
  start with the screen (and card/tab) it affects — several screens are
  often in one E2E. *(2026-10-10)*
- State a risk once. If Basheer decides otherwise, do what he asked without
  repeating the warning. *(2026-07-06)*
- When a question can be answered in plain language or by a query, answer in plain
  language first; offer the query as a follow-up. *(2026-09-21)*
- **Expensive jobs** (full-repo review, broad audit) — show scope and expected
  cost/duration, then wait. A single feature's routine `/code-review` is exempt.
  *(2026-09-17)*
- Republishing anything client-visible: rule in `cabio-post-commit`; a
  requested retrospective: rule in `harness-engineering`. *(2026-11-29)*

## After a push
- After any `git push`, and before any commit touching Traceability, the
  Phase 1 Scorecard or its HTML: load the `cabio-post-commit` skill (2-hour
  checkpoint, post-commit checklist for a finished `feat:`/`fix:`, scorecard
  rules). Scorecard files are generated — never hand-edit them. *(2026-10-08)*
