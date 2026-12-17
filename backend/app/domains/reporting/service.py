import uuid
from collections import Counter
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from zoneinfo import ZoneInfo

from app.core.exceptions import AuthorizationError
from app.core.periods import ist_midnight, quarter_dates, quarter_of, today_ist
from app.domains.activity.schemas import ReminderResponse
from app.domains.organization.models import UserProfile
from app.domains.organization.repository import TEAM_SCOPE_BUILDERS, UNRESTRICTED_ROLES
from app.domains.reference.schemas import ZoneSearchResult
from app.domains.reporting.repository import ReportingRepository
from app.domains.reporting.schemas import (
    MarginFigures,
    MarginGroupBy,
    MarginMissingCostRow,
    MarginSummaryResponse,
    MarginSummaryRow,
    NoActivityCustomerRow,
    NoActivityCustomersResponse,
    OpportunitiesOnHoldResponse,
    OpportunityOnHoldRow,
    OverdueActionRow,
    OverdueActionsResponse,
    PipelineGroupBy,
    PipelineSummaryResponse,
    PipelineSummaryRow,
    ProductPerformanceGroupBy,
    ProductPerformanceResponse,
    ProductPerformanceRow,
    RepActivityLevelResponse,
    RepActivityLevelRow,
    SalesGroupBy,
    SalesHeadline,
    SalesLossCompetitorSummary,
    SalesLossReasonSummary,
    SalesLossResponse,
    SalesLossRow,
    SalesSummaryResponse,
    SalesSummaryRow,
    StagnantOpportunitiesResponse,
    StagnantOpportunityRow,
    WeeklyFollowupCustomerList,
    WeeklyFollowupCustomerRow,
    WeeklyFollowupNextActionList,
    WeeklyFollowupOpportunityList,
    WeeklyFollowupOpportunityRow,
    WeeklyFollowupResponse,
)

_IST = ZoneInfo("Asia/Kolkata")

# Customer with No Activity: quiet means this many days or more since the
# last visit, call, meeting or email -- fixed, no picker (D6).
NO_ACTIVITY_DAYS = 90

# My Work's High Priority and 70%+ lists (D3; D4, D8 of the My Work redesign).
_HIGH_CHANCE = Decimal(70)

# My Work "Behind plan" (D10): days allowed since the last visit. AS_NEEDED has
# no limit. Listed most frequent first, which is also how two plans are
# compared (D12).
_VISIT_DAYS_ALLOWED = {"WEEKLY": 7, "BI_WEEKLY": 14, "MONTHLY": 31, "QUARTERLY": 92, "AS_NEEDED": None}
_VISIT_FREQUENCY_ORDER = list(_VISIT_DAYS_ALLOWED)


def _opportunity_list(rows: list[WeeklyFollowupOpportunityRow]) -> WeeklyFollowupOpportunityList:
    # Each card's own count and rupee total; never a grand total across
    # cards, which would count the same Opportunity more than once (D3).
    return WeeklyFollowupOpportunityList(
        count=len(rows), value_lakhs=sum((r.value_lakhs for r in rows), Decimal(0)), rows=rows
    )


def _sum_known_values(rows: list[SalesLossRow]) -> Decimal | None:
    values = [r.value_lakhs for r in rows if r.value_lakhs is not None]
    return sum(values, Decimal(0)) if values else None


def _sales_loss_response(rows: list[SalesLossRow]) -> SalesLossResponse:
    by_reason: dict[uuid.UUID | None, list[SalesLossRow]] = {}
    by_competitor: dict[str, list[SalesLossRow]] = {}
    for row in rows:
        by_reason.setdefault(row.loss_reason_id, []).append(row)
        # D9: one competitor whatever the capitals and spaces.
        words = (row.competitor_name or "").split()
        if words:
            row.competitor_key = " ".join(words).casefold()
            by_competitor.setdefault(row.competitor_key, []).append(row)

    reasons = [
        SalesLossReasonSummary(
            loss_reason_id=reason_id,
            loss_reason=group[0].loss_reason,
            opportunity_count=len(group),
            value_lakhs=_sum_known_values(group),
        )
        for reason_id, group in by_reason.items()
    ]
    # D14: only Lost Opportunities with a competitor named. Shown under the
    # spelling used most often; a tie goes to the newest loss.
    competitors = [
        SalesLossCompetitorSummary(
            competitor_key=key,
            competitor_name=Counter(" ".join(r.competitor_name.split()) for r in group).most_common(1)[0][0],
            opportunity_count=len(group),
            value_lakhs=_sum_known_values(group),
        )
        for key, group in by_competitor.items()
    ]
    # Most losses first, then the larger value.
    reasons.sort(key=lambda s: (-s.opportunity_count, -(s.value_lakhs or 0), s.loss_reason or ""))
    competitors.sort(key=lambda s: (-s.opportunity_count, -(s.value_lakhs or 0), s.competitor_key))
    return SalesLossResponse(by_loss_reason=reasons, by_competitor=competitors, rows=rows)


