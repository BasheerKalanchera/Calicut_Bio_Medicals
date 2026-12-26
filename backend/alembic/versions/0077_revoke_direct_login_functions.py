"""only the app's login may run our database functions

Revision ID: 0077
Revises: 0076
Create Date: 2026-12-26

docs/Direct-Login-Function-Rights-Implementation-Plan.md.

Functions can be run by everyone unless that is taken away, and `cabio_app`
ran ours only that way. So each function is granted to `cabio_app` first, then
revoked from `PUBLIC`, `anon` and `authenticated`. The training video check
keeps its grant to `authenticated`. Extension functions are left alone.

New functions made by the role running this migration start the same way. One
that a direct login must run needs its own GRANT in its migration.

Downgrade does nothing. If the app lacks a right, grant it to `cabio_app`.

Skipped, with a printed line, where those three logins are missing.
"""

from alembic import op
from sqlalchemy import text

revision = "0077"
down_revision = "0076"
branch_labels = None
depends_on = None


KEEP_FOR_AUTHENTICATED = "cabio_can_watch_training_video"

OUR_FUNCTIONS_SQL = """
    SELECT p.oid::regprocedure::text AS signature, p.proname
    FROM pg_proc p
    WHERE p.pronamespace = 'public'::regnamespace
      AND NOT EXISTS (
          SELECT 1 FROM pg_depend d
          WHERE d.classid = 'pg_proc'::regclass AND d.objid = p.oid AND d.deptype = 'e'
      )
    ORDER BY 1
"""

DEFAULTS_SQL = (
    # Without IN SCHEMA: a per-schema revoke has no effect on PUBLIC.
    "ALTER DEFAULT PRIVILEGES REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC",
    "ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE EXECUTE ON FUNCTIONS FROM anon, authenticated",
    "ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT EXECUTE ON FUNCTIONS TO cabio_app",
)


def upgrade() -> None:
    bind = op.get_bind()
    found = bind.execute(
        text("SELECT count(*) FROM pg_roles WHERE rolname IN ('anon', 'authenticated', 'cabio_app')")
    ).scalar()
    if found != 3:
        print("0077: direct Supabase logins or cabio_app not found, nothing changed")
        return
    for signature, name in bind.execute(text(OUR_FUNCTIONS_SQL)).all():
        op.execute(f"GRANT EXECUTE ON ROUTINE {signature} TO cabio_app")
        losers = "PUBLIC, anon, authenticated"
        if name == KEEP_FOR_AUTHENTICATED:
            op.execute(f"GRANT EXECUTE ON ROUTINE {signature} TO authenticated")
            losers = "PUBLIC, anon"
        op.execute(f"REVOKE EXECUTE ON ROUTINE {signature} FROM {losers}")
    for statement in DEFAULTS_SQL:
        op.execute(statement)


def downgrade() -> None:
    pass
