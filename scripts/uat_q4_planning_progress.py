"""Read-only UAT check: target setting and planning progress for 2026-Q4
(01 Jan - 31 Mar 2027). One read-only transaction, Admin context, rolled back.
Ask Basheer before each run (UAT rule). Report in the table format of
docs/Progress-Archive-2026-12.md, "29 Dec - Targets and plans, third check"."""
import sys
from pathlib import Path

import psycopg2
import psycopg2.extras

sys.stdout.reconfigure(encoding="utf-8")
Q = "2026-Q4"
ENV_FILE = Path(__file__).resolve().parent.parent / "backend" / ".env.uat"
env = {}
for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
conn = psycopg2.connect(env["DATABASE_URL"])
conn.set_session(readonly=True, autocommit=False)
cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)


def q(sql, args=None):
    cur.execute(sql, args)
    return cur.fetchall()


a = q("""SELECT up.id, up.role_id, up.sbu_id FROM user_profile up JOIN role r ON r.id = up.role_id
         WHERE r.role_name IN ('Admin','General Manager') AND up.is_active LIMIT 1""")[0]
sbu = a["sbu_id"] or q("SELECT id FROM sbu WHERE name = 'Imaging'")[0]["id"]
q("""SELECT set_config('app.current_user_id',%s,true), set_config('app.current_role_id',%s,true),
     set_config('app.current_sbu_id',%s,true)""", (str(a["id"]), str(a["role_id"]), str(sbu)))


def check():
    v = q("""SELECT cabio_app_uid() uid, cabio_app_role_name() role, cabio_app_sbu_id() sbu,
             current_setting('transaction_read_only') ro, now() AT TIME ZONE 'Asia/Kolkata' t""")[0]
    assert v["uid"] and v["sbu"] and v["role"] in ("Admin", "General Manager") and v["ro"] == "on", v
    return f"{v['role']}, read-only {v['ro']}, {v['t']:%d %b %Y %H:%M} IST"


def show(title, rows):
    print(f"\n-- {title}: {len(rows)}")
    if rows:
        print("   [" + " | ".join(rows[0].keys()) + "]")
    for r in rows:
        print("   " + " | ".join(str(v) for v in r.values()))


print("Context:", check(), "| quarter", Q)
show("SBU brand targets for the quarter", q("""
    SELECT s.name sbu, b.name brand, t.vendor_target_amount_lakhs quarter_target, t.set_by_hand,
           t.updated_at::date updated
    FROM brand_vendor_target t JOIN brand b ON b.id = t.brand_id LEFT JOIN sbu s ON s.id = b.sbu_id
    WHERE t.planning_period = %s ORDER BY s.name, b.name""", (Q,)))
show("active brands with no target for the quarter", q("""
    SELECT s.name sbu, b.name brand FROM brand b LEFT JOIN sbu s ON s.id = b.sbu_id
    WHERE b.is_active AND NOT EXISTS (SELECT 1 FROM brand_vendor_target t
          WHERE t.brand_id = b.id AND t.planning_period = %s) ORDER BY s.name, b.name""", (Q,)))
show("every active person: target and plan", q("""
    SELECT s.name sbu, r.role_name AS role, u.display_name person, m.display_name manager,
           t.target_amount_lakhs target, sb.display_name set_by, t.updated_at::date target_updated,
           p.status plan_status,
           CASE WHEN p.status <> 'DRAFT' THEN p.target_amount_lakhs END plan_total,
           CASE WHEN p.status <> 'DRAFT' THEN p.team_amount_lakhs END of_which_team,
           CASE WHEN p.status <> 'DRAFT' THEN
             (SELECT count(*) FROM target_plan_account x WHERE x.target_plan_id = p.id) END customers,
           (p.updated_at AT TIME ZONE 'Asia/Kolkata')::date plan_updated, p.previous_approved_total_lakhs prev_approved
    FROM user_profile u JOIN role r ON r.id = u.role_id LEFT JOIN sbu s ON s.id = u.sbu_id
    LEFT JOIN user_profile m ON m.id = u.manager_id
    LEFT JOIN person_quarter_target t ON t.user_id = u.id AND t.planning_period = %s
    LEFT JOIN user_profile sb ON sb.id = t.set_by
    LEFT JOIN target_plan p ON p.user_id = u.id AND p.planning_period = %s
    WHERE u.is_active ORDER BY s.name NULLS LAST, r.role_name, u.display_name""", (Q, Q)))
show("targets or plans of inactive people", q("""
    SELECT u.display_name, 'target' kind FROM person_quarter_target t JOIN user_profile u ON u.id = t.user_id
    WHERE t.planning_period = %s AND NOT u.is_active
    UNION ALL SELECT u.display_name, 'plan' FROM target_plan p JOIN user_profile u ON u.id = p.user_id
    WHERE p.planning_period = %s AND NOT u.is_active""", (Q, Q)))
show("same customer on more than one plan in the same SBU", q("""
    SELECT s.name sbu, a.name customer,
           string_agg(u.display_name || ' ' || x.planned_amount_lakhs, ', ' ORDER BY u.display_name) who
    FROM target_plan_account x JOIN target_plan p ON p.id = x.target_plan_id
    JOIN user_profile u ON u.id = p.user_id JOIN account a ON a.id = x.account_id JOIN sbu s ON s.id = p.sbu_id
    WHERE p.planning_period = %s AND p.status <> 'DRAFT' GROUP BY s.name, a.id, a.name HAVING count(*) > 1 ORDER BY 1, 2""", (Q,)))
print("\nContext at end:", check())
conn.rollback()
conn.close()
