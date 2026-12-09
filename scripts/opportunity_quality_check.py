#!/usr/bin/env python3
"""Read-only Opportunity quality check: how many Opportunities fail each of
the 15 checks of a good Opportunity, and how long each check takes. Prints
counts and timings only -- no names. One read-only transaction, rolled back.
First run on UAT 9 Dec 2026 (docs/Progress-Archive-2026-12.md, "Adoption
measures and the Opportunity quality checks"). Kept to start with a few
checks and add more from the 15 over time (Basheer, 9 Dec).
UAT: ask Basheer first, even read-only. Write the output to the session
scratchpad, never into the repo.
Usage: python scripts/opportunity_quality_check.py --env dev|uat <output-file>
"""
import argparse
import sys
import time
from pathlib import Path

import psycopg2
import psycopg2.extras

REPO = Path(__file__).resolve().parent.parent
ENV_FILES = {"uat": REPO / "backend" / ".env.uat", "dev": REPO / "backend" / ".env"}

# Shared building blocks. "Open" = status not terminal (Active, On Hold).
BASE = """
WITH today AS (SELECT (now() AT TIME ZONE 'Asia/Kolkata')::date AS d),
opp AS (
  SELECT o.*, st.status_code, st.is_terminal, sg.stage_name, sg.display_order,
         sg.default_win_probability
  FROM opportunity o
  JOIN opportunity_status st ON st.id = o.status_id
  JOIN opportunity_stage sg ON sg.id = o.stage_id
),
open_opp AS (SELECT * FROM opp WHERE NOT is_terminal),
active_opp AS (SELECT * FROM opp WHERE status_code = 'ACTIVE'),
stage_rank AS (SELECT id, RANK() OVER (ORDER BY display_order) AS rk FROM opportunity_stage),
open_na AS (  -- open next actions, by Opportunity
  SELECT a.opportunity_id, r.due_date
  FROM reminder r JOIN activity a ON a.id = r.activity_id
  WHERE NOT r.is_completed AND a.opportunity_id IS NOT NULL
),
last_visit AS (  -- visit, call, meeting, email (counts as a visit, BR-OP-20)
  SELECT opportunity_id, max(activity_date) AS last_at
  FROM activity
  WHERE opportunity_id IS NOT NULL
    AND activity_type IN ('VISIT','CALL','MEETING','EMAIL')
  GROUP BY opportunity_id
),
not_visited AS (
  SELECT o.id FROM active_opp o LEFT JOIN last_visit v ON v.opportunity_id = o.id, today
  WHERE coalesce(v.last_at, o.created_at)::date <= today.d - 30
),
opp_changes AS (
  SELECT record_id, changed_at, old_data, new_data
  FROM audit_log WHERE table_name = 'opportunity' AND action = 'UPDATE'
)
"""

CHECKS = [
    ("1 Duplicate: another open Opportunity, same customer, same product",
     """SELECT DISTINCT a.id FROM open_opp a
        JOIN opportunity_item ia ON ia.opportunity_id = a.id AND ia.product_id IS NOT NULL
        JOIN opportunity_item ib ON ib.product_id = ia.product_id AND ib.opportunity_id <> a.id
        JOIN open_opp b ON b.id = ib.opportunity_id AND b.account_id = a.account_id"""),
    ("2 No products, or value zero or less",
     """SELECT o.id FROM open_opp o
        LEFT JOIN opportunity_item i ON i.opportunity_id = o.id
        GROUP BY o.id HAVING count(i.id) = 0 OR sum(i.extended_value_lakhs) <= 0"""),
    ("3 No contact person (any stage, from Lead: Basheer, 9 Dec)",
     """SELECT o.id FROM open_opp o
        WHERE NOT EXISTS (SELECT 1 FROM opportunity_stakeholder s WHERE s.opportunity_id = o.id)"""),
    ("4 Too long in stage (BR-OP-06 limits; from last stage change)",
     """SELECT o.id FROM active_opp o CROSS JOIN today
        LEFT JOIN LATERAL (
          SELECT max(c.changed_at) AS moved_at FROM opp_changes c
          WHERE c.record_id = o.id AND c.old_data->>'stage_id' IS DISTINCT FROM c.new_data->>'stage_id'
        ) m ON true
        WHERE today.d - coalesce(m.moved_at, o.created_at)::date >
          CASE o.stage_name WHEN 'Lead' THEN 14 WHEN 'Qualified' THEN 7 WHEN 'Demo' THEN 7
            WHEN 'Negotiation' THEN 5 WHEN 'Order' THEN 2 WHEN 'Delivery & Installation' THEN 30
            ELSE NULL END"""),
    ("5 Skipped a stage in one save (ever)",
     """SELECT DISTINCT o.id FROM open_opp o
        JOIN opp_changes c ON c.record_id = o.id
        JOIN stage_rank so ON so.id::text = c.old_data->>'stage_id'
        JOIN stage_rank sn ON sn.id::text = c.new_data->>'stage_id'
        WHERE sn.rk - so.rk > 1"""),
    ("6 Closing date passed",
     """SELECT o.id FROM active_opp o, today WHERE o.expected_closure_date < today.d"""),
    ("7 Closing date moved later twice or more",
     """SELECT o.id FROM open_opp o JOIN opp_changes c ON c.record_id = o.id
        WHERE (c.new_data->>'expected_closure_date')::date > (c.old_data->>'expected_closure_date')::date
        GROUP BY o.id HAVING count(*) >= 2"""),
    ("8 50%+ chance with no closing date",
     """SELECT o.id FROM active_opp o WHERE o.win_probability >= 50 AND o.expected_closure_date IS NULL"""),
    ("9 Chance far from stage's usual (trial: 30 points or more)",
     """SELECT o.id FROM active_opp o WHERE abs(o.win_probability - o.default_win_probability) >= 30"""),
    ("10 50%+ chance, no visit in 30 days",
     """SELECT o.id FROM active_opp o JOIN not_visited n ON n.id = o.id WHERE o.win_probability >= 50"""),
    ("11 No open next action",
     """SELECT o.id FROM active_opp o
        WHERE NOT EXISTS (SELECT 1 FROM open_na n WHERE n.opportunity_id = o.id)"""),
    ("12 Next action overdue (due today is not overdue)",
     """SELECT DISTINCT o.id FROM open_opp o JOIN open_na n ON n.opportunity_id = o.id, today
        WHERE (n.due_date AT TIME ZONE 'Asia/Kolkata')::date < today.d"""),
    ("13 No visit in 30 days",
     """SELECT id FROM not_visited"""),
    ("14 On Hold past its restart date",
     """SELECT o.id FROM open_opp o, today WHERE o.status_code = 'ON_HOLD' AND o.reactivation_date <= today.d"""),
    ("15 Open next action on a Won or Lost Opportunity",
     """SELECT DISTINCT o.id FROM opp o JOIN open_na n ON n.opportunity_id = o.id WHERE o.is_terminal"""),
]


