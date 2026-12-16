import re
import uuid
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class UserNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    display_name: str


class SBUNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


class BrandNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


class BrandSplitEntry(BaseModel):
    """`split_amount_lakhs` is the whole plan's figure for the brand;
    `team_split_amount_lakhs` is the "My Team" part of it (Brand Targets per
    Person D12), sent only by someone whose plan has a "My team" amount."""

    brand_id: uuid.UUID
    split_amount_lakhs: Decimal = Field(..., ge=0, decimal_places=2)
    team_split_amount_lakhs: Decimal | None = Field(None, ge=0, decimal_places=2)

    @model_validator(mode="after")
    def team_within_the_brand(self) -> "BrandSplitEntry":
        if (self.team_split_amount_lakhs or 0) > self.split_amount_lakhs:
            raise ValueError("The \"My Team\" part of a brand can't be more than the brand's figure.")
        return self


class BrandSplitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    brand_id: uuid.UUID
    brand: BrandNested
    split_amount_lakhs: Decimal
    # None: no "My Team" part, or the plan was sent before it was asked for.
    team_split_amount_lakhs: Decimal | None = None


class VisitFrequency(StrEnum):
    """Fixed list (Hospital-Wise Target Planning plan, choice 2 = lighter).
    Changing it means a code release plus a migration to the CHECK in 0055."""

    WEEKLY = "WEEKLY"
    BI_WEEKLY = "BI_WEEKLY"
    MONTHLY = "MONTHLY"
    QUARTERLY = "QUARTERLY"
    AS_NEEDED = "AS_NEEDED"


class PlanAccountEntry(BaseModel):
    account_id: uuid.UUID
    # >= 0: a hospital may be on the plan for visits only (plan section 3).
    planned_amount_lakhs: Decimal = Field(..., ge=0, decimal_places=2)
    visit_frequency: VisitFrequency
    strategic_objective: str | None = Field(None, max_length=1000)


class PlanAccountZoneNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


class PlanAccountAccountNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    business_potential: str
    zone: PlanAccountZoneNested


class PlanAccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    account_id: uuid.UUID
    account: PlanAccountAccountNested
    planned_amount_lakhs: Decimal
    visit_frequency: str
    strategic_objective: str | None


class PlanWarningKind(StrEnum):
    HIGH_POTENTIAL_ZERO = "HIGH_POTENTIAL_ZERO"
    # BR-PL-06: Medium/Low hospital at zero -- a milder warning than High.
    RATED_POTENTIAL_ZERO = "RATED_POTENTIAL_ZERO"
    SAME_SBU_OVERLAP = "SAME_SBU_OVERLAP"


class PlanWarning(BaseModel):
    """Non-blocking -- shown to the planner, never stops a save."""

    kind: PlanWarningKind
    account_id: uuid.UUID
    account_name: str
    colleague_name: str | None = None


class TargetPlanCreate(BaseModel):
    """The target amount isn't sent -- it's the SUM of the hospitals'
    planned amounts plus the optional "My team" amount, computed server-side
    (TargetPlanService._validate_accounts). `team_amount_lakhs` is offered
    only to someone with people reporting to them in the SBU, never Admin or
    General Manager (Target Plan Fixes D2; checked in the service).
    `submit=False` saves a DRAFT visible only to its owner."""

    sbu_id: uuid.UUID
    planning_period: str
    accounts: list[PlanAccountEntry] = Field(..., min_length=1)
    team_amount_lakhs: Decimal | None = Field(None, ge=0, max_digits=15, decimal_places=2)
    brand_splits: list[BrandSplitEntry] | None = None
    submit: bool = True

    @field_validator("planning_period")
    @classmethod
    def validate_planning_period(cls, v: str) -> str:
        if not re.match(r"^\d{4}-Q[1-4]$", v):
            raise ValueError("planning_period must be in the form YYYY-Qn, e.g. 2026-Q3")
        return v


class TargetPlanUpdate(BaseModel):
    """`change_note` is required once the plan has left DRAFT (enforced in
    TargetPlanService.update_target_plan, which knows the current status)."""

    accounts: list[PlanAccountEntry] = Field(..., min_length=1)
    # Sent on every save, like the accounts: None clears an earlier amount.
    team_amount_lakhs: Decimal | None = Field(None, ge=0, max_digits=15, decimal_places=2)
    brand_splits: list[BrandSplitEntry] | None = None
    change_note: str | None = Field(None, max_length=2000)
    submit: bool = True


