# Daily Retro and Shared-Docs Staging — Implementation Plan

**Status:** Done 2026-11-29 — Step 1 `d28970a`, Step 2 `8dee653` (approved 2026-11-29, Basheer).
**Traceability rows:** none (how Claude works, not the app)
**Design / discussion:** Build & Test's mailbox message, 28 Nov 19:05 (Progress-Archive 29 Nov); Backlog "Retro reminder fires by mistake"; tracker P116, P117.

## Decisions

- One retro per day per session type (Plan & Chore, Build & Test, Build), written only at wind-up for the day ("wind up", "call it a day", "end the session"); no retro at a refresh; work after the day's retro gets a short addendum under the same day at the next wind-up — Basheer, 2026-11-29
- A saved tool collects the whole day's messages for one session type across all its sessions (before and after refreshes), so the count covers the day — Basheer, 2026-11-28
- A missed day's retro is written first by the next session of that type — Basheer, 2026-11-28
- A slip that touches live data or UAT, or loses work, is written at once as a line under that day's heading in that session type's retro file, plus +1 on its tracker item; the evening retro counts it and doesn't repeat it — Basheer, 2026-11-29
- Retros go into `docs/Session-Retro-Plan-and-Chore.md`, `docs/Session-Retro-Build-and-Test.md`, `docs/Session-Retro-Build.md`; old retros stay in Progress-Archive; the weekly Harness review counts from the three files — Basheer, 2026-11-28
- The 10 Oct decision "No separate retro file" (Harness plan) is marked replaced 2026-11-29; CLAUDE.md "Documentation homes" gains "retros → that session type's retro file" — Basheer, 2026-11-29
- One Progress Archive stays; a saved tool stages only this session's sections of shared documents (Progress Archive, Backlog) — Basheer, 2026-11-28
- The staging tool finds Progress Archive sections by the session name in the heading; for Backlog (headings don't name a session) it lists each changed entry and stages only the ones named when it is run; it never guesses; a section changed by two sessions is left out with a warning — Basheer, 2026-11-29
- The retro reminder reacts only to Basheer's typed words (not pasted blocks), only to wind-up phrases (not "docs batch" or "refresh"), skips questions about the retro, and checks today's heading in the retro file; the refresh reminder asks only for the handover note (P117) — Basheer, 2026-11-28 (Backlog "Retro reminder fires by mistake")
- The mailbox check also recognises the stored form of the session's starting command (P116) — Basheer, 2026-11-29
- Work goes in two steps (below), with a short plan doc — Basheer, 2026-11-29
- Built by Plan & Chore (hook and tool changes, not app code; precedent: MUI check rule, 28 Nov) — Basheer, 2026-11-29

## Figures and sources

- Build & Test's message, 28 Nov 19:05 — `.claude/inbox/to-plan-and-chore.md` (shown 29 Nov, now emptied)
- 10 Oct decision "No separate retro file; full retro text stays in Progress-Archive" — `docs/Harness-Engineering-Implementation-Plan.md:26`
- Session clock tests: 20 — counted (`def test` in `.claude/hooks/test_session_clock.py`, 29 Nov)
- Retro reminder fired twice by mistake on 28 Nov ("docs batch" in a paste, "session refresh" in a question) — tracker P117
- Mailbox notice shown only on a session's first message — this session, 29 Nov: mailbox still held the message at Basheer's second message, and no notice came; first typed entry of this session's record read as `<command-message>plan-and-chore</command-message>\n<command-name>/plan-and-chore</command-name>`
- MUI check rule built by Plan & Chore — handover note 28 Nov (`e6974c9`)

## 1. In plain terms

- Each session type writes one retro a day, when Basheer winds up, covering every session of that type that day. Refreshes during the day no longer ask for a retro.
- If a day ends without one, the next session of that type writes it before anything else.
- A slip touching live data, UAT or lost work is written down the moment it happens, under that day in the retro file.
- Retros live in three files, one per session type. Old ones stay in the archive.
- The retro reminder stops firing on words Basheer pasted or on "docs batch" and "refresh", and it can see a retro written earlier in the day.
- The mailbox message shows on every message until it is dealt with, not just on the session's first message.
- A saved tool puts only this session's part of the shared archive and Backlog into a commit, so another session's lines are never committed by mistake.

### On a phone

No screen changes.

## 2. Build order

1. **Step 1 — the two checks.** Retro reminder fix (P117) and mailbox fix (P116), with tests. Nothing in the app changes; Dev is unaffected.
2. **Step 2 — files, tools, wording.** The three retro files; the day's-messages tool; the staging tool; wording in CLAUDE.md, the `harness-engineering`, `cabio-post-commit`, `build`, `build-and-test` and `plan-and-chore` skills; Harness plan line 26; P116/P117 closed; Backlog entry removed. Between steps 1 and 2 the reminder already looks for the retro file, which doesn't exist yet, so it asks for a full retro at wind-up — same as today.

Each step's exact edits are shown to Basheer before they are made; each commit has its own approval.

## 3. What could be affected

None — no app data is fetched or saved. Affected: the per-message hooks (session clock, mailbox) for all three sessions, and how docs batches are staged.

## 4. Not in this plan (with reasons)

- Trimming CLAUDE.md (Backlog "Trim CLAUDE.md…") — its own plan at the next Harness review; this plan only edits the retro lines.
- Moving old retros out of Progress-Archive — Basheer: old ones stay.

## 5. Business rules and records to update

- `CLAUDE.md` retro rule and "Documentation homes"; `docs/Process-Rules-History.md` (date tag 2026-11-29).
- `docs/Harness-Engineering-Implementation-Plan.md:26` marked replaced.
- `docs/Process-Improvements.md` P116, P117; Backlog "Retro reminder fires by mistake".

## 6. Technical addendum

- `.claude/hooks/session_clock.py`: `WHAT_TO_DO` drops the retro; `END_RE` narrowed to wind-up phrases; prompt stripped of `<pasted_content …>…</pasted_content …>` before matching; questions naming "retro" skipped; `retro_written()` replaced by a check for today's `## <d> <Mon> <yyyy>` heading in the session type's retro file (type from the transcript's first command, as in `inbox.py`). Tests in `test_session_clock.py` (`:136-156`) updated, new ones for pastes, questions and the file check.
- `.claude/hooks/inbox.py`: `START_RE` / `session_of()` also match `<command-name>/(plan-and-chore|build-and-test|build)<`; new test in `test_inbox.py`.
- New `.claude/tools/day_messages.py <plan|build|parallel> <yyyy-mm-dd> <out>`: reuses `last_session.py`'s kind detection; writes Basheer's typed messages with times, pastes marked.
- New `.claude/tools/stage_docs.py`: generalised from Build & Test's 28 Nov scratchpad script (fixed markers, fixed file list); refuses if anything is already staged; writes filtered text into git's index only, working files untouched.