def load_env(path: Path) -> dict:
    env = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--env", choices=["uat", "dev"], required=True)
    p.add_argument("out")
    args = p.parse_args()
    out = open(args.out, "w", encoding="utf-8")

    def say(s=""):
        print(s)
        out.write(s + "\n")

    conn = psycopg2.connect(load_env(ENV_FILES[args.env])["DATABASE_URL"])
    conn.set_session(readonly=True, autocommit=False)
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    try:
        cur.execute("""SELECT up.id, up.sbu_id, up.role_id, r.role_name FROM user_profile up
                       JOIN role r ON r.id = up.role_id
                       WHERE r.role_name IN ('Admin','General Manager') AND up.is_active LIMIT 1""")
        adm = cur.fetchone()
        cur.execute("SELECT set_config('app.current_user_id', %s, true), "
                    "set_config('app.current_sbu_id', %s, true), "
                    "set_config('app.current_role_id', %s, true)",
                    (str(adm["id"]), str(adm["sbu_id"]) if adm["sbu_id"] else "", str(adm["role_id"])))
        cur.execute("SELECT cabio_app_uid() AS uid, cabio_app_role_name() AS role, cabio_app_sbu_id() AS sbu")
        v = cur.fetchone()
        if v["uid"] is None or v["role"] not in ("Admin", "General Manager"):
            say(f"RLS context not set: {v}. Aborting.")
            return
        say(f"Environment: {args.env.upper()}  RLS role: {v['role']} (uid set: yes)")

        cur.execute(BASE + "SELECT (SELECT count(*) FROM open_opp) AS open_n, "
                    "(SELECT count(*) FROM active_opp) AS active_n, "
                    "(SELECT count(*) FROM opp WHERE is_terminal) AS closed_n, "
                    "(SELECT count(*) FROM opp_changes) AS changes_n")
        c = cur.fetchone()
        say(f"Open Opportunities: {c['open_n']} (Active {c['active_n']}); Won/Lost: {c['closed_n']}; "
            f"Opportunity change-history rows: {c['changes_n']}")
        say()

        failing = set()
        total_ms = 0.0
        for label, sql in CHECKS:
            t = time.perf_counter()
            cur.execute(BASE + sql)
            ids = {r["id"] for r in cur.fetchall()}
            ms = (time.perf_counter() - t) * 1000
            total_ms += ms
            if not label.startswith("15"):
                failing |= ids
            say(f"{label}: {len(ids)} Opportunities, {ms:.0f} ms")

        union_sql = BASE + "SELECT count(DISTINCT id) AS n FROM (" + \
            " UNION ALL ".join(f"({s})" for _, s in CHECKS[:14]) + ") u"
        t = time.perf_counter()
        cur.execute(union_sql)
        n_all = cur.fetchone()["n"]
        ms_all = (time.perf_counter() - t) * 1000
        say()
        say(f"15 checks one by one: {total_ms:.0f} ms in all (includes the network round trip each time)")
        say(f"All checks 1-14 in one query: {ms_all:.0f} ms; open Opportunities failing at least one: {n_all}")
    finally:
        conn.rollback()
        conn.close()
        out.close()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
