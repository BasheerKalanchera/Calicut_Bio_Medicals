from pathlib import Path


def test_base_and_mixins_importable():
    from app.db.base import AuditMixin, Base, CreatedAtMixin

    assert Base is not None
    assert Base.metadata is not None
    assert AuditMixin is not None
    assert CreatedAtMixin is not None


def test_model_registry_imports_without_circular_errors():
    import app.db.registry  # noqa: F401
    from app.db.base import Base

    assert Base.metadata is not None


def test_base_repository_importable():
    from app.db.base import BaseRepository

    assert BaseRepository is not None


def test_reference_repository_importable():
    from app.db.base import ReferenceRepository

    assert ReferenceRepository is not None


def test_reference_repository_extends_base():
    from app.db.base import BaseRepository, ReferenceRepository

    assert issubclass(ReferenceRepository, BaseRepository)


def test_alembic_ini_exists_and_parseable():
    from alembic.config import Config

    ini_path = Path(__file__).parent.parent / "alembic.ini"
    assert ini_path.exists(), "alembic.ini not found at project root"
    config = Config(str(ini_path))
    assert config.get_main_option("script_location") == "alembic"


def test_alembic_versions_directory_exists():
    versions_path = Path(__file__).parent.parent / "alembic" / "versions"
    assert versions_path.is_dir(), "alembic/versions/ directory not found"


def test_all_28_tables_registered():
    import app.db.registry  # noqa: F401
    from app.db.base import Base

    # 26, not 25: Milestone 1 added user_zone (0018_add_user_zone_and_rewrite_area_manager_rls.py).
    # 27, not 26: Zone Hierarchy added zone_closure (0019_zone_hierarchy_tree_and_closure.py).
    # 28, not 27: Opportunity-Assignment Notifications added notification (0024_add_notification_table.py).
    # 29, not 28: Manager-Attested Gate Override added gate_override_reason
    # (0027_add_gate_override.py).
    # 30, not 29: Audit Trail added audit_log (0030_add_audit_log.py).
    # 31, not 30: Lead Management added lead (0031_add_lead.py), renamed to
    # marketing_lead (0032_rename_lead_to_marketing_lead.py) -- same table,
    # count unchanged by the rename.
    # 32, not 31: Activity Inline Comments (Phase 1) added activity_comment
    # (0040_add_activity_comment_table.py).
    # 33, not 32: Lead Follow-up Comments added marketing_lead_comment
    # (0047_add_marketing_lead_comment_table.py).
    # 36, not 33: Product Catalog Brand/Category/Model added brand, category,
    # model (0048_brand_category_model_tables.py).
    # 38, not 36: Brand-Level Target Planning added target_plan_brand_split,
    # brand_vendor_target (0053_target_plan_brand_split_and_vendor_target.py).
    # 37, not 38: Hospital-Wise Target Planning added target_plan_account and
    # dropped the never-used coverage_plan, coverage_plan_entry
    # (0055_hospital_wise_target_planning.py).
    # 38, not 37: Target vs Actuals added sbu_target (0060_po_date_and_sbu_target.py).
    # 40, not 38: Annual Target Planning added brand_annual_target,
    # sbu_seasonal_pattern, person_quarter_target and dropped sbu_target
    # (0062_annual_target_planning.py).
    # 41, not 40: Activity Type table added activity_type_ref
    # (0070_activity_type_ref.py). No relationship().
    # 42, not 41: Hand Over Work added work_handover (0071_work_handover.py).
    # 43, not 42: Brand Targets per Person added person_quarter_target_brand
    # (0073_person_quarter_target_brand.py).
    # 44, not 43: In-App Help added help_page (0078_help_page.py). No relationship().
    # 45, not 44: "How do I...?" added help_faq (0081_help_faq.py). No relationship().
    table_count = len(Base.metadata.tables)
    assert table_count == 45, f"Expected 45 tables, found {table_count}"


def test_mapper_configuration_succeeds():
    from sqlalchemy.orm import configure_mappers

    import app.db.registry  # noqa: F401

    configure_mappers()


