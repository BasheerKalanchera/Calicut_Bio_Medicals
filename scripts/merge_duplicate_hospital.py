#!/usr/bin/env python3
"""Merge a duplicate hospital (customer) into the one to keep.

Moves the duplicate's activities, contacts, installed machines and documents
to the kept hospital, then removes the duplicate. Stops, changing nothing, if
the duplicate has anything that needs a decision first: Opportunities,
marketing leads, projects, target-plan entries, branch hospitals, or a link
from any table this script doesn't know (each table pointing at a hospital is
read from the database itself, so a new one is caught).

Practice run by default: makes the change, prints it, then rolls back.
--apply commits. One transaction: all of it or none of it. Take a fresh UAT
backup (scripts/backup_uat.ps1) before an --apply on UAT; this script does
not. UAT: ask Basheer before every run, practice runs and --find included.

Usage (from anywhere; paths are worked out from this file):
  python -I -X utf8 scripts/merge_duplicate_hospital.py --env dev --find "oasis"
  python -I -X utf8 scripts/merge_duplicate_hospital.py --env uat --keep <id> --remove <id> [--apply]
On Dev, Basheer K is an SBU Manager (18 Dec 2026), so give --by "Abdul Latheef P".

Uses ADMIN_DATABASE_URL: activities have no UPDATE rule for the app's own
login, so the normal connection would silently move nothing. The audit log
records the person named by --by (an active Admin) as the one who changed
contacts, machines, documents and the removed hospital; activities have no
audit trigger, so add a Manager Note on the kept hospital to record the merge.

First use: UAT, 18 Dec 2026, "Oasis Hospital, puthanathani" merged into
"Oasis Hospital PUTHANATHANI" (Basheer) — docs/Progress-Archive-2026-12.md,
18 Dec, Plan & Chore 1.
"""
import argparse
import sys
from pathlib import Path

import psycopg2

REPO = Path(__file__).resolve().parent.parent
ENV_FILES = {"uat": REPO / "backend" / ".env.uat", "dev": REPO / "backend" / ".env"}

# Moved to the kept hospital: these only say which hospital a row belongs to.
MOVABLE = {
    ("activity", "account_id"),
    ("stakeholder", "account_id"),
    ("installed_asset", "account_id"),
    ("document", "account_id"),
}

# One line per row in the listing, so the person running it sees what moves.
DESCRIBE = {
    "activity": """SELECT x.id, x.activity_date::date, x.activity_type, u.display_name,
                          CASE WHEN x.opportunity_id IS NULL THEN '' ELSE 'linked to an Opportunity' END,
                          left(coalesce(x.notes, ''), 60)
                   FROM activity x JOIN user_profile u ON u.id = x.user_id
                   WHERE x.account_id = %s ORDER BY x.activity_date""",
    "stakeholder": "SELECT id, name, designation FROM stakeholder WHERE account_id = %s ORDER BY name",
    "installed_asset": """SELECT id, department, installation_date, is_competitor_equipment
                          FROM installed_asset WHERE account_id = %s""",
    "document": "SELECT id, file_name, uploaded_at::date FROM document WHERE account_id = %s",
}


def load_env(path):
    env = {}
    for line in path.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


