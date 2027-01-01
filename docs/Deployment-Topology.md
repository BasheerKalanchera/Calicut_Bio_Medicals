# Deployment Topology — Dev / Prod

**Status:** Decided, not yet executed — no Prod environment exists as of 2026-08-25.

**Revision (2026-08-25) — collapsed to 2 tiers (Dev / Prod), retiring the recurring UAT
rehearsal tier:** the 3-tier model below (Approved Decisions, Cost, Topology sections)
is superseded. Driver: **cognitive load on the Cabio Sales team**, not cost. Asking a
non-technical sales team to track "is this a real bug, or am I in UAT" is real overhead,
and it compounds with every feature that ships. Two supporting factors made this an
acceptable trade rather than a safety regression:

1. **Most of Milestone 2 (Target, Coverage planning, Reporting) is Manager-scoped.** RLS
   already restricts these screens to the Manager role, so a weekly batch's blast radius
   is naturally contained to a small, engaged audience — not the full rep force logging
   Activities/Opportunities daily. This gives an informal canary group for free, with no
   separate environment required.
2. **Small weekly batches are themselves a risk mitigant.** A bug in a small increment is
   easier to isolate and roll back than one in a milestone-sized drop — this substitutes
   for some of the safety that a separate rehearsal tier provided.

What this changes: no more "fresh empty UAT project for the next dev/test cycle" (the old
Phase B open item) — once the current UAT project is promoted to Prod, **Dev → Prod is
the only remaining hop**, on a weekly cadence, through a scheduled deploy window (see
Promotion Flow). What this does **not** change: migrations are still authored and run in
Dev first; Prod still never receives untested code. The former UAT → Prod promotion step
(2026-08-20 revision below) still happens once — it's the *ongoing* recreate-UAT cycle
that's retired, not the original promotion.

**Escape hatch, not a standing tier:** for a migration judged genuinely risky (touches
RLS policy definitions, auth, or a schema change on a large rep-facing table), spin up a
throwaway Supabase project for that one migration, verify, tear it down. This is
deliberately ad hoc — it must not regrow into a standing 3rd environment, which is the
exact cognitive-load problem this revision exists to remove.
*Training Videos access rule (Basheer, 2026-12-25):* tried on Dev instead of a
throwaway project; it covers only the new `training-videos` storage bucket.

---

**Revision (2026-07-25) — two-phase rollout, deferring the Pro spend (historical):**
rather than upgrading to Supabase Pro and creating all 3 projects up front, Dev and UAT
ran on the free tier while RLS (Phase 2E) was built and proven out with the Cabio Star
Sales team. Superseded by the 2026-08-25 revision above — there is no longer a Phase B
Pro-tier upgrade, since Dev + Prod is only 2 projects, within the free cap.

---

## Purpose

Milestone 1 gap-closure is complete (`42fa050`) and the demo was held July 20. After
that, the plan was to roll the app out to a small pilot group of star sales reps — real
users, real customer data — while Milestone 2 development continues. This doc records
why a single shared environment stopped being enough, and the topology decided on.

---

## Why a single environment stopped being enough

Today active development and the manual verification Basheer does himself run against
one shared Supabase project (`backend/.env`, flagged in `CLAUDE.md` as live and not
disposable). That was fine while the only audience was Basheer. It stops being fine the
moment real pilot reps depend on the data being there and correct, because Milestone 2
work (RLS, Target/Coverage/Reporting, notifications) means **active schema migrations
keep happening while pilot reps use the app.** Without any separation, every migration's
first real test would be production. The 2026-08-25 revision doesn't remove this
concern — it keeps Dev as the place migrations are authored and run first, and adds a
scheduled deploy window plus manager-scoped soft launch as the mitigation for what a
2nd rehearsal tier used to catch.

---

## Approved Decisions (current — 2-tier model)