class TargetPlanApprovalDecision(BaseModel):
    """`expected_updated_at` is the plan's updated_at as the approver's
    screen showed it -- a mismatch means the rep saved since (409)."""

    status: str
    note: str | None = None
    expected_updated_at: datetime

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in ("APPROVED", "REJECTED"):
            raise ValueError("status must be APPROVED or REJECTED")
        return v


class TargetPlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    user: UserNested
    sbu_id: uuid.UUID
    sbu: SBUNested
    planning_period: str
    target_amount_lakhs: Decimal
    status: str
    approved_by: uuid.UUID | None
    approver: UserNested | None
    approved_at: datetime | None
    decision_note: str | None
    change_note: str | None = None
    previous_approved_total_lakhs: Decimal | None = None
    # The manager's "My team" amount (D2); already inside target_amount_lakhs.
    team_amount_lakhs: Decimal | None = None
    brand_splits: list[BrandSplitResponse] = []
    accounts: list[PlanAccountResponse] = []
    # Filled only on create/update responses (and the overlap check endpoint);
    # list endpoints leave it empty rather than run the lookup per row.
    warnings: list[PlanWarning] = []
    created_at: datetime
    updated_at: datetime


class EligibleAccountResponse(BaseModel):
    """One row of the plan dialog's hospital picker."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    business_potential: str
    zone: PlanAccountZoneNested


class BrandVendorTargetSet(BaseModel):
    brand_id: uuid.UUID
    planning_period: str
    vendor_target_amount_lakhs: Decimal = Field(..., ge=0)

    @field_validator("planning_period")
    @classmethod
    def validate_planning_period(cls, v: str) -> str:
        if not re.match(r"^\d{4}-Q[1-4]$", v):
            raise ValueError("planning_period must be in the form YYYY-Qn, e.g. 2026-Q3")
        return v


class BrandVendorTargetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    brand_id: uuid.UUID
    brand: BrandNested
    planning_period: str
    vendor_target_amount_lakhs: Decimal
    set_by_hand: bool


class BrandRollupResponse(BaseModel):
    brand_id: uuid.UUID
    planning_period: str
    committed_total: Decimal
    vendor_target: Decimal | None
    gap: Decimal | None
    # None for quarters before targets started (D33).
    won_lakhs: Decimal | None


class QuarterState(StrEnum):
    CURRENT = "CURRENT"
    PAST = "PAST"
    FUTURE = "FUTURE"


class RosterStatus(StrEnum):
    """A roster member's plan for the quarter, as Target vs Actuals and the
    Target Planning roster show it."""

    NOT_STARTED = "NOT_STARTED"
    DRAFT = "DRAFT"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class TargetVsActualCustomer(BaseModel):
    """One line per hospital on the person's plan; wins at hospitals that
    aren't on the plan share a single line with account_id=None
    ("Unplanned")."""

    account_id: uuid.UUID | None
    account_name: str
    planned_lakhs: Decimal
    won_lakhs: Decimal


class TargetVsActualBrand(BaseModel):
    brand_id: uuid.UUID
    brand_name: str
    planned_lakhs: Decimal
    won_lakhs: Decimal
    # A person's rows only (Brand Targets per Person D19): the brand's share of
    # their quarterly target, or the SBU's brand target on the General
    # Manager's (D34). None when there is none, and on the SBU-wide brand table.
    target_lakhs: Decimal | None = None


class TargetVsActualPerson(BaseModel):
    user_id: uuid.UUID
    display_name: str
    # Who they report to: the screen lists a manager's team under them, as
    # their targets are a share of the manager's (D76).
    manager_id: uuid.UUID | None = None
    # The General Manager has no personal target; the screen reads "Same as
    # SBU target" in their Target cell.
    is_general_manager: bool = False
    # Only waiting and approved plans count towards planned; a draft or
    # rejected plan shows its status with no figures.
    plan_status: RosterStatus
    # BR-PL-05: set while a revision of an approved plan is in flight --
    # the screen notes "was ₹X approved" beside the revised figure.
    previous_approved_total_lakhs: Decimal | None
    # The person's own quarterly target (D49); None if not set or not
    # visible to the caller (person_quarter_target RLS).
    target_lakhs: Decimal | None = None
    planned_lakhs: Decimal
    # Opportunities whose PO date falls in the quarter, whatever their status
    # now (Lost excluded); counted separately from Won.
    po_received_lakhs: Decimal
    # BR-OP-17: Won is reached only at full payment. A manager's is their
    # team's -- their reps' plus their own (Target Plan Fixes D8).
    won_lakhs: Decimal
    # A manager's own part of won_lakhs; None for someone with no reps.
    own_won_lakhs: Decimal | None = None
    # None for a past quarter (nothing left to expect).
    expected_lakhs: Decimal | None
    likely_finish_lakhs: Decimal
    # Won only; None when planned is 0 -- the screen shows a dash.
    percent_of_target: Decimal | None
    undated_opportunity_count: int
    no_po_date_count: int
    customers: list[TargetVsActualCustomer]
    brands: list[TargetVsActualBrand]


class TargetVsActualZone(BaseModel):
    """Grouped by the hospital's zone, not the planner's. zone_id=None is
    the bucket for hospitals filed above zone level."""

    zone_id: uuid.UUID | None
    zone_name: str | None
    planned_lakhs: Decimal
    won_lakhs: Decimal


class TargetVsActualSummaryRow(BaseModel):
    """The SBU row (SBU Manager and above), the company row (Admin/GM) or
    the team row (Area Manager: their team's totals against their SBU's
    target), measured against the GM-entered SBU target(s). target_lakhs is
    None until a target is entered (for the company row: until every SBU
    has one)."""

    target_lakhs: Decimal | None
    planned_lakhs: Decimal
    po_received_lakhs: Decimal
    won_lakhs: Decimal
    percent_of_target: Decimal | None


class TargetVsActualResponse(BaseModel):
    sbu_id: uuid.UUID
    planning_period: str
    quarter_state: QuarterState
    as_of: date
    planned_lakhs: Decimal
    po_received_lakhs: Decimal
    won_lakhs: Decimal
    expected_lakhs: Decimal | None
    likely_finish_lakhs: Decimal
    percent_of_target: Decimal | None
    no_po_date_count: int
    # "N of M haven't submitted": M = roster_count.
    roster_count: int
    not_submitted_count: int
    sbu_row: TargetVsActualSummaryRow | None
    company_row: TargetVsActualSummaryRow | None
    team_row: TargetVsActualSummaryRow | None
    people: list[TargetVsActualPerson]
    zones: list[TargetVsActualZone]
    brands: list[TargetVsActualBrand]


class TargetVsActualYearPerson(BaseModel):
    """A person's year so far (Redesign D2): target and Won for the counted
    quarters up to the one we are in."""

    user_id: uuid.UUID
    display_name: str
    manager_id: uuid.UUID | None = None
    is_general_manager: bool = False
    # Target so far; None when a quarter so far has no target for them (D81).
    target_lakhs: Decimal | None
    # PO received so far (Simpler Table D4): added up over the same quarters.
    po_received_lakhs: Decimal
    # A manager's is their team's so far (D8); own_won_lakhs is their own part.
    won_lakhs: Decimal
    own_won_lakhs: Decimal | None = None
    percent_of_target: Decimal | None


class TargetVsActualYearResponse(BaseModel):
    """Target vs Actuals for a fiscal year (Redesign D2, D6; Annual Target
    D66, D81). Everything is "so far": counted quarters up to the one we are
    in. A year that hasn't started comes back not_started, with no rows."""

    sbu_id: uuid.UUID
    fiscal_year: int  # the April it starts in: 2026 = FY 2026-27
    as_of: date
    # D6: today is before the year's first day; starts_on is that day.
    not_started: bool
    starts_on: date
    # The first quarter that counts (D66); None if none of the year does.
    first_counted_period: str | None
    won_lakhs: Decimal
    sbu_row: TargetVsActualSummaryRow | None
    company_row: TargetVsActualSummaryRow | None
    team_row: TargetVsActualSummaryRow | None
    people: list[TargetVsActualYearPerson]


