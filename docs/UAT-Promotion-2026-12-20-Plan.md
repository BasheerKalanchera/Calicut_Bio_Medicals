# UAT Promotion — 20 December 2026 — Plan

**Status:** Approved; go given 2026-12-19 (Basheer). **Done Sun 20 Dec 2026**,
06:30 to 07:01, except the last step, the User Manual (D7), still to do: UAT
on `676c2b0` (both Render services; the back end deployed by hand), database
at 0074; after-check all good, 40 of 40 old tables unchanged; Basheer's
look-only check 10 of 10. Backup `cabio_uat_2026-12-20_0634.dump` (the
rollback point), also on Drive. Both "what's new" messages sent (Basheer).
**Traceability rows:** none change status by the move itself; each
feature's own row already records it.
**Design / discussion:** model `docs/UAT-Promotion-2026-11-29-Plan.md`;
procedure `docs/Deployment-Topology.md`; Progress-Archive 2026-12, 18 Dec
(Plan & Chore 1), the list of what the team will see.

## Decisions

- D1. Full move of `main` on Sunday 20 Dec, an exception to "UAT moves wait for adoption" — Basheer, 2026-12-15 and 2026-12-17
- D2. The My Work redesign goes with it: its condition (every E2E step passed by the end of 18 Dec) is met — Basheer, 2026-12-18
- D3. App off 07:00–08:00 IST, as on 29 Nov — Haroon confirmed 7 am to Basheer, 2026-12-19
- D4. Trial run today on Basheer's laptop: this morning's backup is restored into a temporary local copy, and the five database changes and the checks run there. UAT is not touched — Basheer, 2026-12-19 (done, section 1)
- D5. UAT moves to commit `676c2b0`. Anything committed after it waits, unless a fix is needed before the move — Basheer, 2026-12-19
- D6. Going back depends on when the problem shows up (table in section 2, "If something goes wrong"): before the team is back, go back fully; later, fix the new app quickly; the old app returns only if nobody can work — Basheer, 2026-12-19
- D7. The User Manual is updated after the move, not before it: nobody at Cabio has seen it or asked for it yet, and the explainer videos help them more — Basheer, 2026-12-19
- D8. Two messages, sent by Basheer: tonight, only the hour off, once Haroon confirms it; after the move, what is new — Basheer, 2026-12-19

## Figures and sources

- UAT code is on `0b36a75`; 185 commits wait on `main`, a fast-forward — git, 2026-12-19
- `676c2b0` has the same app code as `2929ed9`, the last app change — `git diff`, 2026-12-19
- Five database changes, 0070–0074 — `backend/alembic/versions`, read 2026-12-19
- UAT database expected at 0069 — outcome of the 29 Nov move; re-read in step 2
- No new server libraries; six new testing libraries for the screens, used only on Dev — `git diff` of `pyproject.toml` and `package.json`, 2026-12-19
- E2E results — each feature's plan Status line and the 18 Dec archive, read 2026-12-19 (section 1)
- 07:00–08:00 and the step times — the 29 Nov plan
- 13 activity types — migration 0070
- "My Work" is not mentioned in the User Manual — search of `docs/UAT-User-Manual.md`, 2026-12-19
- Jan–Mar 2027 is 2026-Q4 — fiscal year rule in CLAUDE.md
- Team conference 19–20 Dec; meetings likely from 22 or 23 Dec, not confirmed — Basheer, 2026-12-17

## 1. In plain terms

UAT runs the app as it was on 28 November. Everything built and tested on
Dev since then moves across in one go:

