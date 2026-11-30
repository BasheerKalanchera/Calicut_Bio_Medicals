"""The activity types as migration 0070 seeds them, for tests with no database."""

import importlib.util
from pathlib import Path

import app.db.registry  # noqa: F401  (every model, so ActivityTypeRef can be built)
from app.domains.reference.models import ActivityTypeRef

_MIGRATION = Path(__file__).resolve().parents[1] / "alembic" / "versions" / "0070_activity_type_ref.py"


def activity_types() -> dict[str, ActivityTypeRef]:
    """A fresh row per type, keyed by code, in dropdown order."""
    spec = importlib.util.spec_from_file_location("migration_0070", _MIGRATION)
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)
    return {
        code: ActivityTypeRef(
            code=code,
            label=label,
            sort_order=position,
            counts_as_contact=contact,
            needs_next_action=next_action,
            needs_account=account,
            opportunity_rule=opportunity,
            needs_outcome_notes=outcome,
            is_active=True,
        )
        for position, (code, label, contact, next_action, account, opportunity, outcome) in enumerate(
            migration._TYPES, start=1
        )
    }