| Decision Area | Approved Approach |
|---|---|
| Environment count | **2 tiers: Dev, Prod.** No recurring UAT/rehearsal project. |
| Dev | The existing Supabase project — reused as-is. **Free tier.** Basheer's local dev + all demos happen here before a weekly batch promotes. |
| Prod | **The current UAT Supabase project, promoted in place** once the extended-team UAT period signs off — same connection details, no new project, no data migration (real inflight opportunity/activity data already in it carries forward). All subsequent weeks: `main` → `prod` directly, through the scheduled deploy window. |
| Frontend hosting | Render Static Sites (free) for Prod |
| Backend hosting | Prod: Render Web Service, **Starter tier** ($7/mo, does not spin down) — the only ongoing paid line item |
| Rehearsal for risky migrations | Not a standing tier — a throwaway Supabase project, spun up and torn down per-migration, only when a change touches RLS/auth/large rep-facing tables |

### Historical decisions (superseded 2026-08-25)

**Revision (2026-08-20) — UAT-to-Prod data carry-forward (historical, still relevant to
the one-time promotion):** the original 3-tier plan assumed UAT would only ever hold
realistic-but-fake data and Prod would always be a brand-new empty Supabase project. That
broke once the Cabio Star Sales team began entering real inflight opportunities directly
into UAT. Decision: **Prod is the existing UAT Supabase project, promoted in place** (same
connection URL/keys, just relabeled) — avoids remapping Supabase Auth UUIDs and RLS
`auth.uid()` ownership across projects. This part of the 08-20 decision still stands; it's
the *next* clause ("a fresh empty UAT project is created afterward") that the 08-25
revision retires.

---

## Cost

| Component | Cost | Notes |
|---|---|---|
| Supabase — Dev + Prod | $0/mo | Free tier, 2 projects total, within the free cap — **no Pro upgrade needed under the 2-tier model** |
| Render — backend (Prod, Starter) | $7/mo | Avoids spin-down for real users |
| Render — frontend (Prod, static) | $0/mo | Free tier, no commercial-use restriction |
| **Total, once Prod exists** | **~$7/month** | vs. ~$59/mo under the retired 3-tier plan |

**Free-tier caveat to monitor:** Supabase's free tier has row/storage/bandwidth caps
beyond just the 2-project limit. Not a blocker today, but worth revisiting if Prod usage
grows — flagged here rather than resolved, since it wasn't sized under the old plan
either.

**Database sizing and connection pool:** UAT's free Nano database ran out of
memory on 2026-10-05 (cause and fix: `docs/Progress-Archive-2026-10.md`).
The Render backend's pool is capped at `DB_POOL_SIZE=5` + `DB_MAX_OVERFLOW=5`
(one worker, at most 10 connections), set on UAT that day. Production is
planned on a paid Supabase tier (Basheer, 2026-10-05); when it is set up,
size the pool to that tier's connection and memory limits rather than
copying 5 + 5, and update the Cost table above, which still assumes the
free tier. Run the Plan vs Actuals and Next Actions screens against a
realistic data volume before go-live.

**Automatic RLS trigger:** when Prod is set up, decline Supabase's
"enable RLS for the whole database" prompt and check Prod has no
out-of-band event trigger like the `ensure_rls` / `rls_auto_enable()` one
removed from UAT on 2026-09-10 (`docs/Progress-Archive-2026-11.md`, "Backlog
clean-up, closed entries"). A table should get RLS only from its own
migration.

**Direct login rights (Basheer, 2026-12-25):** at go-live, check that `anon`
and `authenticated` have no rights on any `public` table, that new tables
won't get them, and that Supabase's Data API is off. The same check covers
our database functions (migration 0077, 2026-12-26): direct logins may run
only the training video check, and new functions don't get the right. UAT was found with
full rights on all 44 tables on 25 Dec 2026 (Data API off); removal is in
`docs/Training-Videos-Page-Implementation-Plan.md` D17.

**Keep-alive:** no longer needed once Prod runs on Render's Starter tier (doesn't spin
down). The UptimeRobot monitor set up 2026-08-03 for the free-tier backend can be
retired once Prod is live on Starter.
About half its checks are `HEAD /api/v1/health`, which the backend answers with
405 (the route is GET-only); the rest are GETs answered 200. The monitor still
shows Up (checked 2026-10-03: up 5d 20h), so no change. The free plan can't
switch the method to GET (paid feature). If it ever reports UAT down while the
app works, make the route accept HEAD too (`api_route(..., methods=["GET", "HEAD"])`
in `backend/app/api/routers/health.py`).