class PersonBrandAmount(BaseModel):
    """One brand's figure in a person's quarterly target (Brand Targets per
    Person D1)."""

    brand_id: uuid.UUID
    amount_lakhs: Decimal = Field(..., ge=0, max_digits=15, decimal_places=2)


class PersonBrandAmountResponse(PersonBrandAmount):
    model_config = ConfigDict(from_attributes=True)

    brand_name: str


class TargetRosterPerson(BaseModel):
    """One row of the Target Planning roster (Target-Coverage-Roster plan)."""

    user_id: uuid.UUID
    display_name: str
    # Who they report to; Team Plans lists a manager's team under them (D76).
    manager_id: uuid.UUID | None = None
    # False: a plan owner no longer on the team (moved SBU, deactivated) --
    # their plan still counts in the total; not part of "N of M".
    on_team: bool
    plan_status: RosterStatus
    # What counts towards the total: the plan's total while waiting or
    # approved, else 0 (a rejected plan counts nothing, D10; its last
    # approved total is `previous_approved_total_lakhs`, shown as text only).
    counted_lakhs: Decimal
    # D5: False for a rep under a manager -- the plan is shown but the
    # manager's figure is what counts, so counted_lakhs is 0.
    counts: bool = True
    # The person's own quarterly target (D49); None if not set or not visible.
    target_lakhs: Decimal | None = None
    # D6: a manager with reps and no plan that counts.
    figure_not_sent: bool = False
    # D16: the General Manager has passed the whole SBU target on, so there is
    # nothing for him to plan; he is left out of "N of M haven't submitted".
    nothing_to_plan: bool = False
    # D9: their reps' plans (waiting or approved) added up, for a manager
    # whose plan has a "My team" figure to compare it with; else None.
    reps_total_lakhs: Decimal | None = None
    # D17: the same plans added up brand by brand; None when reps_total_lakhs is.
    reps_brand_totals: list[PersonBrandAmountResponse] | None = None
    previous_approved_total_lakhs: Decimal | None
    # None when there is no plan, or it is someone else's draft (status only).
    plan: TargetPlanResponse | None


