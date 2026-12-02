#!/usr/bin/env python3
"""Move a person's open next actions to another person, on Dev or UAT.

Written 2 Dec 2026 (Plan & Chore) for Rudrappa -> Abijith P: Shruthi chose to
move only the next actions on an Opportunity (archive 2 Dec). Kept in
scripts/ until the move is done on UAT, then removed. No client data here:
the two people's names are given when it runs.

    backend/.venv/Scripts/python.exe -I -X utf8 scripts/move_next_actions.py "<from>" "<to>" --only-opportunity            # Dev preview
    ... --apply --rollback     # Dev write test, saves nothing
    ... --apply                # Dev write
    ... --env uat --expect 7 [--apply [--rollback]]                                                                       # UAT, own yes

What it does, all or nothing, in one transaction as an active Admin:
- Finds exactly one person for each name (display name starting with it).
- Picks the "from" person's open next actions; with --only-opportunity, only
  those on an Opportunity (customer-level ones stay where they are).
- Stops if any of those Opportunities is not owned by the "to" person (the
  move would hand him a next action on someone else's Opportunity), or if
  --expect is given and the count differs.
- Without --apply: read-only preview. With --apply: changes who each next
  action is assigned to (nothing else: text, due date and the visit or call
  that set it stay as they are), reads back, commits only if every check
  passes. With --apply --rollback: the same, then rolled back.
"""
import argparse
import sys
from pathlib import Path

import psycopg2
import psycopg2.extras

ROOT = Path(__file__).resolve().parent.parent
ENV_FILES = {"dev": ROOT / "backend" / ".env", "uat": ROOT / "backend" / ".env.uat"}

PICK_SQL = """
SELECT r.id, (r.due_date AT TIME ZONE 'Asia/Kolkata')::date AS due, r.reminder_text,
       ac.name AS customer, op.id AS opp_id, op.name AS opp, op.owner_id, ow.display_name AS opp_owner
FROM reminder r JOIN activity a ON a.id = r.activity_id
JOIN account ac ON ac.id = a.account_id
LEFT JOIN opportunity op ON op.id = a.opportunity_id
LEFT JOIN user_profile ow ON ow.id = op.owner_id
WHERE r.assigned_to_user_id = %(from_id)s AND NOT COALESCE(r.is_completed, false)
ORDER BY (op.id IS NULL), r.due_date, ac.name
"""