def test_all_relationships_resolve():
    from sqlalchemy.orm import configure_mappers

    import app.db.registry  # noqa: F401
    from app.db.base import Base

    configure_mappers()
    rel_count = sum(len(m.relationships) for m in Base.registry.mappers)
    # 89, not 88: BR-ACT-05 added Reminder.closing_activity (0013_reminder_closing_activity.py).
    # 93, not 89: Milestone 1 added UserProfile.zones, UserZone.user, UserZone.zone, Zone.user_zones.
    # 95, not 93: Zone Hierarchy added Zone.parent, Zone.children (self-referencing tree,
    # 0019_zone_hierarchy_tree_and_closure.py). ZoneClosure itself has no relationship()s --
    # plain FK columns only, deliberately not ORM-navigable (it's a derived/computed index,
    # not a domain object -- see its own model docstring).
    # 96, not 95: BR-FIN-07 added Opportunity.referred_by (0023_add_referral_credit.py).
    # 97, not 96: Opportunity-Assignment Notifications added Notification.actor
    # (0024_add_notification_table.py).
    # 101, not 97: BR-OP-14 added GateOverrideReason.opportunities,
    # Opportunity.gate_override_approver, Opportunity.gate_override_set_by_user,
    # Opportunity.gate_override_reason (0027_add_gate_override.py).
    # Still 101 after Audit Trail (0030_add_audit_log.py) -- AuditLog has zero
    # relationship()s, plain FK columns only (like ZoneClosure), not a domain
    # object with its own navigable relationships.
    # 102, not 101: Lead Management added MarketingLead.assigned_to_user
    # (0031_add_lead.py, table renamed 0032) -- one-directional only, no
    # back_populates added to UserProfile (see marketing_lead/models.py's
    # own comment on that choice).
    # 103, not 102: Manager Note author display fix (2026-09-08) added
    # Activity.created_by_user -- one-directional only, same reasoning as
    # MarketingLead.assigned_to_user above. No migration (created_by already
    # existed on the activity table via CreatedAtMixin; this only adds an
    # ORM-level relationship() over that existing column).
    # 106, not 103: Activity Inline Comments (Phase 1, 0040_add_activity_
    # comment_table.py) added Activity.comments, ActivityComment.activity,
    # ActivityComment.author.
    # 107, not 106: Target Planning approval workflow (0044_target_plan_
    # approval_and_rls.py) added TargetPlan.approver -- one-directional
    # only (no back_populates on UserProfile), same reasoning as
    # MarketingLead.assigned_to_user above.
    # 108, not 107: Lead Follow-up Comments (0047_add_marketing_lead_comment_
    # table.py) added MarketingLeadComment.author -- one-directional only,
    # same shape as ActivityComment.author.
    # 116, not 108: Product Catalog Brand/Category/Model (0048/0049) added
    # Brand.models, Category.models, Model.brand, Model.category,
    # Model.products, Product.brand, Product.model, Product.category.
    # 120, not 116: Brand-Level Target Planning (0053) added
    # TargetPlan.brand_splits, TargetPlanBrandSplit.target_plan,
    # TargetPlanBrandSplit.brand, BrandVendorTarget.brand -- both new
    # relationships onto Brand are one-directional only, no back_populates
    # added there, same reasoning as MarketingLead.assigned_to_user above.
    # 115, not 120: Hospital-Wise Target Planning (0055) added
    # TargetPlan.accounts, TargetPlanAccount.target_plan,
    # TargetPlanAccount.account (one-directional onto Account) and removed the
    # 8 relationships of the dropped CoveragePlan/CoveragePlanEntry models
    # (CoveragePlan.user/.target_plan/.entries, CoveragePlanEntry.coverage_plan/
    # .account, UserProfile.coverage_plans, TargetPlan.coverage_plans,
    # Account.coverage_plan_entries).
    # 116, not 115: BR-OP-17 added Opportunity.full_payment_confirmed_by_user
    # (0057) -- one-directional onto UserProfile, like gate_override_set_by_user.
    # 117, not 116: Target vs Actuals added SbuTarget.sbu (0060) --
    # one-directional onto SBU.
    # 116, not 117: Annual Target Planning dropped SbuTarget.sbu (0062); its
    # three new tables have no relationships.
    # 117, not 116: Marketing Lead "Converted by / Discarded by" (2026-11-14)
    # added MarketingLead.reviewed_by_user -- one-directional onto UserProfile,
    # like MarketingLead.assigned_to_user; no migration (reviewed_by existed).
    # 120, not 117: Brand Targets per Person (0073) added
    # PersonQuarterTarget.brand_amounts, PersonQuarterTargetBrand.target and
    # PersonQuarterTargetBrand.brand (one-directional onto Brand, as above).
    assert rel_count == 120, f"Expected 120 relationships, found {rel_count}"


def test_reference_models_importable():
    from app.domains.reference.models import (
        SBU,
        HoldReason,
        LeadSource,
        LossReason,
        OpportunityStage,
        OpportunityStatus,
        ProjectStatus,
        Role,
        Zone,
    )

    assert all(
        [Role, SBU, Zone, LeadSource, OpportunityStage, OpportunityStatus, ProjectStatus, LossReason, HoldReason]
    )


def test_organization_models_importable():
    from app.domains.organization.models import UserProfile

    assert UserProfile.__tablename__ == "user_profile"


def test_opportunity_models_importable():
    from app.domains.opportunity.models import Opportunity, OpportunityItem, OpportunityStakeholder, Split

    assert Opportunity.__tablename__ == "opportunity"
    assert OpportunityStakeholder.__tablename__ == "opportunity_stakeholder"
    assert Split.__tablename__ == "split"
    assert OpportunityItem.__tablename__ == "opportunity_item"


def test_activity_uses_created_at_mixin():
    from app.db.base import CreatedAtMixin
    from app.domains.activity.models import Activity

    assert issubclass(Activity, CreatedAtMixin)
    assert hasattr(Activity, "created_at")
    assert hasattr(Activity, "created_by")
    assert not hasattr(Activity, "updated_at")


def test_document_has_no_audit_mixin():
    from app.db.base import AuditMixin
    from app.domains.document.models import Document

    assert not issubclass(Document, AuditMixin)
    assert hasattr(Document, "uploaded_at")
    assert hasattr(Document, "uploaded_by_user_id")