def _has_team_to_roll_up(current_user: UserProfile) -> bool:
    # The one thing that distinguishes an individual contributor (Sales
    # Staff today) from every other tier: no scope_builder, and not an
    # unrestricted overlay role either. Checked generically rather than by
    # role-name string so this doesn't silently break if a new
    # individual-contributor role is ever added.
    role_name = current_user.role.role_name
    return role_name in UNRESTRICTED_ROLES or TEAM_SCOPE_BUILDERS.get(role_name) is not None


_NOT_IN_SUB_ZONE = "{} (not in a sub-zone)"


def _zone_tree_rows(rows, zones, count_field: str, sum_fields: tuple[str, ...]) -> list[dict]:
    """Roll exact-zone report rows up the zone tree.

    The repository groups each deal under its account's own zone -- one zone
    per deal, so child totals can simply be added into every ancestor. Output
    is in tree order (siblings alphabetical), each row carrying its depth.
    Zones with no deals are dropped. Where a zone has deals tagged directly
    to it *and* sub-zones with deals, its direct deals get their own
    "<zone> (not in a sub-zone)" row, so the rows under a parent add up to
    the parent. (No such row when all of a zone's deals are direct -- it
    would just repeat the parent.) docs/Zone-Tree-In-Reports-Implementation-Plan.md
    """
    fields = (count_field, *sum_fields)
    zero = {count_field: 0, **{f: Decimal(0) for f in sum_fields}}
    direct = {r.group_id: {f: getattr(r, f) for f in fields} for r in rows}
    names = {str(z.id): z.name for z in zones}
    children: dict[str | None, list[str]] = {}
    for z in zones:
        parent = str(z.parent_zone_id) if z.parent_zone_id else None
        children.setdefault(parent, []).append(str(z.id))

    totals: dict[str, dict] = {}

    def total(zone_id: str) -> dict:
        t = dict(direct.get(zone_id, zero))
        for child in children.get(zone_id, []):
            ct = total(child)
            for f in fields:
                t[f] += ct[f]
        totals[zone_id] = t
        return t

    for root in children.get(None, []):
        total(root)

    out: list[dict] = []

    def emit(zone_id: str, depth: int) -> None:
        if totals[zone_id][count_field] == 0:
            return
        out.append({"group_id": zone_id, "group_name": names[zone_id], "depth": depth, **totals[zone_id]})
        kids = sorted(
            (c for c in children.get(zone_id, []) if totals[c][count_field] > 0),
            key=lambda c: names[c],
        )
        for child in kids:
            emit(child, depth + 1)
        own = direct.get(zone_id)
        if kids and own and own[count_field] > 0:
            out.append({
                "group_id": zone_id,
                "group_name": _NOT_IN_SUB_ZONE.format(names[zone_id]),
                "depth": depth + 1,
                "zone_exact": True,
                **own,
            })

    for root in sorted(children.get(None, []), key=lambda z: names[z]):
        emit(root, 0)
    return out


# Margin Report plan D9 / BR-CAT-04: cost and margin are for these roles only.
_MARGIN_ROLES = {"General Manager", "Admin"}
_MARGIN_DENIED_MSG = "Only the General Manager and Admin can see the Margin Report."

# What the margin query counts per group; all of them add up across groups.
_MARGIN_SUMS = (
    "quantity",
    "sold_for_lakhs",
    "cost_lakhs",
    "filled_later_line_count",
)