| What the team will see | Tested on Dev |
|---|---|
| **My Work** redesign: drop-down lists and a "Behind plan" mark | 41 of 41 |
| **Brand targets per person**: targets and plans by brand | Passed, all three stages |
| **Target plan fixes**: the "My team" amount on a manager's plan | Passed |
| **Brand Target Tracking** asks before a brand's first Save, as that fixes the year start | Looked at on Dev; no E2E steps |
| **One date style**: "12 Dec 2026" | 29 of 29 |
| **Hand over work** from one person to another (Haroon, Admin) | 22 of 22 |
| **Marketing Users** no longer offered as owner, partner, referrer or approver | 25 of 25 |
| **Customer page**: the activity count updates right after logging | Fix of 9 Dec; no separate test plan |

The activity types also move into their own table (41 of 41). The types and
their rules stay the same, so nobody sees a difference.

**What happens to existing records:** nothing is rewritten. Targets
already set show "Not split by brand" until a manager enters the split.

**Activity types are not a risk.** The 13 types in the new table are the
same 13 the app on UAT already allows, and no type has ever been removed
from that list (git history, 2026-12-19). The trial run (D4) is a rehearsal
of all five database changes on a copy of UAT's data.

**Needed for the meetings:** UAT must have brand targets for Jan–Mar 2027,
or managers have no brands to divide. The trial run shows whether they are
there. If not, Haroon enters them after the move.

**Trial run result, 19 Dec evening (laptop copy of the 06:44 backup, since
deleted):** all five database changes applied in about 2 seconds, 0069 to
0074. All 40 existing tables kept the same rows and contents; three new
tables were added. People's access rights were not tested: the copy has no
app login.

**Jan–Mar 2027 brand targets in that copy:** only Aeonmed (₹22.50 L) and AVI
Health care (₹3.75 L) have one, both Critical Care. Imaging has none. The six
other brands with a 2026 year target start their year in January and have no
2027 target yet: EDAN, ELECTROSCIENCE, Magnamed, Maquet, Medion and
SonoScape. Haroon enters these before the first meeting.

**Build check result, 19 Dec evening: passed.** The server installed fresh,
started and answered "healthy"; the screens installed fresh and built. The
first server install stopped on a download timeout; the second passed.
"Healthy" means the server runs; it does not test the database connection,
which the look-only check (step 6) does. Library versions: Progress-Archive,
19 Dec.

### On a phone

No screen changes beyond what each moved feature already approved.

## 2. Build order

**B** = Basheer, **C** = Claude.

Today, Saturday 19 Dec:

1. C: fresh-install check. The server and the screens are built from
   scratch on the laptop, as Render does. The screens are included this
   time because of the new testing libraries.
2. C: trial run on the local copy (D4), including the Jan–Mar 2027 brand
   targets and the count before and after.
3. B: open Brand Target Tracking on Dev, see the new question, **Go back**. Done, working (Basheer, 19 Dec).
4. Moved to after the move: User Manual changes (D7).
5. Evening. C reports the results; B says go or no go, and sends the "hour
   off" message (D8).

Sunday 20 Dec:

| # | Who | Step | Time |
|---|---|---|---|
| 1 | B | Switch off both Render services | 2 min |
| 2 | C | Fresh UAT backup, then a read-only check: version 0069, the counts, activity types | 5 min |
| 3 | B | Run the five database changes; version must read 0074 | 1 min |
| 4 | C | Read-only after-check: counts unchanged, new tables and rules present, or stop | 2 min |
| 5 | B | Push the code; switch both services on; confirm both are Live on `676c2b0` (on 29 Nov the server had to be deployed by hand) | 5–10 min |
| 6 | B | Look-only check (section 3) | 15 min |
| 7 | B | Copy the backup to Google Drive; send the "what is new" message (D8) | 5 min |
| 8 | C | After the move, on a later day: User Manual changes, shown to Basheer, then committed, which finishes the move (D7) | — |

Every UAT step of Claude's is asked and answered on its own.

**If something goes wrong**
- Step 3 fails: all five changes are undone together. Switch the old app
  back on.
- Step 4 fails: restore the step 2 backup. Nobody has used the app yet.
- After step 4 (D6):

