"""help_faq: each help question becomes its own row

Revision ID: 0081
Revises: 0080
Create Date: 2027-01-01

docs/How-Do-I-Page-Implementation-Plan.md, step 2 and section 6.

  - New table `help_faq`, one row per question.
  - `help_page` gains `purpose` ("What this page/screen is for") and
    `question_order`.
  - Every question is copied from the live `help_page.sections`, unchanged and
    tagged to its own screen. `sections` is left as it is until the Dev E2E
    passes.
  - The audit trigger on `help_faq` is created after the copy. `help_page`'s is
    already on, so the copy shows in the Audit Log as direct database access.
  - RLS is enabled with policies here: who sees a question (D8), hidden ones
    (D14) and the Marketing User limit. No delete policy. Table rights for
    `cabio_app` come from the default privileges of 0008.

Downgrade drops the new table and columns, with any question edited since.
"""

import json
import uuid

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0081"
down_revision = "0080"
branch_labels = None
depends_on = None

_ADMIN_GM = "cabio_app_role_name() IN ('Admin', 'General Manager')"
# The help of screens only Admin and General Manager can open (D16 of the help
# editor plan). A copy, so a later change to the service doesn't change history.
_ADMIN_ONLY_VIEW_IDS = {
    "catalogAdmin",
    "users",
    "popup_whyThisChangeProducts",
    "territories",
    "auditLog",
    "rateCustomers",
    "brandTargetTracking",
    "helpPages",
    "marginReport",
}


def purpose_heading(view_id: str) -> str:
    """The app now writes this heading itself, so only an exact match at the top
    is taken as the purpose text; anything else stays a question."""
    return f"What this {'screen' if view_id.startswith('popup_') else 'page'} is for"


def split_sections(view_id: str, sections: list[dict]) -> tuple[str | None, list[dict]]:
    if sections and sections[0]["heading"] == purpose_heading(view_id):
        return sections[0]["body"], sections[1:]
    return None, list(sections)


def upgrade() -> None:
    faq = op.create_table(
        "help_faq",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("question", sa.String(100), nullable=False),
        sa.Column("answer", sa.Text(), nullable=False),
        sa.Column("audience", sa.String(20), nullable=False),
        sa.Column("is_common_task", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("screens", postgresql.JSONB(), nullable=False),
        sa.Column("is_hidden", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.PrimaryKeyConstraint("id", name="help_faq_pkey"),
        sa.CheckConstraint("audience IN ('EVERYONE', 'MANAGERS', 'ADMIN_GM')", name="ck_help_faq_audience"),
        sa.CheckConstraint("is_common_task OR jsonb_array_length(screens) > 0", name="ck_help_faq_placed"),
        sa.ForeignKeyConstraint(["created_by"], ["user_profile.id"], name="help_faq_created_by_fkey"),
        sa.ForeignKeyConstraint(["updated_by"], ["user_profile.id"], name="help_faq_updated_by_fkey"),
    )
    op.add_column("help_page", sa.Column("purpose", sa.Text(), nullable=True))
    op.add_column(
        "help_page",
        sa.Column("question_order", postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
    )
    op.alter_column("help_page", "sections", server_default=sa.text("'[]'::jsonb"))

    bind = op.get_bind()
    pages = bind.execute(sa.text("SELECT view_id, sections FROM help_page ORDER BY view_id")).all()
    for view_id, sections in pages:
        purpose, questions = split_sections(view_id, sections)
        rows = [
            {
                "id": uuid.uuid4(),
                "question": s["heading"],
                "answer": s["body"],
                "audience": "ADMIN_GM" if view_id in _ADMIN_ONLY_VIEW_IDS else "EVERYONE",
                "screens": [view_id],
            }
            for s in questions
        ]
        if rows:
            op.bulk_insert(faq, rows)
        bind.execute(
            sa.text(
                "UPDATE help_page SET purpose = :purpose, question_order = CAST(:ids AS jsonb) "
                "WHERE view_id = :view_id"
            ),
            {"purpose": purpose, "ids": json.dumps([str(r["id"]) for r in rows]), "view_id": view_id},
        )

    op.execute(
        "CREATE TRIGGER trg_updated_at BEFORE UPDATE ON help_faq FOR EACH ROW EXECUTE FUNCTION update_updated_at();"
    )
    op.execute(
        "CREATE TRIGGER trg_audit_help_faq AFTER INSERT OR UPDATE OR DELETE ON help_faq "
        "FOR EACH ROW EXECUTE FUNCTION audit_log_row_change();"
    )
    op.execute("ALTER TABLE help_faq ENABLE ROW LEVEL SECURITY;")
    op.execute(
        f"""
        CREATE POLICY help_faq_read ON help_faq FOR SELECT USING (
            {_ADMIN_GM}
            OR (
                NOT is_hidden
                AND (
                    audience = 'EVERYONE'
                    OR (audience = 'MANAGERS' AND cabio_app_role_name() IN ('Area Manager', 'SBU Manager'))
                )
                AND (
                    cabio_app_role_name() IS DISTINCT FROM 'Marketing User'
                    OR screens ?| array['marketingLeads', 'trainingVideos']
                )
            )
        );
        """
    )
    op.execute(f"CREATE POLICY help_faq_insert ON help_faq FOR INSERT WITH CHECK ({_ADMIN_GM});")
    op.execute(f"CREATE POLICY help_faq_update ON help_faq FOR UPDATE USING ({_ADMIN_GM}) WITH CHECK ({_ADMIN_GM});")


def downgrade() -> None:
    op.drop_table("help_faq")
    op.alter_column("help_page", "sections", server_default=None)
    op.drop_column("help_page", "question_order")
    op.drop_column("help_page", "purpose")