def _margin_figures(sums: dict) -> dict:
    """Margin = sold-for minus cost (D3), over lines that all have a saved
    cost (D20); % is of their sold-for."""
    sold_for = Decimal(sums["sold_for_lakhs"])
    cost = Decimal(sums["cost_lakhs"])
    margin = sold_for - cost
    percent = None
    if sold_for > 0:
        percent = (margin / sold_for * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return {
        "quantity": sums["quantity"],
        "sold_for_lakhs": sold_for,
        "cost_lakhs": cost,
        "margin_lakhs": margin,
        "margin_percent": percent,
        "filled_later_line_count": sums["filled_later_line_count"],
    }


class ReportingService:
    def __init__(self, repository: ReportingRepository):
        self.repository = repository

    def pipeline_summary(
        self,
        current_user: UserProfile,
        group_by: PipelineGroupBy,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> PipelineSummaryResponse:
        rows = self.repository.pipeline_summary(
            current_user, group_by, sbu_id=sbu_id, zone_id=zone_id, user_id=user_id
        )
        if group_by == "zone":
            rows = _zone_tree_rows(
                rows,
                self.repository.zone_tree(),
                "opportunity_count",
                ("total_value_lakhs", "unweighted_forecast_lakhs", "weighted_forecast_lakhs"),
            )
        return PipelineSummaryResponse(
            group_by=group_by,
            rows=[PipelineSummaryRow.model_validate(r) for r in rows],
        )

    def sales_headline(
        self,
        current_user: UserProfile,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
        period_start: datetime | None = None,
        period_end: datetime | None = None,
    ) -> SalesHeadline:
        row = self.repository.sales_headline(
            current_user,
            sbu_id=sbu_id,
            zone_id=zone_id,
            user_id=user_id,
            period_start=period_start,
            period_end=period_end,
        )
        total_closed = row.won_count + row.lost_count
        win_rate = Decimal(row.won_count) / total_closed if total_closed else Decimal(0)
        avg_opportunity_size = row.revenue_lakhs / row.won_count if row.won_count else Decimal(0)
        return SalesHeadline(
            revenue_lakhs=row.revenue_lakhs,
            won_count=row.won_count,
            lost_count=row.lost_count,
            win_rate=win_rate,
            avg_opportunity_size_lakhs=avg_opportunity_size,
        )

    def sales_summary(
        self,
        current_user: UserProfile,
        group_by: SalesGroupBy,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
        period_start: datetime | None = None,
        period_end: datetime | None = None,
    ) -> SalesSummaryResponse:
        rows = self.repository.sales_summary(
            current_user,
            group_by,
            sbu_id=sbu_id,
            zone_id=zone_id,
            user_id=user_id,
            period_start=period_start,
            period_end=period_end,
        )
        if group_by == "zone":
            rows = _zone_tree_rows(rows, self.repository.zone_tree(), "won_count", ("revenue_lakhs",))
        return SalesSummaryResponse(
            group_by=group_by,
            rows=[SalesSummaryRow.model_validate(r) for r in rows],
        )

    def margin_summary(
        self,
        current_user: UserProfile,
        group_by: MarginGroupBy,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
        period_start: datetime | None = None,
        period_end: datetime | None = None,
    ) -> MarginSummaryResponse:
        if current_user.role.role_name not in _MARGIN_ROLES:
            raise AuthorizationError(_MARGIN_DENIED_MSG)
        filters = {
            "sbu_id": sbu_id,
            "zone_id": zone_id,
            "user_id": user_id,
            "period_start": period_start,
            "period_end": period_end,
        }
        rows = self.repository.margin_summary(current_user, group_by, **filters)
        # Totals come from the groups before the zone roll-up (which repeats a
        # line under every ancestor); each line is in exactly one group.
        totals = {f: sum((getattr(r, f) for r in rows), 0) for f in _MARGIN_SUMS}
        if group_by == "zone":
            grouped = _zone_tree_rows(rows, self.repository.zone_tree(), "line_count", _MARGIN_SUMS)
        else:
            grouped = [
                {f: getattr(r, f) for f in ("group_id", "group_name", *_MARGIN_SUMS)} for r in rows
            ]
        return MarginSummaryResponse(
            group_by=group_by,
            totals=MarginFigures(**_margin_figures(totals)),
            rows=[
                MarginSummaryRow(
                    group_id=g["group_id"],
                    group_name=g["group_name"],
                    depth=g.get("depth"),
                    zone_exact=g.get("zone_exact"),
                    **_margin_figures(g),
                )
                for g in grouped
            ],
            missing_cost=[
                MarginMissingCostRow.model_validate(r)
                for r in self.repository.margin_missing_cost(current_user, **filters)
            ],
            trade_in_lakhs=self.repository.margin_trade_in_total(current_user, **filters),
        )

    def stagnant_opportunities(
        self,
        current_user: UserProfile,
        *,
        threshold_days: int = 180,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> StagnantOpportunitiesResponse:
        rows = self.repository.stagnant_opportunities(
            current_user, threshold_days=threshold_days, sbu_id=sbu_id, zone_id=zone_id, user_id=user_id
        )
        return StagnantOpportunitiesResponse(
            threshold_days=threshold_days,
            rows=[StagnantOpportunityRow.model_validate(r) for r in rows],
        )

    def activity_levels(
        self,
        current_user: UserProfile,
        start_date: date,
        end_date: date,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> RepActivityLevelResponse:
        start = datetime(start_date.year, start_date.month, start_date.day, tzinfo=_IST)
        end = datetime(end_date.year, end_date.month, end_date.day, tzinfo=_IST) + timedelta(days=1)
        rows = self.repository.activity_levels(
            current_user, start, end, sbu_id=sbu_id, zone_id=zone_id, user_id=user_id
        )
        return RepActivityLevelResponse(
            start_date=start_date,
            end_date=end_date,
            rows=[RepActivityLevelRow.model_validate(r) for r in rows],
        )

    def overdue_actions(
        self,
        current_user: UserProfile,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> OverdueActionsResponse:
        # Team-rollup only (resolved 2026-08-25, Insights-Dashboard-
        # Implementation-Plan.md Open questions §3) -- an individual
        # contributor already gets this exact count on their own login bell,
        # so this tile would be pure duplication for them. Empty result, not
        # a 403 -- this endpoint has no role gate on visibility, it just has
        # nothing to show a role with no team.
        if not _has_team_to_roll_up(current_user):
            return OverdueActionsResponse(rows=[], total_overdue=0)

        end_of_today = datetime.now(_IST).replace(hour=23, minute=59, second=59, microsecond=999999)
        rows = self.repository.overdue_actions(
            current_user, end_of_today, sbu_id=sbu_id, zone_id=zone_id, user_id=user_id
        )
        by_person = {r.user_id: OverdueActionRow.model_validate(r) for r in rows}
        for r in self.repository.past_closing_by_owner(
            current_user, today_ist(), sbu_id=sbu_id, zone_id=zone_id, user_id=user_id
        ):
            row = by_person.get(r.user_id) or OverdueActionRow(
                user_id=r.user_id, display_name=r.display_name, is_active=r.is_active
            )
            by_person[r.user_id] = row.model_copy(
                update={
                    "past_closing_count": r.past_closing_count,
                    "past_closing_value_lakhs": Decimal(r.past_closing_value_lakhs),
                }
            )
        # D11: someone with nothing overdue and nothing late isn't listed.
        parsed = sorted(
            (r for r in by_person.values() if r.overdue_count or r.past_closing_count),
            key=lambda r: (-r.overdue_count, -r.past_closing_count, r.display_name),
        )
        return OverdueActionsResponse(rows=parsed, total_overdue=sum(r.overdue_count for r in parsed))

    def weekly_followup(
        self,
        current_user: UserProfile,
        *,
        user_id: uuid.UUID | None = None,
        idle_days: int = 30,
        today: date | None = None,
    ) -> WeeklyFollowupResponse:
        """My Work for one person -- the viewer, or (for a manager) one rep
        picked by name; there is no team-wide view (D1, Basheer 2026-10-28).
        A rep outside the viewer's team gets empty lists, not a 403, same as
        the other reports' user filter."""
        target_id = user_id or current_user.id
        today = today or today_ist()
        # D7: the week is Monday-Sunday, India time. D17: overdue means due by
        # the end of today, so "this week" holds only what is due after today.
        week_end = today + timedelta(days=6 - today.weekday())
        end_of_today = ist_midnight(today + timedelta(days=1)) - timedelta(microseconds=1)
        end_of_week = ist_midnight(week_end + timedelta(days=1)) - timedelta(microseconds=1)

        owned = [
            WeeklyFollowupOpportunityRow.model_validate(r)
            for r in self.repository.weekly_followup_opportunities(current_user, target_id)
        ]
        # My Work redesign D17: highest chance, then highest value, On Hold last.
        all_opportunities = sorted(
            owned, key=lambda o: (o.status_code == "ON_HOLD", -o.win_probability, -o.value_lakhs)
        )
        opportunities = [o for o in owned if o.status_code == "ACTIVE"]
        # D3: high priority (BR-OP-15) or 70 %+ chance; the screen's
        # "70 %+" choice filters on win_probability.
        high_priority = sorted(
            (o for o in opportunities if o.is_high_priority or o.win_probability >= _HIGH_CHANCE),
            key=lambda o: (-o.win_probability, -o.value_lakhs),
        )
        closing_date_passed = sorted(
            (
                o.model_copy(update={"days_past_closing": (today - o.expected_closure_date).days})
                for o in opportunities
                if o.expected_closure_date is not None and o.expected_closure_date < today
            ),
            key=lambda o: o.expected_closure_date,
        )
        # BR-OP-20: N days or more (D20).
        not_visited = sorted(
            (o for o in opportunities if o.days_since_contact >= idle_days),
            key=lambda o: -o.days_since_contact,
        )

        actions = [
            ReminderResponse.model_validate(r)
            for r in self.repository.weekly_followup_next_actions(current_user, target_id)
        ]
        overdue = [a for a in actions if a.due_date <= end_of_today]
        this_week = [a for a in actions if end_of_today < a.due_date <= end_of_week]
        later = [a for a in actions if a.due_date > end_of_week]

        # Step 5. Folded by hospital: a person on two plans this quarter (one
        # per SBU) can have the same hospital on both -- the more frequent
        # plan counts. Behind plan first, then never-visited, then longest
        # since the last visit -- who to go and see.
        planning_period = quarter_of(today)
        hospitals: dict[uuid.UUID, WeeklyFollowupCustomerRow] = {}
        for r in self.repository.weekly_followup_planned_customers(current_user, target_id, planning_period):
            row = WeeklyFollowupCustomerRow.model_validate(r)
            kept = hospitals.get(row.account_id)
            if kept is None or _VISIT_FREQUENCY_ORDER.index(row.visit_frequency) < _VISIT_FREQUENCY_ORDER.index(
                kept.visit_frequency
            ):
                hospitals[row.account_id] = row
        quarter_start = quarter_dates(planning_period)[0]
        for h in hospitals.values():
            # With no visit yet, days count from the start of the quarter.
            since = h.last_visit_date.astimezone(_IST).date() if h.last_visit_date else quarter_start
            allowed = _VISIT_DAYS_ALLOWED[h.visit_frequency]
            h.behind_plan = allowed is not None and (today - since).days > allowed
        customer_rows = sorted(
            hospitals.values(),
            key=lambda h: (
                not h.behind_plan,
                h.last_visit_date is not None,
                h.last_visit_date or datetime.min,
                h.account_name,
            ),
        )

        return WeeklyFollowupResponse(
            user_id=target_id,
            idle_days=idle_days,
            today=today,
            week_end=week_end,
            all_opportunities=_opportunity_list(all_opportunities),
            high_priority=_opportunity_list(high_priority),
            closing_date_passed=_opportunity_list(closing_date_passed),
            not_visited=_opportunity_list(not_visited),
            overdue_next_actions=WeeklyFollowupNextActionList(count=len(overdue), rows=overdue),
            next_actions_this_week=WeeklyFollowupNextActionList(count=len(this_week), rows=this_week),
            next_actions_later=WeeklyFollowupNextActionList(count=len(later), rows=later),
            planning_period=planning_period,
            planned_customers=WeeklyFollowupCustomerList(count=len(customer_rows), rows=customer_rows),
        )

    def product_performance(
        self,
        current_user: UserProfile,
        group_by: ProductPerformanceGroupBy,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> ProductPerformanceResponse:
        rows = self.repository.product_performance(
            current_user, group_by, sbu_id=sbu_id, zone_id=zone_id, user_id=user_id
        )
        parsed = []
        for r in rows:
            # Average Selling Price isn't a SQL-level SUM -- computed here to
            # avoid a division-by-zero case inside the query itself.
            avg_price = (r.revenue_lakhs / r.quantity_sold) if r.quantity_sold else Decimal("0")
            parsed.append(
                ProductPerformanceRow(
                    group_id=r.group_id,
                    group_name=r.group_name,
                    quantity_sold=r.quantity_sold,
                    revenue_lakhs=r.revenue_lakhs,
                    avg_selling_price_lakhs=avg_price,
                    opportunity_count=r.opportunity_count,
                    won_count=r.won_count,
                    lost_count=r.lost_count,
                )
            )
        return ProductPerformanceResponse(group_by=group_by, rows=parsed)

    def opportunities_on_hold(
        self,
        current_user: UserProfile,
        *,
        sbu_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> OpportunitiesOnHoldResponse:
        rows = self.repository.opportunities_on_hold(current_user, sbu_id=sbu_id, zone_id=zone_id, user_id=user_id)
        return OpportunitiesOnHoldResponse(rows=[OpportunityOnHoldRow.model_validate(r) for r in rows])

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
    ) -> SalesLossResponse:
        rows = self.repository.sales_loss_report(
            current_user,
            sbu_id=sbu_id,
            zone_id=zone_id,
            user_id=user_id,
            loss_reason_id=loss_reason_id,
            period_start=period_start,
            period_end=period_end,
        )
        return _sales_loss_response([SalesLossRow.model_validate(r) for r in rows])

    @staticmethod
    def _no_activity_zone_scope(current_user: UserProfile) -> str:
        """D16: which zones the viewer's own list covers, as the caption names
        them. SBU Manager, GM and Admin hold every zone; an Area Manager their
        own plus the team's; anyone else their own."""
        role_name = current_user.role.role_name
        if role_name in UNRESTRICTED_ROLES or role_name == "SBU Manager":
            return "all"
        if role_name in TEAM_SCOPE_BUILDERS:
            return "own_and_team"
        return "own"

    def no_activity_zone_search(
        self, current_user: UserProfile, user_id: uuid.UUID | None, q: str
    ) -> list[ZoneSearchResult]:
        """Zones the Zone picker offers once a Rep is picked on the Customer
        with No Activity report."""
        return [
            ZoneSearchResult(**z) for z in self.repository.no_activity_zone_search(current_user, user_id, q)
        ]

    def no_activity_customers(
        self,
        current_user: UserProfile,
        *,
        zone_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> NoActivityCustomersResponse:
        """Customer with No Activity (docs/Exception-Report-Implementation-Plan.md).
        Quiet = last contact 90 or more days ago (D6, fixed). Gone-quiet first,
        longest silence first (D8); never-contacted after, by name."""
        today = today_ist()
        gone_quiet: list[NoActivityCustomerRow] = []
        never_contacted: list[NoActivityCustomerRow] = []
        hospitals = self.repository.no_activity_customers(current_user, zone_id=zone_id, user_id=user_id)
        for r in hospitals:
            last_contact_at = r["last_contact_at"]
            if last_contact_at is None:
                never_contacted.append(NoActivityCustomerRow.model_validate({**r, "days_silent": None}))
                continue
            days_silent = (today - last_contact_at.astimezone(_IST).date()).days
            if days_silent >= NO_ACTIVITY_DAYS:
                gone_quiet.append(
                    NoActivityCustomerRow.model_validate(
                        {**r, "last_contact_date": last_contact_at, "days_silent": days_silent}
                    )
                )
        gone_quiet.sort(key=lambda row: (-(row.days_silent or 0), row.account_name))
        never_contacted.sort(key=lambda row: row.account_name)
        return NoActivityCustomersResponse(
            threshold_days=NO_ACTIVITY_DAYS,
            gone_quiet_count=len(gone_quiet),
            never_contacted_count=len(never_contacted),
            show_zone_picker=self.repository.show_no_activity_zone_picker(current_user),
            customers_in_view=len(hospitals),
            zone_scope=self._no_activity_zone_scope(current_user),
            **self.repository.no_activity_caption(current_user, user_id),
            contact_type_labels=self.repository.contact_type_labels(),
            rows=gone_quiet + never_contacted,
        )