class TargetRosterResponse(BaseModel):
    sbu_id: uuid.UUID
    planning_period: str
    # Same figure as Target vs Actuals' "Planned": includes plans by owners
    # with no row (e.g. since deactivated), as the card's totals do.
    total_lakhs: Decimal
    roster_count: int
    not_submitted_count: int
    # D6: how many managers have reps but no plan that counts.
    not_sent_manager_count: int = 0
    people: list[TargetRosterPerson]


class SbuTargetResponse(BaseModel):
    """The SBU's quarterly target: its brands' quarterly total (D47, D53,
    D55). None when no brand has a figure for the quarter, or the caller may
    not see this SBU's total (D26)."""

    sbu_id: uuid.UUID
    planning_period: str
    target_amount_lakhs: Decimal | None


# --- Annual Target Planning Part 1 -----------------------------------------

YEAR_START_MONTHS = (1, 4, 7, 10)
_PCT = Field(..., ge=0, le=100, decimal_places=2)


class SeasonalPattern(BaseModel):
    """Shares of a year by calendar quarter, adding up to 100 (D25, D41)."""

    pct_jan_mar: Decimal = _PCT
    pct_apr_jun: Decimal = _PCT
    pct_jul_sep: Decimal = _PCT
    pct_oct_dec: Decimal = _PCT

    @field_validator("pct_oct_dec")
    @classmethod
    def validate_sum(cls, v: Decimal, info) -> Decimal:
        others = [info.data.get(k) for k in ("pct_jan_mar", "pct_apr_jun", "pct_jul_sep")]
        if all(o is not None for o in others) and sum(others, v) != 100:
            raise ValueError("The four quarters' shares must add up to 100%.")
        return v

    def by_month(self) -> dict[int, Decimal]:
        """Calendar quarter start month -> share."""
        return {1: self.pct_jan_mar, 4: self.pct_apr_jun, 7: self.pct_jul_sep, 10: self.pct_oct_dec}


class BrandYearStartSet(BaseModel):
    year_start_month: int

    @field_validator("year_start_month")
    @classmethod
    def validate_month(cls, v: int) -> int:
        if v not in YEAR_START_MONTHS:
            raise ValueError("A brand's year can start in January, April, July or October only.")
        return v


class BrandAnnualTargetSet(BaseModel):
    brand_id: uuid.UUID
    # The calendar year the brand's own year starts in.
    start_year: int = Field(..., ge=2000, le=2100)
    vendor_amount_lakhs: Decimal = Field(..., ge=0, max_digits=15, decimal_places=2)
    stretch_pct: Decimal = Field(Decimal("0"), ge=0, le=999.99, decimal_places=2)
    # The brand's own seasonal pattern; None = follow the SBU's (D25).
    pattern: SeasonalPattern | None = None


