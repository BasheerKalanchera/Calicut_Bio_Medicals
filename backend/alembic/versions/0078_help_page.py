"""help_page: the `?` help moves into the database, with its first 19 texts

Revision ID: 0078
Revises: 0077
Create Date: 2026-12-28

docs/In-App-Help-Editor-Implementation-Plan.md, D1, D7, D8, D9a.

  - New table `help_page`, one row per screen or pop-up (`view_id`).
  - Everyone reads; only Admin and General Manager add or change; no delete
    policy, so help can't be removed (D8).
  - The texts (alembic/data/help_pages_first_19.json, a copy of
    docs/User-Manual-And-Help-Catchup-Implementation-Plan.md section 7) are
    loaded before the audit trigger is created, so the first load leaves no
    Audit Log entries.
  - RLS is enabled with policies in this same migration -- UAT's
    rls_auto_enable() event trigger turns RLS on with zero policies the
    moment a table exists (see 0053's docstring).

Downgrade drops the table with every help text, including later edits.
"""

import json
from pathlib import Path

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0078"
down_revision = "0077"
branch_labels = None
depends_on = None

_TABLE = "help_page"
_ADMIN_GM = "cabio_app_role_name() IN ('Admin', 'General Manager')"

PAGES = json.loads(
    (Path(__file__).parents[1] / "data" / "help_pages_first_19.json").read_text(encoding="utf-8")
)


def upgrade() -> None:
    table = op.create_table(
        _TABLE,
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("view_id", sa.String(50), nullable=False),
        sa.Column("title", sa.String(100), nullable=False),
        sa.Column("sections", postgresql.JSONB(), nullable=False),
        sa.Column("manager_note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.PrimaryKeyConstraint("id", name=f"{_TABLE}_pkey"),
        sa.UniqueConstraint("view_id", name=f"uq_{_TABLE}_view_id"),
        sa.ForeignKeyConstraint(["created_by"], ["user_profile.id"], name=f"{_TABLE}_created_by_fkey"),
        sa.ForeignKeyConstraint(["updated_by"], ["user_profile.id"], name=f"{_TABLE}_updated_by_fkey"),
    )
    op.bulk_insert(table, PAGES)
    op.execute(
        f"CREATE TRIGGER trg_updated_at BEFORE UPDATE ON {_TABLE} FOR EACH ROW EXECUTE FUNCTION update_updated_at();"
    )
    op.execute(
        f"CREATE TRIGGER trg_audit_{_TABLE} AFTER INSERT OR UPDATE OR DELETE ON {_TABLE} "
        "FOR EACH ROW EXECUTE FUNCTION audit_log_row_change();"
    )
    op.execute(f"ALTER TABLE {_TABLE} ENABLE ROW LEVEL SECURITY;")
    op.execute(f"CREATE POLICY {_TABLE}_read ON {_TABLE} FOR SELECT USING (true);")
    op.execute(f"CREATE POLICY {_TABLE}_insert ON {_TABLE} FOR INSERT WITH CHECK ({_ADMIN_GM});")
    op.execute(
        f"CREATE POLICY {_TABLE}_update ON {_TABLE} FOR UPDATE USING ({_ADMIN_GM}) WITH CHECK ({_ADMIN_GM});"
    )


def downgrade() -> None:
    op.drop_table(_TABLE)