class Stop(Exception):
    pass


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--env", choices=["uat", "dev"], required=True)
    ap.add_argument("--find", help="list hospitals whose name contains this text, then stop (read-only)")
    ap.add_argument("--keep", help="id of the hospital to keep")
    ap.add_argument("--remove", help="id of the duplicate to remove")
    ap.add_argument("--by", default="Basheer K", help="active Admin recorded in the audit log (default: Basheer K)")
    ap.add_argument("--apply", action="store_true", help="commit; without it, a practice run that rolls back")
    args = ap.parse_args()
    if not args.find and not (args.keep and args.remove):
        ap.error("give --find, or both --keep and --remove")
    if args.keep and args.keep == args.remove:
        ap.error("--keep and --remove are the same hospital")

    conn = psycopg2.connect(load_env(ENV_FILES[args.env])["ADMIN_DATABASE_URL"])
    conn.autocommit = False
    cur = conn.cursor()
    print(f"Environment: {args.env.upper()}")
    try:
        if args.find:
            conn.set_session(readonly=True)
            cur.execute("""SELECT a.id, a.name, z.name, a.created_at::date, u.display_name
                           FROM account a JOIN zone z ON z.id = a.zone_id
                           LEFT JOIN user_profile u ON u.id = a.created_by
                           WHERE a.name ILIKE %s ORDER BY a.name, a.created_at""", (f"%{args.find}%",))
            rows = cur.fetchall()
            print(f"Hospitals with '{args.find}' in the name: {len(rows)}")
            for r in rows:
                print(f"  {r[0]}  {r[1]!r}  zone {r[2]}  added {r[3]} by {r[4]}")
            conn.rollback()
            return 0

        print("MODE:", "APPLY (will commit)" if args.apply else "PRACTICE RUN (will roll back)")

        # Who the audit log records, set for this transaction only.
        cur.execute("""SELECT up.id FROM user_profile up JOIN role r ON r.id = up.role_id
                       WHERE up.display_name = %s AND up.is_active AND r.role_name = 'Admin'""", (args.by,))
        found = cur.fetchall()
        if len(found) != 1:
            raise Stop(f"expected one active Admin named {args.by!r}, found {len(found)}")
        by_id = str(found[0][0])
        cur.execute("SELECT set_config('app.current_user_id', %s, true)", (by_id,))
        cur.execute("SELECT cabio_app_uid()::text")
        if cur.fetchone()[0] != by_id:
            raise Stop("audit user not set")

        cur.execute("""SELECT a.id::text, a.name, z.name FROM account a JOIN zone z ON z.id = a.zone_id
                       WHERE a.id IN (%s, %s)""", (args.keep, args.remove))
        acc = {r[0]: (r[1], r[2]) for r in cur.fetchall()}
        for label, i in (("keep", args.keep), ("remove", args.remove)):
            if i not in acc:
                raise Stop(f"hospital to {label} not found: {i}")
        print(f"Keep:   {acc[args.keep][0]!r} ({acc[args.keep][1]})  {args.keep}")
        print(f"Remove: {acc[args.remove][0]!r} ({acc[args.remove][1]})  {args.remove}")
        if acc[args.keep][1] != acc[args.remove][1]:
            print("NOTE: the two hospitals are in different zones; the kept hospital's zone stays.")

        # Every table pointing at a hospital, from the database itself.
        cur.execute("""SELECT c.conrelid::regclass::text, att.attname
                       FROM pg_constraint c
                       JOIN pg_attribute att ON att.attrelid = c.conrelid AND att.attnum = ANY (c.conkey)
                       WHERE c.contype = 'f' AND c.confrelid = 'public.account'::regclass ORDER BY 1, 2""")
        refs = cur.fetchall()
        to_move, blocking = {}, []
        for tbl, col in refs:
            cur.execute(f'SELECT count(*) FROM {tbl} WHERE "{col}" = %s', (args.remove,))
            n = cur.fetchone()[0]
            if not n:
                continue
            if (tbl, col) in MOVABLE:
                to_move[tbl] = n
            else:
                blocking.append(f"{tbl}.{col}: {n}")
        if blocking:
            raise Stop("the duplicate has links that need a decision first: " + "; ".join(blocking))

        print("\nTo move:" if to_move else "\nNothing to move.")
        for tbl, n in to_move.items():
            print(f"  {tbl}: {n}")
            cur.execute(DESCRIBE[tbl], (args.remove,))
            for r in cur.fetchall():
                print("    " + "  ".join("" if v is None else str(v) for v in r))

        before = {}
        for tbl in to_move:
            cur.execute(f"SELECT count(*) FROM {tbl} WHERE account_id = %s", (args.keep,))
            before[tbl] = cur.fetchone()[0]
        for tbl, n in to_move.items():
            cur.execute(f"UPDATE {tbl} SET account_id = %s WHERE account_id = %s", (args.keep, args.remove))
            if cur.rowcount != n:
                raise Stop(f"{tbl}: moved {cur.rowcount}, expected {n}")
        cur.execute("DELETE FROM account WHERE id = %s", (args.remove,))
        if cur.rowcount != 1:
            raise Stop(f"removed {cur.rowcount} hospitals, expected 1")

        # Result.
        for tbl, n in to_move.items():
            cur.execute(f"SELECT count(*) FROM {tbl} WHERE account_id = %s", (args.keep,))
            after = cur.fetchone()[0]
            if after != before[tbl] + n:
                raise Stop(f"{tbl}: kept hospital has {after}, expected {before[tbl] + n}")
        cur.execute("""SELECT count(*) FROM audit_log WHERE table_name = 'account' AND record_id = %s
                       AND action = 'DELETE' AND changed_by = %s""", (args.remove, by_id))
        if cur.fetchone()[0] != 1:
            raise Stop("no audit log entry for the removal")
        print(f"\nMoved {sum(to_move.values())} row(s); removed the duplicate; audit log entry by {args.by}.")

        if args.apply:
            conn.commit()
            print("COMMITTED.")
        else:
            conn.rollback()
            print("PRACTICE RUN: rolled back, nothing changed.")
        return 0
    except Stop as e:
        conn.rollback()
        print(f"STOPPED, nothing changed: {e}")
        return 1
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