def load_env(path: Path) -> dict[str, str]:
    env = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("from_name")
    ap.add_argument("to_name")
    ap.add_argument("--env", choices=["dev", "uat"], default="dev")
    ap.add_argument("--only-opportunity", action="store_true")
    ap.add_argument("--expect", type=int, help="stop unless exactly this many next actions are picked")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--rollback", action="store_true", help="with --apply: write, read back, then roll back")
    args = ap.parse_args()
    if args.rollback and not args.apply:
        sys.exit("STOP: --rollback is only used with --apply")

    url = load_env(ENV_FILES[args.env]).get("DATABASE_URL", "")
    url = url.replace("postgresql+psycopg2://", "postgresql://").replace("postgresql+asyncpg://", "postgresql://")
    looks_uat = "uat" in url.lower() or ":6543" in url
    if args.env == "dev" and looks_uat:
        sys.exit("REFUSING: backend/.env looks like UAT, not Dev")
    if args.env == "uat" and not looks_uat:
        sys.exit("REFUSING: backend/.env.uat does not look like UAT")

    conn = psycopg2.connect(url)
    conn.autocommit = False
    if not args.apply:
        conn.set_session(readonly=True, autocommit=False)
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    # Transaction-local settings: UAT's pooler may hand each transaction a
    # different connection (cabio-db-and-scripting skill).
    cur.execute("""SELECT up.id, up.sbu_id, up.role_id, up.display_name FROM user_profile up
                   JOIN role r ON r.id = up.role_id
                   WHERE r.role_name = 'Admin' AND up.is_active ORDER BY up.display_name LIMIT 1""")
    admin = cur.fetchone()
    if not admin:
        sys.exit("STOP: no active Admin user found")

    def set_rls() -> None:
        cur.execute("SELECT set_config('app.current_user_id', %s, true), set_config('app.current_sbu_id', %s, true),"
                    " set_config('app.current_role_id', %s, true)",
                    (str(admin["id"]), str(admin["sbu_id"] or ""), str(admin["role_id"])))
        cur.execute("SELECT cabio_app_uid() AS uid, cabio_app_role_name() AS role_name, cabio_app_sbu_id() AS sbu")
        v = cur.fetchone()
        if v["uid"] is None or v["role_name"] != "Admin":
            conn.rollback()
            sys.exit(f"STOP: RLS settings not in place: {v}")

    def stop(msg: str) -> None:
        conn.rollback()
        conn.close()
        sys.exit(f"STOP: {msg} - nothing saved")

    set_rls()

    def person(name: str) -> dict:
        cur.execute("""SELECT up.id, up.display_name, up.is_active, r.role_name, s.name AS sbu
                       FROM user_profile up JOIN role r ON r.id = up.role_id LEFT JOIN sbu s ON s.id = up.sbu_id
                       WHERE up.display_name ILIKE %s""", (name.replace("%", r"\%") + "%",))
        found = cur.fetchall()
        if len(found) != 1:
            stop(f"'{name}' matches {len(found)} people: {[f['display_name'] for f in found]}")
        return found[0]

    src, dst = person(args.from_name), person(args.to_name)
    if not dst["is_active"]:
        stop(f"{dst['display_name']} is switched off")
    mode = ("WRITE TEST (rolled back)" if args.rollback else "APPLY") if args.apply else "PREVIEW (read-only, nothing written)"
    print(f"{mode} on {args.env.upper()} as {admin['display_name']}")
    for tag, p in (("From", src), ("To  ", dst)):
        print(f"{tag}: {p['display_name']} ({p['role_name']}, {p['sbu'] or 'no SBU'}, {'active' if p['is_active'] else 'switched off'})")

    cur.execute(PICK_SQL, {"from_id": src["id"]})
    open_all = cur.fetchall()
    picked = [r for r in open_all if r["opp_id"]] if args.only_opportunity else open_all
    print(f"\nOpen next actions in {src['display_name']}'s name: {len(open_all)}; to move: {len(picked)}"
          f"{' (on an Opportunity only)' if args.only_opportunity else ''}")
    for r in picked:
        print(f"  {r['due']:%d %b %y} | {r['customer']} | {r['opp'] or '(customer level)'} | {r['reminder_text'][:70]}")

    problems = [f"{r['customer']} / {r['opp']}: Opportunity owned by {r['opp_owner']}, not {dst['display_name']}"
                for r in picked if r["opp_id"] and r["owner_id"] != dst["id"]]
    if args.expect is not None and len(picked) != args.expect:
        problems.append(f"expected {args.expect} next actions, found {len(picked)}")
    if not picked:
        problems.append("nothing to move")
    print(f"Problems: {len(problems)}")
    for p in problems:
        print("  -", p)

    if not args.apply:
        conn.rollback()
        conn.close()
        print("\nPREVIEW ONLY - nothing written.")
        return
    if problems:
        stop("checks did not pass")

    set_rls()
    ids = [r["id"] for r in picked]
    cur.execute("""UPDATE reminder SET assigned_to_user_id = %s, updated_by = %s
                   WHERE id = ANY(%s::uuid[]) AND assigned_to_user_id = %s AND NOT COALESCE(is_completed, false)""",
                (dst["id"], admin["id"], [str(i) for i in ids], src["id"]))
    if cur.rowcount != len(ids):
        stop(f"update changed {cur.rowcount} rows, expected {len(ids)}")
    cur.execute("SELECT count(*) AS n FROM reminder WHERE id = ANY(%s::uuid[]) AND assigned_to_user_id = %s",
                ([str(i) for i in ids], dst["id"]))
    back = cur.fetchone()["n"]
    cur.execute("SELECT cabio_app_uid() AS uid")
    if back != len(ids) or cur.fetchone()["uid"] is None:
        stop(f"read-back found {back} of {len(ids)}")
    cur.execute("SELECT count(*) AS n FROM reminder WHERE assigned_to_user_id = %s AND NOT COALESCE(is_completed, false)",
                (src["id"],))
    left = cur.fetchone()["n"]
    if args.rollback:
        conn.rollback()
        conn.close()
        print(f"\nWRITE TEST PASSED, ROLLED BACK - nothing saved. Would move {len(ids)}; "
              f"{left} would stay in {src['display_name']}'s name.")
        return
    conn.commit()
    conn.close()
    print(f"\nCOMMITTED on {args.env.upper()} - {len(ids)} next actions moved to {dst['display_name']}; "
          f"{left} still in {src['display_name']}'s name.")


if __name__ == "__main__":
    main()