| When the problem shows up | What we do |
|---|---|
| Before the team is back on the app | Go back fully: old app and the step 2 backup |
| Later, one screen or feature is broken | Keep the new app and fix it quickly; if needed, managers leave that screen alone until then |
| Later, nobody can work and the fix will take long | Put the old app back for a short time and keep the database; managers don't touch targets or plans until the new app returns |

Why targets and plans: the old app changes a person's target total but not
the brand figures under it, and it can be refused when it lowers a brand
figure on a manager's plan (read from the old app's code, 2026-12-19; not
tested).

## 3. What could be affected

Look-only check (step 6): open and **Cancel**, never save.

- **Basheer K (Admin):** User Directory shows "Hand over work"; Audit Log
  dates read "20 Dec 2026"; Brand Target Tracking opens.
- **Haroon Sidheeq (GM):** Team Targets on Jan–Mar 2027 shows brand boxes;
  Team Plans opens; Target vs Actuals "By brand" opens.
- **An Area Manager:** My Plans opens with "Own Plan" and "My Team"; My
  Work's "Showing" offers the team.
- **A rep:** My Work's tabs and drop-down lists; Log Activity offers the
  same types and the date box shows the new style.
- **A Marketing User:** New Marketing Lead form opens and its lists fill.

## 4. Not in this plan (with reasons)

- The "behind plan" business rule wording (BR-PL-14) — parked by Basheer, 17 Dec.
- In-app help changes — separate work (User Manual plan).
- Explainer videos — not redone at each move (Explainer Videos plan D21).

## 5. Business rules and records to update

After the move, same day:
- this plan's outcome; each moved plan's Status line says "on UAT 2026-12-20";
- Deployment-Topology: the exception is used;
- Progress-Archive entry and retro;
- Traceability item 13 wording and the scorecard republish, diff shown
  first (Backlog, 4 Oct: due with the next UAT move);
- Backlog: remove the old activity type list from the data-quality script
  (its D15).

User Manual sections to change: a new **My Work** section (none today);
When you sign in; Log what you did; Make your quarterly plan; See how you
are doing; Approve or reject your team's plans; See the team's plans;
Divide your target; Divide the SBU target; Manage users (Hand over work);
Marketing User; Part B Target & Coverage Planning and Insights Dashboard.
Each is checked against the screen's code first.

## 6. Technical addendum

| Rev | What | Touches existing rows? |
|---|---|---|
| 0070 | `activity_type_ref` (13 rows); FK on `activity.activity_type`; CHECK `chk_activity_account_required` replaced by a trigger | Validates every `activity` row against the FK; changes none |
| 0071 | `work_handover`, RLS, audit trigger | No |
| 0072 | `target_plan.team_amount_lakhs`, nullable | No |
| 0073 | `person_quarter_target_brand`, RLS, audit trigger | No |
| 0074 | `target_plan_brand_split.team_split_amount_lakhs`, nullable, range CHECK | No |

- `backend/alembic/env.py` runs each `upgrade` call in one transaction.
- Trial run: `scripts/restore_uat.ps1 -Keep` (drill mode, localhost:5433),
  then `alembic upgrade head` against that address only. The local copy is
  removed afterwards.
- Trial and before-check reads: `alembic_version`; `activity_type` values
  outside the 13; rows per main table; `brand_vendor_target` for 2026-Q4
  by SBU. All three RLS settings set and verified.
- Front end: Render uses `npm install --legacy-peer-deps` (Backlog,
  `typescript`/`openapi-typescript` conflict); the fresh-install check uses
  the same command, then `npm run build`.
- Step 3 (Git Bash, as on 10 Nov): load `backend/.env.uat`, unset
  `CORS_ORIGINS`, `alembic upgrade head`, then `alembic current` = `0074 (head)`.
- Step 5: `git push origin 676c2b0:uat`.
- Code rollback: push `0b36a75` back to `uat` (a forced push).
