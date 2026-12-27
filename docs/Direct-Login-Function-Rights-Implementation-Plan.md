# Direct Logins: Remove the Right to Run Our Database Functions — Implementation Plan

**Status:** Approved 2026-12-26 (Basheer). Built and checked on Dev, 26 Dec (`651eb71`, pushed): 0077 applied, 6 of 6 checks passed (Basheer). On UAT since 27 Dec (D3; `docs/UAT-Promotion-2026-12-27-Plan.md`). Reviewed up to `651eb71`.
**Plan review:** architect-reviewer, 2026-12-26, 3 findings (1 medium, 2 low), all checked and corrected here; none High.
**Traceability rows:** none; security hardening, follows the Training Videos plan's D17.
**Design / discussion:** chat with Basheer, 26 Dec 2026, after the code review of `98ba3ad`.

## Decisions

- D1. Direct Supabase logins (`anon`, `authenticated`) lose the right to run our database functions. The one exception is the training video check, which signed-in logins need — Basheer, 2026-12-26
- D2. Functions we add later don't get that right either, by changing the database's default for our migration login. The lighter option is to leave the default and remember it in each new migration — Basheer, 2026-12-26
- D3. It goes to UAT in the same move as Training Videos — Basheer, 2026-12-26

## Figures and sources

- 19 functions of ours in `public`; 18 of them (all but the video check) are on default permissions, so anyone may run them — read-only Dev query, 26 Dec 2026
- 8 of those that can be called directly run with the owner's full rights; 5 are trigger functions, which can't be called directly — same query and `docs/Physical-Schema.sql`
- 31 functions belonging to database extensions are also in `public`; this plan doesn't touch them — same query
- `cabio_app`, the app's login, has no permission of its own on those 18; it runs them only through the permission everyone has — same query
- The only direct-login rule outside `public` is `training_videos_read` — same query
- `cabio_app_account_opportunities` returns a customer's Opportunity names with no login check — `docs/Physical-Schema.sql`. The other seven haven't been checked one by one
- UAT's Data API is off — Basheer, Supabase dashboard, 25 Dec 2026
- UAT's function permissions: not looked at

## 1. In plain terms

The database holds small ready-made queries (functions). Some read the tables with full rights, so the app can fetch one specific thing the person couldn't otherwise read. Today anyone who reaches Supabase directly can run them too, even though migration 0076 took away their rights on the tables.

This change lets only the app's own login run them. No screen changes, and no records change.

**Main risk:** the app's login runs these functions today only because everyone can. So it must be given its own permission first, in the same change. If that is missed, most screens fail, because the rules on who sees which record call these functions.

### On a phone

No screen changes.

## 2. Build order

One step, on Dev. Nothing stops working if the change is right.

1. Migration 0077 (check `alembic heads` first: the plan-visibility work also adds one). Basheer runs `upgrade head`.
2. Checks on Dev (section 3), regenerate `Physical-Schema.sql`, full backend tests, commit.
3. UAT (own yes, with the Training Videos move): read-only look at UAT's function permissions first; apply; check. UAT takes changes in number order, so this one must come directly after 0076. If the parked plan-visibility change has taken 0077 by then, the two are reordered before the move.

**Checks after applying (read-only):** `anon` can run none of our functions; `authenticated` only the video check; `cabio_app` all of them; an extension function still works for the app.

**Undo:** downgrade does nothing, as in 0076. If the app loses a permission, the fix is to grant it to `cabio_app`, not to reopen the functions.

## 3. What could be affected

- (a) Screens that request data: every screen whose rules or lists call these functions. Check on Dev, signed in as Sales Staff and as a manager: My Pipeline, Customer 360, My Work, Target & Coverage Planning.
- (b) Reports or links: the Dashboard reports; open one.
- (c) Saves: save one activity on Dev (on Basheer's yes; activities can't be deleted), which fires the triggers.
- Training videos: one allowed and one refused login.

## 4. Not in this plan (with reasons)

- Extension functions: not ours; they don't read our tables.
- Functions owned by Supabase's `supabase_admin`: we can't change its defaults, and all of ours belong to `postgres`.
- Adding login checks inside each function: the app's use of them doesn't change.

## 5. Business rules and records to update

- `docs/Deployment-Topology.md`, after any restore (it drops permissions): give `cabio_app` back its table and sequence rights (as in migration 0008), re-run the video rule's block, then 0076's and 0077's statements. Check both that direct logins hold nothing but the video check, and that `cabio_app` can read the tables and run every function of ours. A second check matters because the app could be broken while the first one passes.
- `docs/Deployment-Topology.md` "Direct login rights" (go-live check): extend to functions.
- `docs/Backlog.md`: remove "Hospital-wise planning: overlap helper not locked to the app"; this change does it.
- Training Videos plan: note that D17's UAT move includes 0077.

## 6. Technical addendum

Migration `0077_revoke_direct_login_functions.py`, in this order, in one transaction:

1. Skip with a printed line unless `anon`, `authenticated` and `cabio_app` all exist.
2. For each function in `public` that doesn't belong to an extension: `GRANT EXECUTE … TO cabio_app`, then `REVOKE EXECUTE … FROM PUBLIC, anon, authenticated`. For `cabio_can_watch_training_video(text)`, keep the grant to `authenticated`.
3. Defaults (D2): `ALTER DEFAULT PRIVILEGES REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC` (must be without `IN SCHEMA`; a per-schema revoke has no effect on `PUBLIC`); then, `IN SCHEMA public`, revoke from `anon, authenticated` and grant to `cabio_app`. The first line covers every schema where `postgres` creates functions.

Tests: the mocked backend tests can't see permissions, so the Dev checks in section 2 are the real test.
