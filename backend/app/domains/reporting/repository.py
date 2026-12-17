import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Row, String, case, cast, func, or_, select, text
from sqlalchemy.orm import Session

from app.domains.account.models import Account
from app.domains.activity.models import Activity, Reminder
from app.domains.activity.repository import _REMINDER_ORDER, _reminder_display_options
from app.domains.asset.models import InstalledAsset
from app.domains.audit.models import AuditLog
from app.domains.opportunity.models import Opportunity, OpportunityItem
from app.domains.opportunity.validators import COMPETITOR_WON
from app.domains.organization.models import UserProfile, UserZone
from app.domains.organization.repository import TEAM_SCOPE_BUILDERS, UNRESTRICTED_ROLES
from app.domains.planning.models import TargetPlan, TargetPlanAccount
from app.domains.product.models import Product
from app.domains.reference.models import (
    SBU,
    ActivityTypeRef,
    Brand,
    HoldReason,
    LossReason,
    OpportunityStage,
    OpportunityStatus,
    Zone,
    ZoneClosure,
)
from app.domains.reference.repository import ZoneRepository

# Net line value: BR-FIN-03 nets BUYBACK lines against PRODUCT lines --
# extended_value_lakhs itself always stores a plain positive amount, the
# netting is applied wherever a total is computed (mirrors
# utils/opportunityItems.ts's netExtendedValue on the frontend).
_NET_VALUE = case(
    (OpportunityItem.line_type == "BUYBACK", -OpportunityItem.extended_value_lakhs),
    else_=OpportunityItem.extended_value_lakhs,
)

_GROUP_BY_COLUMNS = {
    # Cast to String -- PipelineSummaryRow.group_id is now `str` (widened to
    # fit the "product" breakdown's non-UUID Trade-Ins/Returns bucket below),
    # so every branch must hand back a plain string, not a raw UUID.
    "stage": (cast(OpportunityStage.id, String), OpportunityStage.stage_name),
    "rep": (cast(UserProfile.id, String), UserProfile.display_name),
    "sbu": (cast(SBU.id, String), SBU.name),
    "zone": (cast(Zone.id, String), Zone.name),
}

# Buyback lines carry no product_id (schema validator requires a description
# instead), so a plain join to Product would drop them from a by-product
# breakdown entirely -- silently understating how much value that view
# nets out, and overstating totals if this breakdown's rows are ever summed
# and compared against another breakdown's total. Bucketed here instead,
# same "no natural id" idea as product_performance's brand grouping (which
# coalesces to "UNSPECIFIED"), so the by-product rows add back up to the
# same total every other breakdown already produces.
_TRADE_IN_GROUP_ID = "trade-in"
_TRADE_IN_GROUP_NAME = "Trade-Ins / Returns"

# An Active deal with no line items at all (nothing entered yet) still
# counts in the Pipeline Report -- 1 deal, 0 value (Basheer, 2026-09-27).
# pipeline_summary outer-joins OpportunityItem for this, so on the line-level
# breakdowns such a deal arrives with no item row and gets its own bucket.
# Checked on the item id, not product_id: a Buyback line also has a NULL
# product_id and must stay in the Trade-Ins bucket.
_NO_ITEMS_GROUP_ID = "no-products"
_NO_ITEMS_GROUP_NAME = "No products yet"

# Line-level breakdowns: a deal can carry more than one product/brand, so
# these group per OpportunityItem, not per deal. Brand is one hop further
# than Product (Product.brand_id) and gets the same Trade-Ins bucket.
def _line_group(id_col, name_col):
    no_items = OpportunityItem.id.is_(None)
    return (
        case((no_items, _NO_ITEMS_GROUP_ID), else_=func.coalesce(cast(id_col, String), _TRADE_IN_GROUP_ID)),
        case((no_items, _NO_ITEMS_GROUP_NAME), else_=func.coalesce(name_col, _TRADE_IN_GROUP_NAME)),
    )


_LINE_GROUP_COLUMNS = {
    "product": _line_group(Product.id, Product.name),
    "brand": _line_group(Brand.id, Brand.name),
}


# BR-OP-20: only the types with counts_as_contact count as someone having
# visited -- a Note written for a stage change (BR-OP-22) or a Sales
# Development activity must not reset the "Not visited" clock (Basheer,
# 2026-10-12). Not filtered on is_active: a switched-off type's past
# activities still count.
_CONTACT_TYPE_CODES = select(ActivityTypeRef.code).where(ActivityTypeRef.counts_as_contact)

# BR-OP-15: mirrors opportunity/schemas.py's _HIGH_PRIORITY_STAGE_THRESHOLD --
# a separate local constant per that module's own convention.
_HIGH_PRIORITY_STAGE_THRESHOLD = 30


