"""activity_type_ref: one table for what each activity type needs

Revision ID: 0070
Revises: 0069
Create Date: 2026-11-30

docs/Activity-Type-Table-Implementation-Plan.md, step 1 (D1-D4, D7, D8;
Basheer, 2026-10-28 and 2026-10-31).

Holds the 13 activity types with today's names, dropdown order and answers
(D2). `activity.activity_type` gains a foreign key to it, so an unknown type
is refused. The CHECK `chk_activity_account_required` (migration 0028), with
its own list of the six types that may omit a hospital, is replaced by a
trigger that reads `needs_account` (D8; a CHECK can't read another table).
The trigger raises the same error class and constraint name as the CHECK did.

The trigger runs on INSERT and UPDATE only: changing a type's `needs_account`
later does not re-check rows already saved (D12 keeps such a change with a
developer).

No row-level security (D7), like `lead_source`; `cabio_app` gets its rights
through the default privileges of migration 0008.

Downgrade restores the CHECK and drops the foreign key, trigger and table. It
fails if a type added after this migration has saved rows without a hospital.
"""

import sqlalchemy as sa
from alembic import op

revision = "0070"
down_revision = "0069"
branch_labels = None
depends_on = None

# code, label, counts_as_contact, needs_next_action, needs_account,
# opportunity_rule, needs_outcome_notes. Listed in the Log Activity dropdown's
# order; sort_order is the position here.
_TYPES = (
    ("VISIT", "Visit", True, True, True, "OPTIONAL", False),
    ("CALL", "Call", True, True, True, "OPTIONAL", False),
    ("EMAIL", "Email", True, True, True, "OPTIONAL", False),
    ("MEETING", "Meeting", True, True, True, "OPTIONAL", False),
    ("NOTE", "Note", False, True, True, "OPTIONAL", False),
    ("MANAGER_NOTE", "Manager Note", False, False, True, "OPTIONAL", False),
    ("CONFERENCE_EXPO", "Conference/Expo", False, False, False, "NOT_OFFERED", True),
    ("OEM_PRODUCT_TRAINING", "OEM/Product Training", False, False, False, "NOT_OFFERED", True),
    ("CERTIFICATION", "Certification", False, False, False, "NOT_OFFERED", True),
    ("SALES_TRAINING", "Sales Training", False, False, False, "NOT_OFFERED", True),
    ("SEMINAR_TRADE_SHOW", "Seminar/Trade Show", False, False, False, "NOT_OFFERED", True),
    ("OTHER_DEVELOPMENT", "Other Development", False, False, False, "NOT_OFFERED", True),
    ("RELATIONSHIP_SUPPORT", "Relationship Support", False, False, True, "REQUIRED", False),
)

# As created by migration 0028, for the downgrade.
_TYPES_WITHOUT_ACCOUNT_BEFORE = (
    "CONFERENCE_EXPO",
    "OEM_PRODUCT_TRAINING",
    "CERTIFICATION",
    "SALES_TRAINING",
    "SEMINAR_TRADE_SHOW",
    "OTHER_DEVELOPMENT",
)


def upgrade() -> None:
    table = op.create_table(
        "activity_type_ref",
        sa.Column("code", sa.String(50), primary_key=True),
        sa.Column("label", sa.String(100), nullable=False),
        sa.Column("sort_order", sa.SmallInteger, nullable=False),
        sa.Column("counts_as_contact", sa.Boolean, nullable=False),
        sa.Column("needs_next_action", sa.Boolean, nullable=False),
        sa.Column("needs_account", sa.Boolean, nullable=False),
        sa.Column("opportunity_rule", sa.String(20), nullable=False),
        sa.Column("needs_outcome_notes", sa.Boolean, nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.CheckConstraint(
            "opportunity_rule IN ('REQUIRED', 'OPTIONAL', 'NOT_OFFERED')",
            name="chk_activity_type_ref_opportunity_rule",
        ),
    )
    op.bulk_insert(
        table,
        [
            {
                "code": code,
                "label": label,
                "sort_order": position,
                "counts_as_contact": contact,
                "needs_next_action": next_action,
                "needs_account": account,
                "opportunity_rule": opportunity,
                "needs_outcome_notes": outcome,
            }
            for position, (code, label, contact, next_action, account, opportunity, outcome) in enumerate(
                _TYPES, start=1
            )
        ],
    )
    op.create_foreign_key(
        "fk_activity_activity_type",
        "activity",
        "activity_type_ref",
        ["activity_type"],
        ["code"],
    )
    op.drop_constraint("chk_activity_account_required", "activity", type_="check")
    op.execute(
        """
        CREATE FUNCTION trg_activity_account_required_fn() RETURNS trigger
        LANGUAGE plpgsql
        SET search_path TO 'public'
        AS $$
        BEGIN
            IF NEW.account_id IS NULL AND EXISTS (
                SELECT 1 FROM activity_type_ref t
                WHERE t.code = NEW.activity_type AND t.needs_account
            ) THEN
                RAISE EXCEPTION 'activity type % needs a hospital (account_id)', NEW.activity_type
                    USING ERRCODE = 'check_violation', CONSTRAINT = 'chk_activity_account_required';
            END IF;
            RETURN NEW;
        END;
        $$;
        """
    )
    op.execute(
        "CREATE TRIGGER trg_activity_account_required BEFORE INSERT OR UPDATE ON activity "
        "FOR EACH ROW EXECUTE FUNCTION trg_activity_account_required_fn();"
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_activity_account_required ON activity;")
    op.execute("DROP FUNCTION IF EXISTS trg_activity_account_required_fn();")
    type_list = ", ".join(f"'{t}'" for t in _TYPES_WITHOUT_ACCOUNT_BEFORE)
    op.create_check_constraint(
        "chk_activity_account_required",
        "activity",
        f"account_id IS NOT NULL OR activity_type IN ({type_list})",
    )
    op.drop_constraint("fk_activity_activity_type", "activity", type_="foreignkey")
    op.drop_table("activity_type_ref")