class BrandAnnualTargetQuarter(BaseModel):
    planning_period: str
    # What is saved in the brand's quarterly targets for that quarter
    # (brand_vendor_target), whether worked out from the year or typed in
    # before 2026-Q3 (D46a).
    saved_lakhs: Decimal | None
    # Typed by the GM for this quarter alone (D70, D71).
    set_by_hand: bool
    # Ended, or before 2026-Q3: its target can't be changed (D46a, D51).
    locked: bool
    # "Brands Billing to Cabio": the brand's own yearly figure split evenly,
    # shown only, never saved (D54, D68). None until the figure is entered.
    billing_lakhs: Decimal | None


class BrandAnnualTargetRow(BaseModel):
    """One brand on Brand Target Tracking for a calendar year (D43): its
    year starting in that calendar year, and its four quarters."""

    brand_id: uuid.UUID
    brand_name: str
    sbu_id: uuid.UUID
    year_start_month: int
    # A yearly figure in any year, not just start_year: the year start is
    # locked once one exists (D59).
    has_any_annual: bool
    start_year: int
    # None until the GM enters the brand's figure (D42).
    vendor_amount_lakhs: Decimal | None
    stretch_pct: Decimal | None
    stretched_lakhs: Decimal | None
    own_pattern: SeasonalPattern | None
    # The pattern its quarters are worked out with: its own, else its SBU's
    # for start_year; None if neither is set.
    effective_pattern: SeasonalPattern | None
    quarters: list[BrandAnnualTargetQuarter]


class SbuSeasonalPatternSet(SeasonalPattern):
    sbu_id: uuid.UUID
    year: int = Field(..., ge=2000, le=2100)


class SbuSeasonalPatternResponse(SeasonalPattern):
    model_config = ConfigDict(from_attributes=True)

    sbu_id: uuid.UUID
    year: int


class PersonQuarterTargetSet(BaseModel):
    """The brand figures are always required -- the total is their sum
    (Brand Targets per Person D1; Basheer, 2026-12-16: no total-only save)."""

    user_id: uuid.UUID
    planning_period: str
    brand_amounts: list[PersonBrandAmount]

    @field_validator("planning_period")
    @classmethod
    def validate_planning_period(cls, v: str) -> str:
        if not re.match(r"^\d{4}-Q[1-4]$", v):
            raise ValueError("planning_period must be in the form YYYY-Qn, e.g. 2026-Q3")
        return v


class PersonQuarterTargetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: uuid.UUID
    sbu_id: uuid.UUID
    planning_period: str
    target_amount_lakhs: Decimal
    brand_amounts: list[PersonBrandAmountResponse] = []


class TeamTargetPerson(BaseModel):
    user_id: uuid.UUID
    display_name: str
    role_name: str | None
    target_lakhs: Decimal | None
    # Empty for an older target saved as a total only (D11: "Not split by brand").
    brands: list[PersonBrandAmountResponse] = []


class TeamTargetsResponse(BaseModel):
    """Target & Coverage Planning's "Your target" line and Team targets
    panel for one quarter (D30, D33, D45, D57)."""

    planning_period: str
    sbu_id: uuid.UUID | None
    # The caller's own target; None if not set (or Admin/GM, who have none).
    own_target_lakhs: Decimal | None
    # The people who report to the caller in this SBU (Admin/GM: those with
    # no manager or who report to Admin/GM -- the top of each SBU).
    reports: list[TeamTargetPerson]
    reports_total_lakhs: Decimal
    # What the reports' total is checked against: the caller's own target,
    # or for Admin/GM the SBU target (the brands' total).
    compare_to_lakhs: Decimal | None
    # Brand Targets per Person D7, D26: the caller's own brand figures (not
    # for Admin/GM), and the brands the caller has to divide among the
    # reports -- their own brands, or for Admin/GM the SBU's active brands
    # with a Brand Target Tracking figure that quarter. Empty means the
    # caller can't set anyone's target yet (Remove still works).
    own_brands: list[PersonBrandAmountResponse] = []
    compare_to_brands: list[PersonBrandAmountResponse] = []
