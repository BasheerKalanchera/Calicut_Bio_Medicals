"""person_quarter_target_brand: a person's target, one figure per brand

Revision ID: 0073
Revises: 0072
Create Date: 2026-12-16

docs/Brand-Targets-Per-Person-Implementation-Plan.md, Stage 1, step 1
(D1-D11, D26; Basheer, 2026-12-16). A manager sets each person's quarterly
target as one figure per brand, and the person's total is the sum
(`person_quarter_target.target_amount_lakhs` stays and equals that sum, so
nothing that reads the total changes).

  - New table `person_quarter_target_brand`: one row per target and brand,
    amount >= 0, unique per target + brand, deleted with its target (the
    **Remove** button deletes the target). Modelled on
    `target_plan_brand_split` (0053).
  - Access follows the target itself, never a copy of its text (0053's
    copied policy reopened a leak, fixed in 0054): read is "can see the
    parent target" -- the sub-select on `person_quarter_target` runs under
    that table's own read policy; insert/update/delete is the parent's own
    write rule (the person's direct manager, Admin, GM).
  - `updated_at` trigger and audit trigger; the audit one passes the parent
    (`person_quarter_target`, `target_id`) as the line tables of 0059 do.
  - RLS is enabled with policies in this same migration -- UAT's
    rls_auto_enable() event trigger turns RLS on with zero policies the
    moment a table exists (see 0053's docstring).

No backfill (D11): targets set before this have no brand rows and read as
"Not split by brand". Downgrade drops the table with its brand figures.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0073"
down_revision = "0072"
branch_labels = None
depends_on = None

_TABLE = "person_quarter_target_brand"
_ADMIN_GM = "cabio_app_role_name() IN ('Admin', 'General Manager')"
# Same expression as person_quarter_target's insert/update/delete policies
# (0062, 0063), applied to the parent row of this brand figure.
_PARENT_WRITE = (
    "EXISTS (SELECT 1 FROM person_quarter_target p WHERE p.id = target_id AND ("
    "p.user_id IN (SELECT id FROM user_profile WHERE manager_id = cabio_app_uid()) "
    f"OR {_ADMIN_GM}))"
)


def upgrade() -> None:
    op.create_table(
        _TABLE,
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("target_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("brand_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("amount_lakhs", sa.Numeric(15, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.PrimaryKeyConstraint("id", name=f"{_TABLE}_pkey"),
        sa.ForeignKeyConstraint(
            ["target_id"], ["person_quarter_target.id"], name=f"{_TABLE}_target_id_fkey", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["brand_id"], ["brand.id"], name=f"{_TABLE}_brand_id_fkey"),
        sa.ForeignKeyConstraint(["created_by"], ["user_profile.id"], name=f"{_TABLE}_created_by_fkey"),
        sa.ForeignKeyConstraint(["updated_by"], ["user_profile.id"], name=f"{_TABLE}_updated_by_fkey"),
        sa.UniqueConstraint("target_id", "brand_id", name=f"uq_{_TABLE}"),
        sa.CheckConstraint("amount_lakhs >= 0", name=f"ck_{_TABLE}_nonneg"),
    )
    op.create_index(f"ix_{_TABLE}_target_id", _TABLE, ["target_id"])
    op.execute(
        f"CREATE TRIGGER trg_updated_at BEFORE UPDATE ON {_TABLE} FOR EACH ROW EXECUTE FUNCTION update_updated_at();"
    )
    op.execute(
        f"CREATE TRIGGER trg_audit_{_TABLE} AFTER INSERT OR UPDATE OR DELETE ON {_TABLE} "
        "FOR EACH ROW EXECUTE FUNCTION audit_log_row_change('person_quarter_target', 'target_id');"
    )

    op.execute(f"ALTER TABLE {_TABLE} ENABLE ROW LEVEL SECURITY;")
    # Read: whoever can see the parent target (its own read policy applies to the sub-select).
    op.execute(
        f"CREATE POLICY {_TABLE}_read ON {_TABLE} FOR SELECT USING ("
        "EXISTS (SELECT 1 FROM person_quarter_target p WHERE p.id = target_id));"
    )
    op.execute(f"CREATE POLICY {_TABLE}_insert ON {_TABLE} FOR INSERT WITH CHECK ({_PARENT_WRITE});")
    op.execute(
        f"CREATE POLICY {_TABLE}_update ON {_TABLE} FOR UPDATE USING ({_PARENT_WRITE}) WITH CHECK ({_PARENT_WRITE});"
    )
    op.execute(f"CREATE POLICY {_TABLE}_delete ON {_TABLE} FOR DELETE USING ({_PARENT_WRITE});")


def downgrade() -> None:
    for policy in ("delete", "update", "insert", "read"):
        op.execute(f"DROP POLICY IF EXISTS {_TABLE}_{policy} ON {_TABLE};")
    op.execute(f"DROP TRIGGER IF EXISTS trg_audit_{_TABLE} ON {_TABLE};")
    op.drop_table(_TABLE)