def _days_since_last_contact(owner_id: uuid.UUID | None = None):
    """(last_contact_date, days_since) for BR-OP-20, shared by the Stagnant
    Deals report and My Work so the two never disagree (D6c/D23 of
    docs/Weekly-Follow-up-Daily-Hub-Implementation-Plan.md). Callers
    outer-join the returned subquery on Opportunity.id. `owner_id` narrows
    the scan to that person's Opportunities (My Work shows one person)."""
    last_contact_subq = (
        select(Activity.opportunity_id, func.max(Activity.activity_date).label("last_activity_date"))
        .where(Activity.opportunity_id.is_not(None))
        .where(Activity.activity_type.in_(_CONTACT_TYPE_CODES))
        .group_by(Activity.opportunity_id)
    )
    if owner_id is not None:
        last_contact_subq = last_contact_subq.where(
            Activity.opportunity_id.in_(select(Opportunity.id).where(Opportunity.owner_id == owner_id))
        )
    if owner_id is not None:
        # My Work: force Postgres to work this out once per request. As a plain
        # subquery it ran once per Opportunity (560-1,590 ms on UAT against
        # 145-200 ms this way, same rows -- Progress-Archive 10 Nov).
        last_contact_subq = last_contact_subq.cte("last_contact").prefix_with("MATERIALIZED")
    else:
        last_contact_subq = last_contact_subq.subquery()
    # No contact logged yet -- created_at is the only signal of "since when
    # has nobody touched this" (BR-OP-20 "No activity yet").
    last_contact_date = func.coalesce(last_contact_subq.c.last_activity_date, Opportunity.created_at)
    # Never below 0: a visit logged with a future date must not show "-3 days".
    days_since = func.greatest(0, func.extract("day", func.now() - last_contact_date))
    return last_contact_subq, last_contact_date, days_since


def _group_columns(group_by: str):
    return _LINE_GROUP_COLUMNS.get(group_by) or _GROUP_BY_COLUMNS[group_by]


def _outerjoin_line_dimension(stmt, group_by: str):
    # Outer joins -- a Buyback line's product_id is NULL, and it must still
    # appear (bucketed under _TRADE_IN_GROUP_NAME) rather than being dropped,
    # so the line-level rows reconcile to the same total as every other
    # breakdown.
    if group_by in _LINE_GROUP_COLUMNS:
        stmt = stmt.outerjoin(Product, OpportunityItem.product_id == Product.id)
    if group_by == "brand":
        stmt = stmt.outerjoin(Brand, Product.brand_id == Brand.id)
    return stmt