---

## Topology

```
GitHub repo (single source, two long-lived branches)

  feature/*  ──PR──▶  main   (Dev, local — ongoing feature work, unchanged workflow)
                         │
                         │  weekly batch, merged during the scheduled deploy window
                         ▼
                        prod   (hosted — Render Prod service tracks this branch)
```

| | **Dev** | **Prod** |
|---|---|---|
| Branch | `main` | `prod` |
| Who uses it | Basheer only (demos happen here) | Cabio Sales team (daily); Managers are the first-touch group for new Manager-scoped features |
| Frontend | `npm run dev` on `localhost:5173` | Render Static Site |
| Backend | `uvicorn` on `localhost:8000` | Render Web Service (Starter) |
| Database | Supabase project #1 (current, free tier) | The promoted former-UAT Supabase project |
| Data | Freely disposable, test writes OK | Real customer/opportunity data — no test writes, ever |
| Migrations | Authored and run here first | Applied during the weekly deploy window, after Dev verification (incl. RLS/role smoke test) |

**Render backend Build Command (UAT service `calicut-bio-medicals`, 2026-10-25):**
`pip install .` — the SQLAlchemy `<2.1` cap now lives in `backend/pyproject.toml`
(`0ffe00c`), so the temporary pin `pip install . "sqlalchemy>=2.0,<2.1"` (2026-09-27)
was removed at the October UAT move; the rebuild installed SQLAlchemy 2.0.55.

### Promotion flow

**Branches**
- `main` — ongoing feature work. Local Dev tracks this, unchanged from today.
- `prod` — the promoted former-UAT branch. Render's Prod service tracks this branch;
  nothing reaches Prod except what's merged here.

**Fresh-install check (before every UAT/Prod promotion, 2026-09-27):** the day
before, Claude builds the backend from scratch in a throwaway environment on the
laptop, exactly as Render will — new venv, `pip install .` from `backend/`, start
the app, check `/api/v1/health`. It must start cleanly before the move goes ahead.
Why: Render always fetches the newest versions of the app's dependencies; on
2026-09-27 a new SQLAlchemy release stopped the UAT server mid-move, which a laptop
that never re-fetches couldn't have shown.

**Weekly batch promotion**
1. Feature work happens on `main` — unchanged.
2. Before merge, run an RLS/role smoke-test pass in Dev: a handful of test accounts
   across roles (rep, manager, admin) exercising the week's changes. This is the
   lightweight stand-in for what UAT's multi-user testing used to catch — it's what
   surfaced both real RLS bugs found during the notification feature build.
3. Merge `main` → `prod` **during the scheduled deploy window** (day/time: TBD — see Open
   Items). Alembic migrations run against Prod at this point; a brief service restart is
   the expected worst case, not a long freeze, for the additive/RLS-policy-shaped
   migrations seen so far.
4. Any user-reported fixes found in Prod during the week ride along in the *next* weekly
   batch, or go out same-week via the hotfix flow below if urgent.

**Hotfix flow (bug reported in Prod)**
1. Branch `fix/*` off `prod`.
2. Develop and sanity-check the fix locally against Dev.
3. Merge `fix/*` → `prod` directly (no intermediate rehearsal tier) — deploy during the
   next available window, or immediately if severity warrants an off-cycle deploy.
4. Cherry-pick the fix into `main` too, so ongoing feature work doesn't lose it or
   reintroduce the same bug at the next weekly promotion.

