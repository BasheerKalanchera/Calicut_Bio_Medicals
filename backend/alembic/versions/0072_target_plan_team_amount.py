"""target_plan: the manager's "My team" amount

Revision ID: 0072
Revises: 0071
Create Date: 2026-12-12

docs/Target-Plan-Fixes-Implementation-Plan.md, step 2 (D2, D4; Basheer,
2026-12-12). A manager's plan gets one optional "My team" amount beside the
hospital list: the manager's promise for their team's total. The plan's total
(`target_amount_lakhs`) becomes the hospitals plus this amount; one brand
split covers the whole figure (D4), so `target_plan_brand_split` is unchanged.

Existing plans have no "My team" amount (NULL), so they read as hospitals
only and nothing changes for them.

No policy or trigger change: the existing `target_plan` policies and the
audit trigger cover the new column (the trigger records every changed
column). Older code ignores it. Downgrade drops the column.
"""

import sqlalchemy as sa
from alembic import op

revision = "0072"
down_revision = "0071"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "target_plan",
        sa.Column("team_amount_lakhs", sa.Numeric(15, 2), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("target_plan", "team_amount_lakhs")
