"""target_plan_brand_split: how much of each brand's figure is "My Team"

Revision ID: 0074
Revises: 0073
Create Date: 2026-12-16

docs/Brand-Targets-Per-Person-Implementation-Plan.md, Stage 2 (D12, D23;
Basheer, 2026-12-15 and 16). A manager's plan has two brand splits, "Own
Plan" and "My Team". `split_amount_lakhs` stays the whole plan's figure for
the brand, so everything that reads it today is unchanged; this column says
how much of it is "My Team". "Own Plan" is the difference.

NULL = no "My Team" figure saved: a plan without a "My team" amount, or one
sent before this. Existing rows are not touched.

No policy or trigger change: the existing `target_plan_brand_split` policies
and the audit trigger cover the new column. Older code ignores it. Downgrade
drops the column, and its check with it.
"""

import sqlalchemy as sa
from alembic import op

revision = "0074"
down_revision = "0073"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "target_plan_brand_split",
        sa.Column("team_split_amount_lakhs", sa.Numeric(15, 2), nullable=True),
    )
    op.create_check_constraint(
        "ck_target_plan_brand_split_team_range",
        "target_plan_brand_split",
        "team_split_amount_lakhs >= 0 AND team_split_amount_lakhs <= split_amount_lakhs",
    )


def downgrade() -> None:
    op.drop_column("target_plan_brand_split", "team_split_amount_lakhs")