**UAT moves wait for adoption (Basheer, 2026-12-01)**
Features built after the 29 Nov UAT move stay on Dev until the team's use
of the features already on UAT has gone up after the training (held 23
and 24 Dec). Fixes to what is already on UAT are not held back. How much
use is enough: `docs/Team-Training-December-Implementation-Plan.md` D13.
**One exception (Basheer, 2026-12-15):** the 20 Dec 2026 move (was
19 Dec; Basheer, 2026-12-17), for the Target and Plan meetings, is a full
move of `main`: Activity Types, Hand Over Work, Marketing User access and
the Date Format Sweep go with it (Brand Targets per Person plan, D5). The
My Work redesign joins it if its E2E has passed by the end of 18 Dec (its
plan, D16). Used 20 Dec 2026, My Work redesign included
(`docs/UAT-Promotion-2026-12-20-Plan.md`). Later moves wait for adoption
again.
**Second exception (Basheer, 2026-12-25):** the Training Videos page goes
to UAT as soon as its E2E passes, and later video titles may follow the
same way (`docs/Training-Videos-Page-Implementation-Plan.md` D15). Used 27 Dec
2026 (`docs/UAT-Promotion-2026-12-27-Plan.md`).
**Move together (Basheer, 2026-12-31):** Help Pages goes to UAT only with
the "How do I…?" page (`docs/How-Do-I-Page-Implementation-Plan.md`, D19),
on Basheer's yes.

**After any restore, once the Training Videos page is on UAT (2026-12-25):**
the backup covers only the `public` schema and a restore drops permissions,
so nobody can open a training video until three things are done: re-run the
access rule's SQL block, recreate the private `training-videos` bucket, and
upload the videos again (same plan, section 6).

**After any restore, once migrations 0076 and 0077 are on that database
(2026-12-26):** they don't run again by themselves, and a new Supabase project
may give direct logins their rights afresh. In this order, as `postgres`:

1. If the app's login is missing (a new project), create it, with the password
   in the backend's `CABIO_APP_DB_PASSWORD` setting:
   `CREATE ROLE cabio_app WITH LOGIN NOINHERIT PASSWORD '<that password>';`
2. Re-run the video rule's SQL block (above).
3. Run the block below (the rights from migrations 0008, 0076 and 0077).
4. Check both that direct logins hold nothing but the video check, and that
   `cabio_app` can read the tables, add to a newly made one, and run every
   function of ours.

```sql
-- restore-rights: the app's login (as in 0008)
GRANT USAGE ON SCHEMA public TO cabio_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO cabio_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO cabio_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO cabio_app;

-- direct logins: tables and sequences (0076)
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON SEQUENCES FROM anon, authenticated;

-- direct logins: functions (0077)
DO $$
DECLARE f record;
BEGIN
  FOR f IN
    SELECT p.oid::regprocedure::text AS sig, p.proname FROM pg_proc p
    WHERE p.pronamespace = 'public'::regnamespace
      AND NOT EXISTS (SELECT 1 FROM pg_depend d WHERE d.classid = 'pg_proc'::regclass
                      AND d.objid = p.oid AND d.deptype = 'e')
  LOOP
    EXECUTE format('GRANT EXECUTE ON ROUTINE %s TO cabio_app', f.sig);
    EXECUTE format('REVOKE EXECUTE ON ROUTINE %s FROM PUBLIC, anon, authenticated', f.sig);
    IF f.proname = 'cabio_can_watch_training_video' THEN
      EXECUTE format('GRANT EXECUTE ON ROUTINE %s TO authenticated', f.sig);
    END IF;
  END LOOP;
END $$;
ALTER DEFAULT PRIVILEGES REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE EXECUTE ON FUNCTIONS FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT EXECUTE ON FUNCTIONS TO cabio_app;
```

**Last step of every UAT move: the User Manual (Basheer, 2026-12-06; videos taken out 2026-12-11)**
Every UAT move of a feature or fix — a full move or a fix ahead of one —
ends by updating the User Manual sections for the screens it changes, so
they reach the team together with the change. The move isn't finished
until that's done. Details: User Manual plan D20–D21. Explainer videos are
not redone at each UAT move: they get periodic refreshes once Phase 1
settles (Explainer Videos plan D21).

