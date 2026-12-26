"""remove direct Supabase logins' rights on the tables

Revision ID: 0076
Revises: 0075
Create Date: 2026-12-26

docs/Training-Videos-Page-Implementation-Plan.md, D17 and section 6.

The `anon` and `authenticated` logins go straight to Supabase, past our
server. They lose every right on the tables and sequences in `public`, and new
ones made by the role running this migration no longer get any. `cabio_app`,
`service_role` and rights held by `PUBLIC` are left alone: the app uses them.

Default rights held by Supabase's own `supabase_admin` role can't be changed
by us; they apply only to tables that role creates.

Downgrade does nothing, so an undo can't reopen the tables.

Skipped, with a printed line, where those logins are missing (the
`postgres:17` rehearsal copy).
"""

from alembic import op
from sqlalchemy import text

revision = "0076"
down_revision = "0075"
branch_labels = None
depends_on = None


UPGRADE_SQL = (
    "REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated",
    "REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM anon, authenticated",
    "ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated",
    "ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON SEQUENCES FROM anon, authenticated",
)


def upgrade() -> None:
    found = op.get_bind().execute(
        text("SELECT count(*) FROM pg_roles WHERE rolname IN ('anon', 'authenticated')")
    ).scalar()
    if found != 2:
        print("0076: direct Supabase logins not found, nothing to remove")
        return
    for statement in UPGRADE_SQL:
        op.execute(statement)


def downgrade() -> None:
    pass