class ReportingRepository:
    def __init__(self, db: Session):
        self.db = db

    def _apply_owner_scope(self, stmt, current_user: UserProfile, user_id: uuid.UUID | None):
        # Same shape as ActivityRepository._apply_daily_report_scope, applied
        # to whoever owns the opportunity / logged the activity / is assigned
        # the reminder -- every query in this repository joins UserProfile in
        # for exactly this reason before calling this helper.
        role_name = current_user.role.role_name
        if role_name not in UNRESTRICTED_ROLES:
            scope_builder = TEAM_SCOPE_BUILDERS.get(role_name)
            self_row = UserProfile.id == current_user.id
            visible = or_(scope_builder(current_user), self_row) if scope_builder else self_row
            stmt = stmt.where(visible)
        if user_id is not None:
            stmt = stmt.where(UserProfile.id == user_id)
        return stmt

    def zone_tree(self) -> list[Row]:
        # Every zone (reference data, not RLS-scoped) -- the service rolls
        # each zone's exact-match figures up into its ancestors.
        return list(self.db.execute(select(Zone.id, Zone.name, Zone.parent_zone_id)).all())

    def pipeline_summary(
        self,
        current_user: UserProfile,
        group_by: str,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> list[Row]:
        group_id_col, group_name_col = _group_columns(group_by)
        # BR-OP-07: only Active deals count as pipeline -- On Hold, Stalled,
        # Won and Lost are all excluded (Basheer, 2026-09-26; previously
        # every non-terminal status, i.e. On Hold was counted too).
        # total_value_lakhs and unweighted_forecast_lakhs are therefore the
        # same figure; both kept so the response shape doesn't change.
        is_active = OpportunityStatus.status_code == "ACTIVE"

        stmt = (
            select(
                group_id_col.label("group_id"),
                group_name_col.label("group_name"),
                func.count(func.distinct(Opportunity.id)).label("opportunity_count"),
                func.coalesce(func.sum(_NET_VALUE), 0).label("total_value_lakhs"),
                func.coalesce(func.sum(_NET_VALUE), 0).label("unweighted_forecast_lakhs"),
                func.coalesce(func.sum(_NET_VALUE * Opportunity.win_probability / 100), 0).label(
                    "weighted_forecast_lakhs"
                ),
            )
            .select_from(Opportunity)
            # Outer join: a deal with no line items still counts (1 deal,
            # 0 value) -- see _NO_ITEMS_GROUP_ID.
            .outerjoin(OpportunityItem, OpportunityItem.opportunity_id == Opportunity.id)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(OpportunityStage, Opportunity.stage_id == OpportunityStage.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .join(SBU, Opportunity.sbu_id == SBU.id)
            .join(Account, Opportunity.account_id == Account.id)
            .join(Zone, Account.zone_id == Zone.id)
            .where(is_active)
        )
        stmt = _outerjoin_line_dimension(stmt, group_by)
        stmt = stmt.group_by(group_id_col, group_name_col)
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(Opportunity.sbu_id == sbu_id)
        if zone_id is not None:
            stmt = stmt.where(Account.zone_id == zone_id)
        stmt = stmt.order_by(group_name_col)
        return list(self.db.execute(stmt).all())

    def sales_headline(
        self,
        current_user: UserProfile,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
        period_start: datetime | None = None,
        period_end: datetime | None = None,
    ) -> Row:
        is_won = OpportunityStatus.status_code == "WON"
        is_lost = OpportunityStatus.status_code == "LOST"

        stmt = (
            select(
                func.coalesce(func.sum(case((is_won, _NET_VALUE), else_=0)), 0).label("revenue_lakhs"),
                func.count(func.distinct(case((is_won, Opportunity.id)))).label("won_count"),
                func.count(func.distinct(case((is_lost, Opportunity.id)))).label("lost_count"),
            )
            .select_from(Opportunity)
            .join(OpportunityItem, OpportunityItem.opportunity_id == Opportunity.id)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .join(Account, Opportunity.account_id == Account.id)
            .where(or_(is_won, is_lost))
        )
        # closed_at is only ever set once a deal reaches Won/Lost (see
        # OpportunityService), so filtering on it here is safe and accurate --
        # a deal touched by neither branch never reaches this WHERE at all.
        if period_start is not None:
            stmt = stmt.where(Opportunity.closed_at >= period_start)
        if period_end is not None:
            stmt = stmt.where(Opportunity.closed_at < period_end)
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(Opportunity.sbu_id == sbu_id)
        if zone_id is not None:
            stmt = stmt.where(Account.zone_id == zone_id)
        return self.db.execute(stmt).one()

    def sales_summary(
        self,
        current_user: UserProfile,
        group_by: str,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
        period_start: datetime | None = None,
        period_end: datetime | None = None,
    ) -> list[Row]:
        group_id_col, group_name_col = _group_columns(group_by)
        is_won = OpportunityStatus.status_code == "WON"

        stmt = (
            select(
                group_id_col.label("group_id"),
                group_name_col.label("group_name"),
                func.coalesce(func.sum(case((is_won, _NET_VALUE), else_=0)), 0).label("revenue_lakhs"),
                func.count(func.distinct(case((is_won, Opportunity.id)))).label("won_count"),
            )
            .select_from(Opportunity)
            .join(OpportunityItem, OpportunityItem.opportunity_id == Opportunity.id)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .join(SBU, Opportunity.sbu_id == SBU.id)
            .join(Account, Opportunity.account_id == Account.id)
            .join(Zone, Account.zone_id == Zone.id)
            .where(is_won)
        )
        # A Buyback line on a Won deal still needs somewhere to go so this
        # breakdown's rows reconcile to sales_headline's total revenue.
        stmt = _outerjoin_line_dimension(stmt, group_by)
        if period_start is not None:
            stmt = stmt.where(Opportunity.closed_at >= period_start)
        if period_end is not None:
            stmt = stmt.where(Opportunity.closed_at < period_end)
        stmt = stmt.group_by(group_id_col, group_name_col)
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(Opportunity.sbu_id == sbu_id)
        if zone_id is not None:
            stmt = stmt.where(Account.zone_id == zone_id)
        stmt = stmt.order_by(group_name_col)
        return list(self.db.execute(stmt).all())

    def _won_lines(
        self,
        stmt,
        current_user: UserProfile,
        line_type: str,
        *,
        sbu_id: uuid.UUID | None,
        zone_id: uuid.UUID | None,
        user_id: uuid.UUID | None,
        period_start: datetime | None,
        period_end: datetime | None,
    ):
        """Margin Report plan D2: the lines of one type on Won Opportunities
        closed in the period, under the Sales Report's own filters -- shared
        by the three margin queries so their figures cover the same lines."""
        stmt = (
            stmt.select_from(Opportunity)
            .join(OpportunityItem, OpportunityItem.opportunity_id == Opportunity.id)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .join(SBU, Opportunity.sbu_id == SBU.id)
            .join(Account, Opportunity.account_id == Account.id)
            .join(Zone, Account.zone_id == Zone.id)
            .where(OpportunityStatus.status_code == "WON", OpportunityItem.line_type == line_type)
        )
        if period_start is not None:
            stmt = stmt.where(Opportunity.closed_at >= period_start)
        if period_end is not None:
            stmt = stmt.where(Opportunity.closed_at < period_end)
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(Opportunity.sbu_id == sbu_id)
        if zone_id is not None:
            stmt = stmt.where(Account.zone_id == zone_id)
        return stmt

    def margin_summary(
        self,
        current_user: UserProfile,
        group_by: str,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
        period_start: datetime | None = None,
        period_end: datetime | None = None,
    ) -> list[Row]:
        """One row per group over the PRODUCT lines that have a saved cost.
        Cost is the one saved on the line (D4), never today's catalog cost; a
        line without one is in no figure here -- margin_missing_cost lists it
        (D20)."""
        group_id_col, group_name_col = _group_columns(group_by)
        cost = OpportunityItem.cost_at_won_lakhs
        sold_for = OpportunityItem.extended_value_lakhs
        stmt = select(
            group_id_col.label("group_id"),
            group_name_col.label("group_name"),
            func.count(OpportunityItem.id).label("line_count"),
            func.sum(OpportunityItem.quantity).label("quantity"),
            func.sum(sold_for).label("sold_for_lakhs"),
            func.sum(OpportunityItem.quantity * cost).label("cost_lakhs"),
            func.count(case((OpportunityItem.cost_filled_in_later, 1))).label("filled_later_line_count"),
        )
        stmt = self._won_lines(
            stmt, current_user, "PRODUCT", sbu_id=sbu_id, zone_id=zone_id, user_id=user_id,
            period_start=period_start, period_end=period_end,
        )
        stmt = _outerjoin_line_dimension(stmt, group_by).where(cost.is_not(None))
        stmt = stmt.group_by(group_id_col, group_name_col).order_by(group_name_col)
        return list(self.db.execute(stmt).all())

    def margin_missing_cost(
        self,
        current_user: UserProfile,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
        period_start: datetime | None = None,
        period_end: datetime | None = None,
    ) -> list[Row]:
        """D15: the products sold without a saved cost."""
        stmt = select(
            Product.id.label("product_id"),
            Product.name.label("product_name"),
            func.count(func.distinct(Opportunity.id)).label("sale_count"),
            func.sum(OpportunityItem.extended_value_lakhs).label("sold_for_lakhs"),
        )
        stmt = self._won_lines(
            stmt, current_user, "PRODUCT", sbu_id=sbu_id, zone_id=zone_id, user_id=user_id,
            period_start=period_start, period_end=period_end,
        )
        stmt = (
            stmt.join(Product, OpportunityItem.product_id == Product.id)
            .where(OpportunityItem.cost_at_won_lakhs.is_(None))
            .group_by(Product.id, Product.name)
            .order_by(Product.name)
        )
        return list(self.db.execute(stmt).all())

    def margin_trade_in_total(
        self,
        current_user: UserProfile,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
        period_start: datetime | None = None,
        period_end: datetime | None = None,
    ) -> Decimal:
        """D6: trade-ins stay out of the margin; one total, as a plain
        positive amount."""
        stmt = select(func.coalesce(func.sum(OpportunityItem.extended_value_lakhs), 0))
        stmt = self._won_lines(
            stmt, current_user, "BUYBACK", sbu_id=sbu_id, zone_id=zone_id, user_id=user_id,
            period_start=period_start, period_end=period_end,
        )
        return self.db.execute(stmt).scalar_one()

    def stagnant_opportunities(
        self,
        current_user: UserProfile,
        *,
        threshold_days: int = 180,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> list[Row]:
        last_activity_subq, last_activity_date, days_stagnant = _days_since_last_contact()

        stmt = (
            select(
                Opportunity.id.label("opportunity_id"),
                Opportunity.name.label("opportunity_name"),
                Account.name.label("account_name"),
                UserProfile.display_name.label("owner_name"),
                OpportunityStage.stage_name.label("stage_name"),
                last_activity_date.label("last_activity_date"),
                days_stagnant.label("days_stagnant"),
            )
            .select_from(Opportunity)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(OpportunityStage, Opportunity.stage_id == OpportunityStage.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .join(Account, Opportunity.account_id == Account.id)
            .outerjoin(last_activity_subq, last_activity_subq.c.opportunity_id == Opportunity.id)
            # BR-OP-20: Active only -- On Hold and Stalled aren't listed (D6c).
            .where(OpportunityStatus.status_code == "ACTIVE")
            .where(days_stagnant >= threshold_days)
        )
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(Opportunity.sbu_id == sbu_id)
        if zone_id is not None:
            stmt = stmt.where(Account.zone_id == zone_id)
        stmt = stmt.order_by(days_stagnant.desc())
        return list(self.db.execute(stmt).all())

    def activity_levels(
        self,
        current_user: UserProfile,
        start: datetime,
        end: datetime,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> list[Row]:
        # No activity_type allow-list -- Sales Development Activities
        # (training/conference/etc.) are ordinary rows in this same table and
        # should count same as any other logged activity, per the plan.
        # The one exclusion is MANAGER_NOTE: since migration 0067 it is visible
        # only to the rep and their managers, so counting it would make a rep's
        # number differ by who is viewing the report
        # (docs/Manager-Note-Privacy-Implementation-Plan.md).
        stmt = (
            select(
                UserProfile.id.label("user_id"),
                UserProfile.display_name.label("display_name"),
                func.count(Activity.id).label("activity_count"),
            )
            .select_from(Activity)
            .join(UserProfile, Activity.user_id == UserProfile.id)
            .where(Activity.activity_date >= start, Activity.activity_date < end)
            .where(Activity.activity_type != "MANAGER_NOTE")
            .group_by(UserProfile.id, UserProfile.display_name)
        )
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(UserProfile.sbu_id == sbu_id)
        if zone_id is not None:
            # Person-based, not deal-based -- a rep's real zone membership is
            # multi-valued via user_zone (post-Zone-Hierarchy), not the
            # single legacy zone_id column, so filter the same way
            # TEAM_SCOPE_BUILDERS itself determines zone membership.
            stmt = stmt.where(UserProfile.id.in_(select(UserZone.user_id).where(UserZone.zone_id == zone_id)))
        stmt = stmt.order_by(func.count(Activity.id).desc())
        return list(self.db.execute(stmt).all())

    def overdue_actions(
        self,
        current_user: UserProfile,
        end_of_today: datetime,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> list[Row]:
        stmt = (
            select(
                UserProfile.id.label("user_id"),
                UserProfile.display_name.label("display_name"),
                UserProfile.is_active.label("is_active"),
                func.count(Reminder.id).label("overdue_count"),
            )
            .select_from(Reminder)
            .join(UserProfile, Reminder.assigned_to_user_id == UserProfile.id)
            .where(Reminder.is_completed == False, Reminder.due_date <= end_of_today)  # noqa: E712
            .group_by(UserProfile.id, UserProfile.display_name, UserProfile.is_active)
        )
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(UserProfile.sbu_id == sbu_id)
        if zone_id is not None:
            stmt = stmt.where(UserProfile.id.in_(select(UserZone.user_id).where(UserZone.zone_id == zone_id)))
        stmt = stmt.order_by(func.count(Reminder.id).desc())
        return list(self.db.execute(stmt).all())

    def past_closing_by_owner(
        self,
        current_user: UserProfile,
        today: date,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> list[Row]:
        """Overdue tab (D5, D11): per owner, how many ACTIVE Opportunities
        they own have an expected closing date before `today`, and their net
        value. Same rule as My Work's "Closing date passed" (owner only), so
        the two numbers match."""
        value_subq = (
            select(OpportunityItem.opportunity_id, func.sum(_NET_VALUE).label("value_lakhs"))
            .group_by(OpportunityItem.opportunity_id)
            .subquery()
        )
        stmt = (
            select(
                UserProfile.id.label("user_id"),
                UserProfile.display_name.label("display_name"),
                UserProfile.is_active.label("is_active"),
                func.count(Opportunity.id).label("past_closing_count"),
                # No line items yet counts at 0 value (as My Work).
                func.coalesce(func.sum(value_subq.c.value_lakhs), 0).label("past_closing_value_lakhs"),
            )
            .select_from(Opportunity)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .outerjoin(value_subq, value_subq.c.opportunity_id == Opportunity.id)
            .where(OpportunityStatus.status_code == "ACTIVE", Opportunity.expected_closure_date < today)
            .group_by(UserProfile.id, UserProfile.display_name, UserProfile.is_active)
        )
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(UserProfile.sbu_id == sbu_id)
        if zone_id is not None:
            stmt = stmt.where(UserProfile.id.in_(select(UserZone.user_id).where(UserZone.zone_id == zone_id)))
        return list(self.db.execute(stmt).all())

    def weekly_followup_opportunities(self, current_user: UserProfile, user_id: uuid.UUID) -> list[Row]:
        """My Work: every ACTIVE or ON_HOLD Opportunity `user_id` owns (D16/D22
        -- owner only, no split partners), with what the service needs to sort
        each into its lists (only "All" takes the On Hold ones). Empty when
        `user_id` is outside the viewer's team."""
        value_subq = (
            select(OpportunityItem.opportunity_id, func.sum(_NET_VALUE).label("value_lakhs"))
            .where(OpportunityItem.opportunity_id.in_(select(Opportunity.id).where(Opportunity.owner_id == user_id)))
            .group_by(OpportunityItem.opportunity_id)
            .subquery()
        )
        last_contact_subq, last_contact_date, days_since = _days_since_last_contact(user_id)
        is_high_priority = or_(
            OpportunityStage.display_order > _HIGH_PRIORITY_STAGE_THRESHOLD,
            Opportunity.high_priority_manual,
        )
        stmt = (
            select(
                Opportunity.id.label("opportunity_id"),
                Opportunity.name.label("opportunity_name"),
                Account.id.label("account_id"),
                Account.name.label("account_name"),
                UserProfile.id.label("owner_id"),
                UserProfile.display_name.label("owner_name"),
                OpportunityStage.stage_name.label("stage_name"),
                Opportunity.win_probability.label("win_probability"),
                # No line items yet still lists it, at 0 value (as the Pipeline Report).
                func.coalesce(value_subq.c.value_lakhs, 0).label("value_lakhs"),
                is_high_priority.label("is_high_priority"),
                Opportunity.expected_closure_date.label("expected_closure_date"),
                last_contact_date.label("last_contact_date"),
                days_since.label("days_since_contact"),
                OpportunityStatus.status_code.label("status_code"),
            )
            .select_from(Opportunity)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(OpportunityStage, Opportunity.stage_id == OpportunityStage.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .join(Account, Opportunity.account_id == Account.id)
            .outerjoin(value_subq, value_subq.c.opportunity_id == Opportunity.id)
            .outerjoin(last_contact_subq, last_contact_subq.c.opportunity_id == Opportunity.id)
            .where(OpportunityStatus.status_code.in_(("ACTIVE", "ON_HOLD")))
        )
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        return list(self.db.execute(stmt).all())

    def weekly_followup_next_actions(self, current_user: UserProfile, user_id: uuid.UUID) -> list[Reminder]:
        """My Work: every open next action assigned to `user_id`, in the Next
        Actions screen's order. Loaded the same way as that screen's list, so
        each row is a full ReminderResponse the close form can take as-is
        (D26)."""
        stmt = (
            select(Reminder)
            .options(*_reminder_display_options(include_completed=False))
            .join(UserProfile, Reminder.assigned_to_user_id == UserProfile.id)
            .where(Reminder.is_completed == False)  # noqa: E712
        )
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        stmt = stmt.order_by(*_REMINDER_ORDER)
        return list(self.db.scalars(stmt).unique().all())

    def weekly_followup_planned_customers(
        self, current_user: UserProfile, user_id: uuid.UUID, planning_period: str
    ) -> list[Row]:
        """My Work "My hospitals this quarter" (step 5): each hospital on
        `user_id`'s APPROVED plan for `planning_period`, with that person's own
        latest visit/call/meeting/email there (D27, D28) and the earliest open
        next action assigned to them there (D29). Activities logged on one of
        the hospital's Opportunities count too: every such activity carries
        the hospital's account_id (trg_activity_account_required). A person on
        two plans in one quarter (one per SBU) can list a hospital twice; the
        service folds those. Empty when `user_id` is outside the viewer's team."""
        last_visit_subq = (
            select(Activity.account_id, func.max(Activity.activity_date).label("last_visit_date"))
            .where(Activity.user_id == user_id)
            .where(Activity.account_id.is_not(None))
            .where(Activity.activity_type.in_(_CONTACT_TYPE_CODES))
            .group_by(Activity.account_id)
            .subquery()
        )
        next_action_subq = (
            select(Activity.account_id, func.min(Reminder.due_date).label("next_action_due"))
            .join(Reminder, Reminder.activity_id == Activity.id)
            .where(Reminder.assigned_to_user_id == user_id, Reminder.is_completed == False)  # noqa: E712
            .where(Activity.account_id.is_not(None))
            .group_by(Activity.account_id)
            .subquery()
        )
        stmt = (
            select(
                Account.id.label("account_id"),
                Account.name.label("account_name"),
                last_visit_subq.c.last_visit_date.label("last_visit_date"),
                next_action_subq.c.next_action_due.label("next_action_due"),
                TargetPlanAccount.visit_frequency.label("visit_frequency"),
            )
            .select_from(TargetPlanAccount)
            .join(TargetPlan, TargetPlanAccount.target_plan_id == TargetPlan.id)
            .join(UserProfile, TargetPlan.user_id == UserProfile.id)
            .join(Account, TargetPlanAccount.account_id == Account.id)
            .outerjoin(last_visit_subq, last_visit_subq.c.account_id == Account.id)
            .outerjoin(next_action_subq, next_action_subq.c.account_id == Account.id)
            .where(TargetPlan.status == "APPROVED", TargetPlan.planning_period == planning_period)
        )
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        return list(self.db.execute(stmt).all())

    def product_performance(
        self,
        current_user: UserProfile,
        group_by: str,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> list[Row]:
        if group_by == "product":
            group_id_col, group_name_col = cast(Product.id, String), Product.name
        elif group_by == "sbu":
            group_id_col, group_name_col = cast(SBU.id, String), SBU.name
        else:
            # "brand" -- now a real controlled table (docs/Product-Catalog-
            # Name-Derivation-Implementation-Plan.md), joined below. Replaces
            # the old normalized-oem_name-text grouping (no stable id, could
            # split "EDAN"/"Edan" into two rows) -- this is what makes the
            # Product Performance brand drill-down clickable.
            group_id_col, group_name_col = cast(Brand.id, String), Brand.name

        is_won = OpportunityStatus.status_code == "WON"
        is_lost = OpportunityStatus.status_code == "LOST"

        stmt = (
            select(
                group_id_col.label("group_id"),
                group_name_col.label("group_name"),
                func.coalesce(func.sum(case((is_won, OpportunityItem.quantity), else_=0)), 0).label(
                    "quantity_sold"
                ),
                func.coalesce(func.sum(case((is_won, OpportunityItem.extended_value_lakhs), else_=0)), 0).label(
                    "revenue_lakhs"
                ),
                func.count(func.distinct(Opportunity.id)).label("opportunity_count"),
                func.count(func.distinct(case((is_won, Opportunity.id)))).label("won_count"),
                func.count(func.distinct(case((is_lost, Opportunity.id)))).label("lost_count"),
            )
            .select_from(OpportunityItem)
            .join(Opportunity, OpportunityItem.opportunity_id == Opportunity.id)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(Product, OpportunityItem.product_id == Product.id)
            .join(Brand, Product.brand_id == Brand.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .join(SBU, Opportunity.sbu_id == SBU.id)
            .join(Account, Opportunity.account_id == Account.id)
            # Buyback lines carry no product_id (schema validator requires a
            # description instead) -- already excluded by the inner join to
            # Product above, no extra filter needed.
            .group_by(group_id_col, group_name_col)
        )
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(Opportunity.sbu_id == sbu_id)
        if zone_id is not None:
            stmt = stmt.where(Account.zone_id == zone_id)
        stmt = stmt.order_by(group_name_col)
        return list(self.db.execute(stmt).all())

    def opportunities_on_hold(
        self,
        current_user: UserProfile,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> list[Row]:
        on_hold_status_id = (
            select(OpportunityStatus.id).where(OpportunityStatus.status_code == "ON_HOLD").scalar_subquery()
        )
        # Days On Hold, from the existing Audit Trail (trg_audit_opportunity,
        # migration 0030) -- not a new column. Most recent audit row for this
        # opportunity where the status genuinely transitioned into On-Hold
        # (old != new), not just any edit made while already on hold.
        last_hold_transition = (
            select(func.max(AuditLog.changed_at))
            .where(
                AuditLog.table_name == "opportunity",
                AuditLog.record_id == Opportunity.id,
                AuditLog.new_data["status_id"].astext == cast(on_hold_status_id, String),
                AuditLog.old_data["status_id"].astext != AuditLog.new_data["status_id"].astext,
            )
            .correlate(Opportunity)
            .scalar_subquery()
        )
        # Fallback only if no such audit row exists -- shouldn't happen for
        # anything held after the audit trail went live (2026-09-02), same
        # fallback shape as Stagnant Deals' created_at fallback.
        hold_started_at = func.coalesce(last_hold_transition, Opportunity.updated_at)
        days_on_hold = func.extract("day", func.now() - hold_started_at)

        stmt = (
            select(
                Opportunity.id.label("opportunity_id"),
                Opportunity.name.label("opportunity_name"),
                Account.name.label("account_name"),
                UserProfile.display_name.label("owner_name"),
                OpportunityStage.stage_name.label("stage_name"),
                HoldReason.reason_name.label("hold_reason"),
                Opportunity.reactivation_date.label("reactivation_date"),
                days_on_hold.label("days_on_hold"),
            )
            .select_from(Opportunity)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(OpportunityStage, Opportunity.stage_id == OpportunityStage.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .join(Account, Opportunity.account_id == Account.id)
            .outerjoin(HoldReason, Opportunity.hold_reason_id == HoldReason.id)
            .where(OpportunityStatus.status_code == "ON_HOLD")
        )
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(Opportunity.sbu_id == sbu_id)
        if zone_id is not None:
            stmt = stmt.where(Account.zone_id == zone_id)
        stmt = stmt.order_by(days_on_hold.desc())
        return list(self.db.execute(stmt).all())

    def sales_loss_report(
        self,
        current_user: UserProfile,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
        loss_reason_id: uuid.UUID | None = None,
        period_start: datetime | None = None,
        period_end: datetime | None = None,
    ) -> list[Row]:
        """Every Lost Opportunity in scope, newest first, with or without a
        product line (Sales Loss Report plan D2)."""
        # D7: the product lines' total (trade-ins left out), else the
        # indicative value, else NULL. Outer-joined, so an Opportunity with no
        # product line stays listed. D21: with only trade-in lines the total is
        # NULL and the indicative value (made from those lines) is not used.
        line_totals = (
            select(
                OpportunityItem.opportunity_id,
                func.sum(OpportunityItem.extended_value_lakhs)
                .filter(OpportunityItem.line_type != "BUYBACK")
                .label("total_lakhs"),
            )
            .group_by(OpportunityItem.opportunity_id)
            .subquery("line_totals")
        )
        # D17: a competitor counts only on a "Competitor Won" loss; a name
        # saved earlier against another reason is left out (NULL).
        competitor_won = LossReason.reason_code == COMPETITOR_WON
        stmt = (
            select(
                Opportunity.id.label("opportunity_id"),
                Opportunity.name.label("opportunity_name"),
                Account.name.label("account_name"),
                UserProfile.display_name.label("owner_name"),
                OpportunityStage.stage_name.label("stage_name"),
                Opportunity.loss_reason_id.label("loss_reason_id"),
                LossReason.reason_name.label("loss_reason"),
                case((competitor_won, Opportunity.competitor_name)).label("competitor_name"),
                case((competitor_won, Opportunity.competitor_product_name)).label("competitor_product_name"),
                case(
                    (line_totals.c.opportunity_id.is_(None), Opportunity.indicative_value),
                    else_=line_totals.c.total_lakhs,
                ).label("value_lakhs"),
                Opportunity.closed_at.label("closed_date"),
            )
            .select_from(Opportunity)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .join(OpportunityStage, Opportunity.stage_id == OpportunityStage.id)
            .join(UserProfile, Opportunity.owner_id == UserProfile.id)
            .join(Account, Opportunity.account_id == Account.id)
            .outerjoin(LossReason, Opportunity.loss_reason_id == LossReason.id)
            .outerjoin(line_totals, line_totals.c.opportunity_id == Opportunity.id)
            .where(OpportunityStatus.status_code == "LOST")
        )
        if period_start is not None:
            stmt = stmt.where(Opportunity.closed_at >= period_start)
        if period_end is not None:
            stmt = stmt.where(Opportunity.closed_at < period_end)
        stmt = self._apply_owner_scope(stmt, current_user, user_id)
        if sbu_id is not None:
            stmt = stmt.where(Opportunity.sbu_id == sbu_id)
        if zone_id is not None:
            # D13: the zone and every zone under it.
            stmt = stmt.where(
                Account.zone_id.in_(
                    select(ZoneClosure.descendant_zone_id).where(ZoneClosure.ancestor_zone_id == zone_id)
                )
            )
        if loss_reason_id is not None:
            stmt = stmt.where(Opportunity.loss_reason_id == loss_reason_id)
        stmt = stmt.order_by(Opportunity.closed_at.desc().nulls_last(), Opportunity.name)
        return list(self.db.execute(stmt).all())

    def _no_activity_subject(self, current_user: UserProfile, user_id: uuid.UUID | None) -> UserProfile | None:
        """Whose hospitals the Customer-with-No-Activity report lists: the
        viewer, or (the "View as" picker) someone in the viewer's team.
        None when user_id is outside the viewer's team -- an empty list, never
        another person's hospitals (D4)."""
        if user_id is None or user_id == current_user.id:
            return current_user
        stmt = self._apply_owner_scope(select(UserProfile), current_user, None).where(UserProfile.id == user_id)
        return self.db.scalars(stmt).first()

    def _no_activity_scope_zones(self, subject: UserProfile):
        """Zones the subject answers for, as a subquery of zone ids; None =
        every zone (SBU Manager, General Manager, Admin -- D4). A rep: their
        own zones. An Area Manager: their own plus their team's. The zone tree
        below each is added by the caller."""
        role_name = subject.role.role_name
        if role_name in UNRESTRICTED_ROLES or role_name == "SBU Manager":
            return None
        people = UserProfile.id == subject.id
        scope_builder = TEAM_SCOPE_BUILDERS.get(role_name)
        if scope_builder is not None:
            people = or_(people, scope_builder(subject))
        return select(UserZone.zone_id).where(UserZone.user_id.in_(select(UserProfile.id).where(people)))

    def show_no_activity_zone_picker(self, current_user: UserProfile) -> bool:
        """D13: the Zone picker is useful only to someone holding more than one
        zone, counting the zones below the ones they hold. SBU Manager, GM and
        Admin hold every zone. The viewer's own zones, not the team's: the
        picker lists the viewer's own zones and what is below them."""
        if current_user.role.role_name in UNRESTRICTED_ROLES or current_user.role.role_name == "SBU Manager":
            return True
        zone_count = self.db.scalar(
            select(func.count(func.distinct(ZoneClosure.descendant_zone_id))).where(
                ZoneClosure.ancestor_zone_id.in_(select(UserZone.zone_id).where(UserZone.user_id == current_user.id))
            )
        )
        return (zone_count or 0) > 1

    def no_activity_zone_search(self, current_user: UserProfile, user_id: uuid.UUID | None, q: str) -> list[dict]:
        """The Zone picker's search on the Customer-with-No-Activity report when
        a Rep is picked: zones matching `q` that fall in the picked person's
        report scope (the same zones the report lists for them, plus the zones
        below). A pick outside the viewer's team gets nothing, as the report
        does (D4). Not the shared hospital-zone search: that one is about the
        viewer's own territory and must stay so (Add/Edit Hospital)."""
        subject = self._no_activity_subject(current_user, user_id)
        if subject is None:
            return []
        zone_repo = ZoneRepository(self.db)
        scope_zones = self._no_activity_scope_zones(subject)
        if scope_zones is None:
            zones = zone_repo.search_by_name(q)
        else:
            zone_ids = list(self.db.scalars(scope_zones).all())
            zones = zone_repo.search_by_name(q, within_zone_ids=zone_ids) if zone_ids else []
        return [{"id": z.id, "name": z.name, "path": zone_repo.build_breadcrumb(z)} for z in zones]

    def contact_type_labels(self) -> list[str]:
        """D13 of the Activity Type Table plan: the names of the types the
        count above reads, in dropdown order."""
        stmt = (
            select(ActivityTypeRef.label)
            .where(ActivityTypeRef.counts_as_contact)
            .order_by(ActivityTypeRef.sort_order)
        )
        return list(self.db.scalars(stmt).all())

    def no_activity_caption(self, current_user: UserProfile, user_id: uuid.UUID | None) -> dict:
        """D16: whose contacts count, for the caption line. Mirrors the SBU
        choice in no_activity_customers below: the picked person's (else the
        viewer's) SBU; Admin/GM looking at everything count anyone's contact.
        A refused pick or a user without an SBU gets neither (empty list)."""
        subject = self._no_activity_subject(current_user, user_id)
        if subject is None:
            return {"sbu_name": None, "counts_all_sbus": False}
        if subject.role.role_name in UNRESTRICTED_ROLES:
            return {"sbu_name": None, "counts_all_sbus": True}
        if subject.sbu_id is None or subject.sbu is None:
            return {"sbu_name": None, "counts_all_sbus": False}
        return {"sbu_name": subject.sbu.name, "counts_all_sbus": False}

    def no_activity_customers(
        self,
        current_user: UserProfile,
        *,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> list[dict]:
        """Every in-scope hospital with its last contact, who logged it, its
        Active Opportunity count and installed-asset count (one row each, no
        age filter -- the service decides who counts as quiet).

        Last contact and the Active count come from cabio_app_account_last_contact()
        (SECURITY DEFINER, migration 0065): a colleague's visit on their own
        Opportunity is invisible to a rep's own RLS (D15)."""
        subject = self._no_activity_subject(current_user, user_id)
        if subject is None:
            return []
        # D5: counted per SBU. GM/Admin looking at everything count anyone's
        # activity (sbu_id None); everyone else needs an SBU to count in.
        if subject.role.role_name in UNRESTRICTED_ROLES:
            sbu_id = None
        elif subject.sbu_id is None:
            return []
        else:
            sbu_id = subject.sbu_id

        stmt = (
            select(
                Account.id.label("account_id"),
                Account.name.label("account_name"),
                Zone.name.label("zone_name"),
                func.count(InstalledAsset.id).label("installed_asset_count"),
            )
            .select_from(Account)
            .join(Zone, Account.zone_id == Zone.id)
            .outerjoin(InstalledAsset, InstalledAsset.account_id == Account.id)
            .group_by(Account.id, Account.name, Zone.name)
            .order_by(Account.name)
        )
        scope_zones = self._no_activity_scope_zones(subject)
        if scope_zones is not None:
            stmt = stmt.where(
                Account.zone_id.in_(
                    select(ZoneClosure.descendant_zone_id).where(ZoneClosure.ancestor_zone_id.in_(scope_zones))
                )
            )
        if zone_id is not None:
            stmt = stmt.where(
                Account.zone_id.in_(
                    select(ZoneClosure.descendant_zone_id).where(ZoneClosure.ancestor_zone_id == zone_id)
                )
            )
        accounts = self.db.execute(stmt).all()
        if not accounts:
            return []

        lookup = {
            row.account_id: row
            for row in self.db.execute(
                text(
                    "SELECT account_id, last_contact_at, last_contact_by, active_opportunity_count FROM "
                    "cabio_app_account_last_contact("
                    "CAST(:ids AS uuid[]), CAST(:sbu_id AS uuid), CAST(:types AS text[]))"
                ),
                {
                    "ids": [str(a.account_id) for a in accounts],
                    "sbu_id": str(sbu_id) if sbu_id is not None else None,
                    "types": list(self.db.scalars(_CONTACT_TYPE_CODES).all()),
                },
            ).all()
        }
        if not lookup:
            # The function refuses an SBU that isn't the caller's own; showing
            # every hospital as "never contacted" instead would be wrong.
            return []
        return [
            {
                "account_id": a.account_id,
                "account_name": a.account_name,
                "zone_name": a.zone_name,
                "installed_asset_count": a.installed_asset_count,
                "last_contact_at": lookup[a.account_id].last_contact_at,
                "last_contact_by": lookup[a.account_id].last_contact_by,
                "active_opportunity_count": lookup[a.account_id].active_opportunity_count,
            }
            for a in accounts
            if a.account_id in lookup
        ]