**Fix to UAT ahead of a full promotion** (used 2026-09-14 Admin/GM split,
2026-09-30 Opportunity editing, 2026-10-06 Next Actions; written down 2026-10-08)

When something on UAT is broken or urgent and can't wait for the next full move.
`main` always holds unfinished work and unreleased migrations, so a plain
`main` → `uat` merge isn't possible:
1. Write a hotfix plan for approval (its own doc, or a section of the feature's
   plan): what changes, which files, how it's tested.
2. Create `hotfix/<name>` from `uat`; build the fix there; run the full tests.
3. Merge into `uat` and deploy (own approval); Basheer opens the screen once on UAT.
4. Merge `uat` back into `main` as a whole (not cherry-pick); delete the hotfix
   branch.

**Migration caveat:** Alembic migrations form a strict chain (`down_revision`). If a
hotfix on `prod` adds a migration after `main` has already added newer ones, cherry-
picking that migration file into `main` will likely produce two competing heads —
reconcile by hand (rewire `down_revision`, or use `alembic merge`) rather than letting
`alembic upgrade` fail on divergent heads.

---

## Open Items (not yet done)

**One-time promotion (UAT → Prod):**
- [ ] Prove out RLS (Phase 2E) on UAT and get sign-off at the end of the extended
      team's UAT period. Star Sales had access by 2026-08-24; the extended
      sales team has had access since their walkthrough on 2026-08-29 (Basheer's call
      to proceed without waiting for Star Sales sign-off). See
      `docs/Progress-Archive-2026-08.md`'s 2026-08-24 and 2026-08-29 entries.
- [ ] Check direct login rights and the Data API (see "Direct login rights" above)
- [ ] Promote the existing UAT Supabase project to be Prod — relabel only, same
      connection URL/keys/project ref, no dump/restore, no new project created
- [ ] **Decide:** rename the `uat` branch to `prod`, or cut `prod` fresh from `uat` at
      the sign-off commit and retire the `uat` branch name — either works, pick one
- [ ] **Decide:** keep the existing Render service URLs as-is (they currently carry
      `-uat-` in the name, e.g. `cabio-sales-os-uat-frontend.onrender.com`) or create
      cleanly-named Prod services and repoint. Renaming avoids permanent "uat" branding
      in a URL the sales team bookmarks; keeping avoids re-doing CORS/env config and
      breaking existing bookmarks during the promotion itself. Flagged as a decision,
      not resolved here.
- [ ] Upgrade the Prod Render backend to Starter tier (whichever service ends up
      Prod-branded, per the decision above)
- [ ] Update Prod backend's `CORS_ORIGINS` if the frontend URL changes
- [ ] Smoke-test Prod end-to-end against the real (inherited) data before announcing
      cutover
- [ ] Retire the UptimeRobot keep-alive monitor once Prod is confirmed on Starter tier

**Ongoing 2-tier operation:**
- [ ] Pick and document the weekly deploy window (day + time, IST) — recommend a
      weekday evening after reps have logged the day's activity
- [ ] Communicate the deploy-window ritual to the Cabio Sales team once (what to expect,
      how long, who to report issues to) — this replaces "how UAT works" onboarding
- [ ] Define the RLS/role smoke-test checklist referenced in the Promotion Flow above —
      which test accounts, which roles, run against which screens
- [ ] Supabase Storage `documents` bucket + `SUPABASE_SERVICE_ROLE_KEY` secret must be
      provisioned for Prod when Opportunity Document Upload ships there (per-environment,
      outside the Alembic migration chain — same treatment as Dev's existing setup)

---

## References

- `Phase-2E-Security-Architecture.md` — RLS implementation, landed on Dev 2026-07-27
- `Prototype-Production-Parity-Audit.md` §6 — Milestone 1/2 scoping
- `CLAUDE.md` — current Dev Supabase project is live/shared, not disposable
- `.claude/session-handover-plan.md` and `.claude/session-handover-build.md`
  — session-to-session handoff, one per session type (split from
  `session-handover.md` 2026-10-16)
