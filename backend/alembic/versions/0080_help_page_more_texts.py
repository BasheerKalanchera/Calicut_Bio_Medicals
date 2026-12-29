"""help_page: load the last 9 help texts and Basheer's two corrections

Revision ID: 0080
Revises: 0079
Create Date: 2026-12-29

docs/In-App-Help-Editor-Implementation-Plan.md, D9b.

The texts (alembic/data/help_pages_more.json, from
docs/User-Manual-And-Help-Catchup-Implementation-Plan.md section 7) are the 9
screens that had no help (D26 there), plus Insights Dashboard and Help Pages
as Basheer corrected them on Dev after 0079. Where 0079 has just run (UAT),
this puts the corrected wording in place of the earlier one. Rows that already
read the same (Dev) are left alone. Running this again would replace screen
edits made since; copy them back from the Audit Log.

Downgrade does nothing: the earlier wording is in the Audit Log.
"""

import json
from pathlib import Path

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0080"
down_revision = "0079"
branch_labels = None
depends_on = None

PAGES = json.loads((Path(__file__).parents[1] / "data" / "help_pages_more.json").read_text(encoding="utf-8"))


def upgrade() -> None:
    help_page = sa.table(
        "help_page",
        sa.column("view_id", sa.String),
        sa.column("title", sa.String),
        sa.column("sections", postgresql.JSONB),
        sa.column("manager_note", sa.Text),
    )
    insert = postgresql.insert(help_page)
    new = insert.excluded
    # Rows that already read the same are left alone, so they get no Audit Log entry.
    upsert = insert.on_conflict_do_update(
        index_elements=["view_id"],
        set_={"title": new.title, "sections": new.sections, "manager_note": new.manager_note},
        where=sa.or_(
            help_page.c.title.is_distinct_from(new.title),
            help_page.c.sections.is_distinct_from(new.sections),
            help_page.c.manager_note.is_distinct_from(new.manager_note),
        ),
    )
    for page in PAGES:
        op.execute(upsert.values(**page))


def downgrade() -> None:
    pass
