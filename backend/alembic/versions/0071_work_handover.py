"""add work_handover table

Revision ID: 0071
Revises: 0070
Create Date: 2026-12-03

Changes (Hand Over Work -- see docs/Hand-Over-Work-Implementation-Plan.md,
D8, D14, D16):
  - New `work_handover` table: one row per hand-over -- who gave, who
    received, who did it, when, the counts, and the list of what moved
    (`items` jsonb, read back by the receiver's "what was handed to you"
    list).
  - Why a table and not a line in `audit_log`: `audit_log` has only a SELECT
    policy for Admin/General Manager (migration 0030), so the app cannot
    write to it, and a receiver (usually a rep) could not read it back.
  - RLS: enabled.
      - `work_handover_select` (FOR SELECT): the receiver, the giver, Admin
        and General Manager.
      - `work_handover_insert` (FOR INSERT): Admin and General Manager only,
        and `done_by = cabio_app_uid()` so no one can record a hand-over as
        someone else.
    No UPDATE/DELETE policy at all: a hand-over row is a record, never edited
    (default deny with RLS enabled).
  - The existing `audit_log_row_change()` trigger is attached (INSERT only, as
    on `document`), so each hand-over shows in the Audit Log as one Added
    line. The trigger is SECURITY DEFINER, so it can write to `audit_log`.
  - Indexes on the two lookup columns: the receiver's list and the giver's
    history.
  - `cabio_app` needs no explicit grant: migration 0008's default privileges
    cover tables created afterwards.
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0071"
down_revision = "0070"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "work_handover",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("from_user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("to_user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("done_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("done_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("opportunity_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("project_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("marketing_lead_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("next_action_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("items", postgresql.JSONB(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="work_handover_pkey"),
        sa.ForeignKeyConstraint(["from_user_id"], ["user_profile.id"], name="work_handover_from_user_id_fkey"),
        sa.ForeignKeyConstraint(["to_user_id"], ["user_profile.id"], name="work_handover_to_user_id_fkey"),
        sa.ForeignKeyConstraint(["done_by"], ["user_profile.id"], name="work_handover_done_by_fkey"),
        sa.CheckConstraint("from_user_id <> to_user_id", name="ck_work_handover_different_people"),
    )
    op.create_index("idx_work_handover_to_user_id", "work_handover", ["to_user_id", "done_at"])
    op.create_index("idx_work_handover_from_user_id", "work_handover", ["from_user_id", "done_at"])

    op.execute("ALTER TABLE work_handover ENABLE ROW LEVEL SECURITY;")
    op.execute(
        """
        CREATE POLICY work_handover_select ON work_handover
        FOR SELECT USING (
            to_user_id = cabio_app_uid()
            OR from_user_id = cabio_app_uid()
            OR cabio_app_role_name() = ANY (ARRAY['Admin', 'General Manager'])
        );
        """
    )
    op.execute(
        """
        CREATE POLICY work_handover_insert ON work_handover
        FOR INSERT WITH CHECK (
            cabio_app_role_name() = ANY (ARRAY['Admin', 'General Manager'])
            AND done_by = cabio_app_uid()
        );
        """
    )

    op.execute(
        "CREATE TRIGGER trg_audit_work_handover AFTER INSERT ON work_handover "
        "FOR EACH ROW EXECUTE FUNCTION audit_log_row_change();"
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_audit_work_handover ON work_handover;")
    op.execute("DROP POLICY IF EXISTS work_handover_insert ON work_handover;")
    op.execute("DROP POLICY IF EXISTS work_handover_select ON work_handover;")
    op.execute("ALTER TABLE work_handover DISABLE ROW LEVEL SECURITY;")
    op.drop_index("idx_work_handover_from_user_id", table_name="work_handover")
    op.drop_index("idx_work_handover_to_user_id", table_name="work_handover")
    op.drop_table("work_handover")
