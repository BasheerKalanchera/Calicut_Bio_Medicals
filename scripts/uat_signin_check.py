#!/usr/bin/env python3
"""Read-only: who has signed in, and when (Basheer's yes, 2026-12-25).

Reads auth.users, auth.sessions, user_profile and role in one read-only
transaction, then rolls back. Uses the owner connection
(ADMIN_DATABASE_URL): the app role can't read the auth tables. Stops unless
the database confirms the transaction is read-only.
`--env dev` runs the same check on Dev (backend/.env). Prints no emails.
"""
import argparse
import sys
from pathlib import Path

import psycopg2

sys.stdout.reconfigure(encoding="utf-8")
BACKEND = Path(__file__).resolve().parent.parent / "backend"
ENV_FILES = {"uat": BACKEND / ".env.uat", "dev": BACKEND / ".env"}


def load_env(path):
    pairs = (l.split("=", 1) for l in path.read_text(encoding="utf-8").splitlines()
             if "=" in l and not l.lstrip().startswith("#"))
    return {k.strip(): v.strip() for k, v in pairs}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--env", choices=["uat", "dev"], default="uat")
    env = p.parse_args().env
    conn = psycopg2.connect(load_env(ENV_FILES[env])["ADMIN_DATABASE_URL"], connect_timeout=15)
    try:
        conn.set_session(readonly=True, autocommit=False)
        cur = conn.cursor()
        cur.execute("SET LOCAL statement_timeout = '20s'")
        cur.execute("SELECT current_user, has_schema_privilege('auth', 'USAGE')")
        user, ok = cur.fetchone()
        print(f"{env.upper()}: connected as {user}; may read the login tables: {ok}")
        cur.execute("SHOW transaction_read_only")
        read_only = cur.fetchone()[0]
        print(f"read-only: {read_only}")
        if not ok or read_only != "on":
            return
        cur.execute("""
            SELECT coalesce(up.display_name, '(login without a profile)'), coalesce(r.role_name, '-'),
                   up.is_active,
                   to_char(u.last_sign_in_at AT TIME ZONE 'Asia/Kolkata', 'YYYY-MM-DD HH24:MI'),
                   (SELECT to_char(max(coalesce(s.refreshed_at AT TIME ZONE 'UTC', s.created_at))
                           AT TIME ZONE 'Asia/Kolkata', 'YYYY-MM-DD HH24:MI')
                      FROM auth.sessions s WHERE s.user_id = u.id)
            FROM auth.users u
            LEFT JOIN user_profile up ON up.id = u.id
            LEFT JOIN role r ON r.id = up.role_id
            ORDER BY u.last_sign_in_at DESC NULLS LAST""")
        rows = cur.fetchall()
        print(f"{len(rows)} logins. Name | role | active | last sign-in | last session use (IST)")
        for row in rows:
            print(" | ".join(str(c) for c in row))
    finally:
        conn.rollback()
        conn.close()


main()
