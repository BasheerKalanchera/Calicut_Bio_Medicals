import { Fragment, useEffect, useRef, useState } from "react";
import { useQueries, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Alert,
  Box,
  Typography,
  Button,
  CircularProgress,
  IconButton,
  TextField,
  MenuItem,
  Chip,
  ToggleButton,
  ToggleButtonGroup,
} from "@mui/material";
import ChevronLeftIcon from "@mui/icons-material/ChevronLeft";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";
import KeyboardArrowDownIcon from "@mui/icons-material/KeyboardArrowDown";
import KeyboardArrowRightIcon from "@mui/icons-material/KeyboardArrowRight";
import FormModal from "../components/FormModal";
import SbuTargetBox, { AnnualSbuTargetCard } from "../components/SbuTargetBox";
import TeamTargetsPanel, { AnnualTeamTargetsCard } from "../components/TeamTargetsPanel";
import { AnnualMyTargetsCard, MyTargetCard } from "../components/MyTargetsCard";
import TargetPlanDetails from "../components/TargetPlanDetails";
import TargetPlanDialog from "../components/TargetPlanDialog";
import { repsBrandLines } from "../utils/brandPlan";
import ChipTabs from "../components/ChipTabs";
import { centerChip } from "../utils/centerChip";
import { useAuth } from "../contexts/AuthContext";
import { ApiError } from "../lib/api";
import { listSbus } from "../services/masterData";
import { listBrands } from "../services/catalogHierarchy";
import {
  listTargetPlans,
  listPendingApproval,
  listTeamTargets,
  getTargetRoster,
  getTeamTargets,
  approveTargetPlan,
  rejectTargetPlan,
} from "../services/targetPlanning";
import {
  getCurrentPlanningPeriod,
  shiftPlanningPeriod,
  getFiscalYearOfPeriod,
  getPlanningYearQuarters,
  formatFiscalYear,
  formatLakhs,
  formatPlanningPeriod,
} from "../utils/formatter";
import type { RosterStatus, TargetPlan, TargetPlanFocus, TargetPlanSbu, TargetPlanStatus, TargetRosterPerson, TargetRosterResponse } from "../types/targetPlanning";
import type { BrandResponse } from "../types/api-aliases";
import { asTree } from "../utils/reportingTree";
import TableOrCards, { TocCell, TocMessage, TocRow } from "../components/TableOrCards";

// Local stopgap type -- masterData.ts's listSbus returns Promise<unknown>
// today -- see docs/Backlog.md "Type the shared frontend service functions
// properly".
interface SbuOption { id: string; name: string }

// Sales Staff never sees the team-wide rollup section at all -- everyone
// else (SBU Manager/Area Manager/Admin/GM) does, scoped by RLS.
const ROLLUP_VISIBLE_ROLES = new Set(["Admin", "General Manager", "SBU Manager", "Area Manager"]);

// The SBU target (its brands' total, read-only): Admin, GM and an SBU
// Manager only -- matches /planning/sbu-targets (Annual Target Planning
// D26, D34: Area Managers see only their own target).
const SBU_TARGET_VIEW_ROLES = new Set(["Admin", "General Manager", "SBU Manager"]);

// Admin/GM have no quarterly target of their own (no one above them sets
// one, D45); they divide the SBU target instead (D62).
const COMPANY_WIDE_ROLES = new Set(["Admin", "General Manager"]);

// Admin is purely an oversight/approval account -- unlike GM, who sells
// personally alongside running the company (Basheer's call, 2026-09-17),
// Admin carries no personal sales quota, so "My Plans" and "My Targets"
// don't apply to them at all. This can't be derived from userProfile.sbu being null --
// GM's sbu is null for the exact same structural reason (no fixed home
// SBU) but GM *does* get this section -- it's a real, deliberate business
// exception, not a hierarchy generalization.
const NO_PERSONAL_TARGET_ROLES = new Set(["Admin"]);

// Every table on this screen is one card per row on a phone (TableOrCards);
// hiding the Hospitals column alone still left them too wide (Basheer,
// 2026-10-25). Cards get less padding on a phone to match.
const CARD_SX = { bgcolor: "background.paper", borderRadius: 2, p: { xs: 1.5, sm: 2.5 } };

const STATUS_LABEL: Record<TargetPlanStatus, string> = {
  DRAFT: "Draft",
  PENDING_APPROVAL: "Pending Approval",
  APPROVED: "Approved",
  REJECTED: "Rejected",
};
const STATUS_COLOR: Record<TargetPlanStatus, "default" | "warning" | "success" | "error"> = {
  DRAFT: "default",
  PENDING_APPROVAL: "warning",
  APPROVED: "success",
  REJECTED: "error",
};

function StatusChip({ status }: { status: TargetPlanStatus }) {
  return <Chip label={STATUS_LABEL[status]} color={STATUS_COLOR[status]} size="small" />;
}

// A roster row with no plan to show: nobody has started one, or it is
// someone else's draft (drafts are private to their owner).
function RosterStatusOnly({ status, nothingToPlan }: { status: RosterStatus; nothingToPlan?: boolean }) {
  // D16: the General Manager has passed the whole SBU target on.
  if (nothingToPlan && status === "NOT_STARTED") {
    return <Typography variant="body2" color="text.secondary">Nothing to plan — full target passed on</Typography>;
  }
  return status === "NOT_STARTED" ? (
    <Chip label="Not started" variant="outlined" size="small" />
  ) : (
    <StatusChip status={status} />
  );
}

// Beside a plan's amount (BR-PL-05): a revision waiting for approval notes
// the figure it replaces. A rejected plan counts nothing until it is sent
// again (Target Plan Fixes D10); if an earlier version was approved, that
// figure is shown as text only.
function previousApprovedNote(status: string, previous: string | number | null | undefined): string | null {
  if (previous == null) return null;
  const amount = formatLakhs(Number(previous));
  return status === "REJECTED" ? `Rejected — last approved ${amount}` : `was ${amount} approved`;
}

// A plan's amount cell -- the same note under it on every view, so a row
// showing a rejected ₹45 says it isn't counted, and what was approved before.
function PlanAmount({ amount, note }: { amount: string | number; note: string | null }) {
  return (
    <>
      {formatLakhs(Number(amount))}
      {note && (
        <Typography variant="caption" color="text.secondary" sx={{ display: "block" }}>
          {note}
        </Typography>
      )}
    </>
  );
}

// A plan's amount against the person's own target, in neutral words -- not a
// warning (Target Plan Fixes: Team Plans Target column).
function targetGapNote(amount: string | number, target: string | null): string | null {
  if (target === null) return null;
  const gap = Number(amount) - Number(target);
  if (Math.abs(gap) < 0.005) return "same as target";
  return `${formatLakhs(Math.abs(gap))} ${gap > 0 ? "above" : "below"} target`;
}

// D9: a manager's reps' plans added up against the manager's own team figure.
// Totals only; "Your" for the manager looking at their own plan.
function repsCheckText(who: string, repsTotal: string, teamAmount: string | null): string | null {
  if (teamAmount === null) return null;
  const gap = Number(repsTotal) - Number(teamAmount);
  const sum = `${who} reps' plans add up to ${formatLakhs(Number(repsTotal))}`;
  if (Math.abs(gap) < 0.005) return `${sum}, matching ${who === "Your" ? "your" : "the"} team figure of ${formatLakhs(Number(teamAmount))}`;
  return `${sum}, ${formatLakhs(Math.abs(gap))} ${gap < 0 ? "below" : "above"} ${who === "Your" ? "your" : "the"} team figure of ${formatLakhs(Number(teamAmount))}`;
}

// D6: one rep in the list under a manager who hasn't sent a figure --
// "Fahad ₹100 L approved", "Gopika ₹40 L waiting for approval".
function repLine(rep: TargetRosterPerson): string {
  const submitted = rep.plan_status === "PENDING_APPROVAL" || rep.plan_status === "APPROVED";
  const amount = submitted && rep.plan ? ` ${formatLakhs(Number(rep.plan.target_amount_lakhs))}` : "";
  const state: Record<RosterStatus, string> = {
    NOT_STARTED: "not started",
    DRAFT: "draft",
    PENDING_APPROVAL: "waiting for approval",
    APPROVED: "approved",
    REJECTED: "rejected",
  };
  return `${rep.display_name}${amount} ${state[rep.plan_status]}`;
}

// Under a plan that isn't added to the total. The manager's name is missing
// for someone who has left the team, or whose manager has.
function notAddedText(managerName: string | null): string {
  return managerName ? `included in ${managerName}'s figure` : "not counted separately";
}

// What one of my own plans adds to my totals. In My Plans this is the plan's
// own figure -- a waiting or approved plan; a draft or rejected plan counts
// nothing (Target Plan Fixes D10). Team Plans may leave a rep's plan out of the
// totals when their manager's figure counts instead (D5; roster `counts`).
function countedLakhs(t: TargetPlan): number {
  if (t.status === "PENDING_APPROVAL" || t.status === "APPROVED") return Number(t.target_amount_lakhs);
  return 0;
}

// A resolved decision (Approved/Rejected) can carry the approver's note --
// shown right under the chip so it isn't stored but invisible.
//
// sbuHasBrands: flags a target that predates Brand-Level Target Planning
// (or otherwise has no split) once its SBU has an active brand -- splitting
// is mandatory going forward, but existing targets from before 2026-09-23
// were grandfathered in rather than retroactively blocked (Basheer's call).
// This is the visible nudge back to the owner to go revise and split it.
function StatusWithNote({ target, sbuHasBrands }: { target: TargetPlan; sbuHasBrands: boolean }) {
  return (
    <Box sx={{ display: "flex", flexWrap: "wrap", gap: 0.5 }}>
      <StatusChip status={target.status} />
      {sbuHasBrands && target.brand_splits.length === 0 && (
        <Chip label="Needs Brand Split" color="warning" variant="outlined" size="small" />
      )}
      {target.decision_note && (
        <Typography variant="caption" color="text.secondary" sx={{ display: "block", width: "100%" }}>
          {target.decision_note}
        </Typography>
      )}
    </Box>
  );
}

// Chevron that opens a plan row's hospital/brand detail underneath it.
function ExpandToggle({ open, onClick }: { open: boolean; onClick: () => void }) {
  return (
    <IconButton size="small" onClick={onClick} aria-expanded={open} aria-label={open ? "Hide plan details" : "Show plan details"}>
      {open ? <KeyboardArrowDownIcon fontSize="small" /> : <KeyboardArrowRightIcon fontSize="small" />}
    </IconButton>
  );
}

// Hospital count is counted live from the plan's rows, not stored.
function customerCount(t: TargetPlan): string {
  return t.accounts.length === 0 ? "—" : String(t.accounts.length);
}

// One person's target amounts across a fiscal year's 4 quarters -- the
// team rollup's per-rep grouping (Group H's "grouped rows" layout).
interface AnnualPerson {
  user_id: string;
  display_name: string;
  // Who they report to and whether they are still on the team, from the
  // roster, so the list is a tree as in the Quarter view (Tabs plan D18).
  manager_id: string | null;
  on_team: boolean;
  total: number;
  byQuarter: Record<string, TargetPlan | undefined>;
}

// "My Plans" grouped by SBU -- almost everyone belongs to exactly one SBU
// (so this collapses to a single block), but Admin/GM belong to none and
// may set a target in each, since they sell across every SBU personally.
interface AnnualSbuBlock {
  sbu: TargetPlanSbu;
  total: number;
  byQuarter: Record<string, TargetPlan | undefined>;
}

// One tab per section (Target-Coverage-Planning-Tabs plan D2, D17).
type PlanTabId = "approval" | "my-targets" | "my-plans" | "team-targets" | "team-plans";

export default function TargetPlanningScreen({
  initialFocus = null,
  isActive = true,
}: {
  // Set when a plan notification was clicked: open on that plan's quarter
  // and SBU with its row open (Annual Target Planning D21), on the tab that
  // holds the plan (Tabs plan D5, D7). "submitted" is the manager's
  // notification; "decided" is the owner's approved/rejected one.
  initialFocus?: TargetPlanFocus | null;
  // The screen stays mounted when another is open; the tab goes back to the
  // opening tab whenever it is left (Tabs plan D10).
  isActive?: boolean;
} = {}) {
  const { userProfile } = useAuth();
  const queryClient = useQueryClient();
  const roleName: string | undefined = userProfile?.role_name;
  const showRollup = !!roleName && ROLLUP_VISIBLE_ROLES.has(roleName);
  const showMyTarget = !roleName || !NO_PERSONAL_TARGET_ROLES.has(roleName);
  // Data-driven, not role-driven: whoever has no fixed home SBU (today,
  // that's Admin/GM -- they oversee every SBU rather than belonging to
  // one) needs to choose which SBU a target/rollup applies to. Anyone with
  // a real home SBU never sees a picker at all.
  const needsSbuChoice = !userProfile?.sbu;
  const isCompanyWide = !!roleName && COMPANY_WIDE_ROLES.has(roleName);

  const [viewMode, setViewMode] = useState<"quarterly" | "annual">("quarterly");
  const [period, setPeriod] = useState(() => initialFocus?.period ?? getCurrentPlanningPeriod());
  const [selectedSbuId, setSelectedSbuId] = useState<string | null>(() => (needsSbuChoice ? initialFocus?.sbuId ?? null : null));
  // The plan dialog mounts only while this is set, so each opening starts
  // fresh from the chosen target (Frontend Standards 6.2).
  const [planDialog, setPlanDialog] = useState<{ period: string; sbuId: string; existing: TargetPlan | null } | null>(null);
  const [decision, setDecision] = useState<{ targetPlan: TargetPlan; status: "APPROVED" | "REJECTED" } | null>(null);
  const [noteInput, setNoteInput] = useState("");
  // Set when an approve/reject was refused because the plan changed (or was
  // already decided) after the approver opened it -- BR-PL-08.
  const [staleNotice, setStaleNotice] = useState<string | null>(null);
  // Plan rows (approval queue and team list) whose detail panel is open.
  const [expanded, setExpanded] = useState<Set<string>>(() => new Set(initialFocus ? [initialFocus.planId] : []));
  const toggleExpanded = (id: string) =>
    setExpanded((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });

  const fyStartYear = getFiscalYearOfPeriod(period);
  const yearQuarters = getPlanningYearQuarters(fyStartYear);
  const isAnnual = viewMode === "annual";
  const periodLabel = isAnnual ? formatFiscalYear(fyStartYear) : formatPlanningPeriod(period);

  const { data: sbus = [], isError: sbusFailed } = useQuery({
    queryKey: ["sbus"],
    queryFn: () => listSbus() as Promise<SbuOption[]>,
    enabled: needsSbuChoice,
  });

  // The SBU(s) relevant to "my own" targets -- one's own home SBU for
  // almost everyone, or every SBU in the org for whoever has none.
  const mySbus: TargetPlanSbu[] = userProfile?.sbu ? [userProfile.sbu] : sbus;

  // Admin/GM must pick an SBU explicitly for the rollup below (no natural
  // default) -- derived from the loaded list rather than an effect,
  // defaulting to the first one until the user picks a different one.
  const rollupSbuId = needsSbuChoice ? (selectedSbuId ?? sbus[0]?.id ?? null) : userProfile?.sbu?.id ?? null;
  // My Targets (D17): one's own SBU's target, or for the GM -- who has none --
  // the chosen SBU's, headed with its name.
  const myTargetSbuId = isCompanyWide ? rollupSbuId : userProfile?.sbu?.id ?? null;
  const rollupSbuName = sbus.find((s) => s.id === rollupSbuId)?.name ?? null;

  // Drives the "Needs Brand Split" nudge below -- a target is flagged once
  // its SBU has an active brand, regardless of whether the target itself
  // predates the feature. One brand-list fetch per SBU shown (mySbus is at
  // most 2 today -- everyone else has a single home SBU).
  const mySbuBrandQueries = useQueries({
    queries: mySbus.map((sbu) => ({
      queryKey: ["brands", sbu.id],
      queryFn: () => listBrands(sbu.id) as Promise<BrandResponse[]>,
    })),
  });
  const mySbuHasBrands = new Set(
    mySbus.filter((_sbu, i) => (mySbuBrandQueries[i]?.data ?? []).length > 0).map((s) => s.id),
  );

  const { data: rollupSbuBrands = [] } = useQuery({
    queryKey: ["brands", rollupSbuId],
    queryFn: () => listBrands(rollupSbuId as string) as Promise<BrandResponse[]>,
    enabled: showRollup && !!rollupSbuId,
  });
  const rollupSbuHasBrands = rollupSbuBrands.length > 0;

  const { data: myTargets = [] } = useQuery({
    queryKey: ["target-plans", "mine"],
    queryFn: listTargetPlans,
    enabled: showMyTarget,
  });

  // Admin/GM's SBU choice applies to My Plans too: only the chosen SBU's row
  // (Tabs plan D13). Everyone else sees all of their own SBUs, as before.
  const planSbus: TargetPlanSbu[] = showRollup && needsSbuChoice && rollupSbuId ? mySbus.filter((s) => s.id === rollupSbuId) : mySbus;
  const planSbuIds = new Set(planSbus.map((s) => s.id));

  const myPeriodTargets = myTargets.filter((t) => t.planning_period === period && planSbuIds.has(t.sbu_id));
  const mySbuIdsWithTarget = new Set(myPeriodTargets.map((t) => t.sbu_id));
  const myAvailableSbus = planSbus.filter((s) => !mySbuIdsWithTarget.has(s.id));
  const myPeriodTotal = myPeriodTargets.reduce((sum, t) => sum + countedLakhs(t), 0);

  const myAnnualBySbu: AnnualSbuBlock[] = planSbus.map((sbu) => {
    const byQuarter: Record<string, TargetPlan | undefined> = {};
    let total = 0;
    for (const q of yearQuarters) {
      const t = myTargets.find((x) => x.sbu_id === sbu.id && x.planning_period === q);
      byQuarter[q] = t;
      total += t ? countedLakhs(t) : 0;
    }
    return { sbu, total, byQuarter };
  });
  const myAnnualGrandTotal = myAnnualBySbu.reduce((sum, b) => sum + b.total, 0);

  const { data: pendingAll = [], isSuccess: pendingLoaded, isError: pendingFailed, isFetching: pendingFetching, refetch: refetchPending } = useQuery({
    queryKey: ["target-plans", "pending-approval"],
    queryFn: listPendingApproval,
    // A manager often leaves this screen open; without polling, a newly
    // submitted plan only appeared after a reload or window refocus.
    refetchInterval: 60_000,
  });
  // The server sends every plan waiting for this approver, in any period and
  // SBU. The list and its tab count show only the chosen period (the year,
  // in Annual view) and, for Admin/GM, the chosen SBU (Tabs plan D12); the
  // rest are counted under the list so nothing is hidden.
  const pendingApproval = pendingAll.filter(
    (t) =>
      (isAnnual ? yearQuarters.includes(t.planning_period) : t.planning_period === period) &&
      (!(showRollup && needsSbuChoice) || t.sbu_id === rollupSbuId),
  );
  const pendingElsewhere = pendingAll.length - pendingApproval.length;

  // Quarter view: everyone in the viewer's scope, plan or not, and the same
  // total the Target vs Actuals card shows (Target-Coverage-Roster plan).
  const { data: roster, isError: rosterFailed } = useQuery({
    queryKey: ["target-plans", "roster", rollupSbuId, period],
    queryFn: () => getTargetRoster(rollupSbuId as string, period),
    enabled: showRollup && !isAnnual && !!rollupSbuId,
  });
  // Team members as a tree by reporting line (D76); former members stay a
  // flat group after them.
  const rosterRows = roster
    ? [
        ...asTree(roster.people.filter((p) => p.on_team)),
        ...roster.people.filter((p) => !p.on_team).map((person) => ({ person, depth: 0, managerName: null })),
      ]
    : [];
  // D9: when the viewer is the manager, their reps' plans against their own
  // "My team" figure, as one line above the list.
  const myRosterRow = roster?.people.find((p) => p.user_id === userProfile?.id && p.reps_total_lakhs !== null);
  // D16: the General Manager who has passed the whole SBU target on has
  // nothing to plan, so My Plans offers no Plan button for that quarter.
  const nothingToPlanIn = (quarterRoster: TargetRosterResponse | undefined) =>
    quarterRoster?.people.some((p) => p.user_id === userProfile?.id && p.nothing_to_plan) ?? false;
  const myRepsCheck =
    myRosterRow && myRosterRow.reps_total_lakhs !== null
      ? repsCheckText("Your", myRosterRow.reps_total_lakhs, myRosterRow.plan?.team_amount_lakhs ?? null)
      : null;
  // D17: the brands behind that line where they differ.
  const myBrandLines = myRosterRow?.plan
    ? repsBrandLines("your", myRosterRow.reps_brand_totals, myRosterRow.plan.brand_splits)
    : [];

  // Annual rollup has no dedicated backend endpoint (Target-Planning-
  // Implementation-Plan.md's decision #3: "computed on read, not stored")
  // -- fires the existing per-quarter team-targets call 4x in parallel and
  // merges client-side, grouped per rep.
  const annualTeamQueries = useQueries({
    queries: yearQuarters.map((q) => ({
      queryKey: ["target-plans", "team", rollupSbuId, q],
      queryFn: () => listTeamTargets(rollupSbuId as string, q),
      enabled: showRollup && isAnnual && !!rollupSbuId,
    })),
  });
  // The totals come from the quarter rosters, so each quarter counts exactly
  // as the Quarter view and the Target vs Actuals card do: no drafts, and a
  // rejected plan counts nothing (Target Plan Fixes D10).
  // The per-quarter rows below still show each plan as filed.
  const annualRosterQueries = useQueries({
    queries: yearQuarters.map((q) => ({
      queryKey: ["target-plans", "roster", rollupSbuId, q],
      queryFn: () => getTargetRoster(rollupSbuId as string, q),
      enabled: showRollup && isAnnual && !!rollupSbuId,
    })),
  });
  // The Annual view needs every quarter: with one missing, the list and the
  // total would be silently short.
  const annualQueries = [...annualRosterQueries, ...annualTeamQueries];
  // With no SBU list there is no SBU to ask about: those requests stay
  // switched off and would read as loading for ever.
  const annualFailed = (sbusFailed && !rollupSbuId) || annualQueries.some((q) => q.isError && !q.data);
  const annualLoading = annualQueries.some((q) => q.isPending);
  // A person's own row shows their own plans (waiting or approved), even a
  // rep's under a manager; the grand total below is the rosters' and follows
  // the counting rule (D5). Reps whose plan isn't added are noted on their row.
  const notAddedUsers = new Set<string>();
  for (const q of annualRosterQueries) {
    for (const p of q.data?.people ?? []) {
      if (!p.counts) notAddedUsers.add(p.user_id);
    }
  }
  const teamAnnualByUser = new Map<string, AnnualPerson>();
  // Everyone on the roster is listed, as in the Quarter view, even with no plan
  // in any quarter: "Not set" each quarter, total 0 (Tabs plan D18). The
  // latest quarter's roster decides who reports to whom.
  for (const q of [...annualRosterQueries].reverse()) {
    for (const p of q.data?.people ?? []) {
      if (!teamAnnualByUser.has(p.user_id)) {
        teamAnnualByUser.set(p.user_id, {
          user_id: p.user_id,
          display_name: p.display_name,
          manager_id: p.manager_id,
          on_team: p.on_team,
          total: 0,
          byQuarter: {},
        });
      }
    }
  }
  // Only the rosters decide who is listed: a plan outside them (visible to
  // the viewer but not in any total) would show a row the total leaves out.
  for (const q of annualTeamQueries) {
    for (const t of q.data ?? []) {
      const person = teamAnnualByUser.get(t.user_id);
      if (!person) continue;
      person.byQuarter[t.planning_period] = t;
      person.total += countedLakhs(t);
    }
  }
  // As the Quarter view: a tree by reporting line, each level by name, and
  // former members last (D76).
  const teamAnnualList = Array.from(teamAnnualByUser.values()).sort((a, b) => a.display_name.localeCompare(b.display_name));
  const teamAnnualRows = [
    ...asTree(teamAnnualList.filter((p) => p.on_team)),
    ...teamAnnualList.filter((p) => !p.on_team).map((person) => ({ person, depth: 0, managerName: null })),
  ];
  const annualRollupTotal = annualRosterQueries.reduce((sum, q) => sum + Number(q.data?.total_lakhs ?? 0), 0);

  // --- Tabs (Target-Coverage-Planning-Tabs plan D2-D10) ---
  // Team Targets is hidden when it would be empty: the viewer can't see the
  // SBU target and no one reports to them (D9). The same requests as the
  // Team Targets card's own, so they are fetched once.
  const teamTargetQueries = useQueries({
    queries: (isAnnual ? yearQuarters : [period]).map((q) => ({
      queryKey: ["planning", "team-targets", rollupSbuId, q],
      queryFn: () => getTeamTargets(rollupSbuId as string, q),
      enabled: showRollup && !!rollupSbuId,
    })),
  });
  const canSeeSbuTarget = !!roleName && SBU_TARGET_VIEW_ROLES.has(roleName);
  const [chosenTab, setChosenTab] = useState<PlanTabId | null>(null);
  // While another quarter's team is still loading, the tab stays if it is the
  // one open -- otherwise it would vanish and the screen would jump away and
  // back on every arrow press.
  const teamTargetsLoading = chosenTab === "team-targets" && teamTargetQueries.some((q) => q.isPending);
  const hasTeamTargets = canSeeSbuTarget || teamTargetsLoading || teamTargetQueries.some((q) => (q.data?.reports.length ?? 0) > 0);
  const showTeamTargetsTab = showRollup && !!rollupSbuId && hasTeamTargets;

  // Order as D17: Needs Your Approval, My Targets, My Plans, Team Targets,
  // Team Plans.
  const tabs: { id: PlanTabId; label: string }[] = [];
  if (showRollup) {
    tabs.push({ id: "approval", label: pendingApproval.length > 0 ? `Needs Your Approval (${pendingApproval.length})` : "Needs Your Approval" });
  }
  if (showMyTarget) {
    tabs.push({ id: "my-targets", label: "My Targets" });
    tabs.push({ id: "my-plans", label: "My Plans" });
  }
  if (showRollup) {
    if (showTeamTargetsTab) tabs.push({ id: "team-targets", label: "Team Targets" });
    tabs.push({ id: "team-plans", label: "Team Plans" });
  }

  // The opening tab is worked out once the approval list has loaded (D4,
  // D5, D7) and then kept, so a plan arriving while the screen is open does
  // not move the manager to another tab.
  const [focus, setFocus] = useState(initialFocus);
  const [openingTab, setOpeningTab] = useState<PlanTabId | null>(null);
  // A "plan submitted" click: is that plan still waiting? null until the
  // freshly loaded list has answered (Tabs plan D7).
  const [stillWaiting, setStillWaiting] = useState<boolean | null>(null);
  // A failed approval list must not leave the screen blank: open as if
  // nothing were waiting.
  const approvalListReady = (pendingLoaded || pendingFailed) && !pendingFetching;
  // A "plan submitted" click does not use the list in memory, which may be up
  // to 30 seconds old and not yet hold that plan: it waits for the refresh
  // below and opens by that answer instead.
  const openingReady = focus?.kind === "target" ? true : focus?.kind === "submitted" ? stillWaiting !== null : approvalListReady;
  if (isActive && openingTab === null && (!showRollup || openingReady)) {
    let opening: PlanTabId;
    // Nothing waiting: My Plans, or Team Plans for Admin, who has no plans of
    // their own (D17).
    const quietTab: PlanTabId = showMyTarget ? "my-plans" : "team-plans";
    // A "your target was set/changed/removed" click: My Targets (D28).
    if (focus?.kind === "target" && showMyTarget) opening = "my-targets";
    else if (!showRollup) opening = "my-plans";
    else if (focus?.kind === "decided") opening = quietTab;
    // Already approved or rejected by the time it is clicked: Team Plans, with
    // that plan opened up (D7).
    else if (focus) opening = stillWaiting ? "approval" : "team-plans";
    // Anything waiting for this approver, in any period or SBU (Tabs plan
    // D15), so a plan in another quarter is not missed; the tab itself
    // says how many are waiting elsewhere.
    else opening = pendingAll.length > 0 ? "approval" : quietTab;
    setOpeningTab(opening);
  }
  const [wasActive, setWasActive] = useState(isActive);
  if (isActive !== wasActive) {
    setWasActive(isActive);
    if (!isActive) {
      setOpeningTab(null);
      setChosenTab(null);
      setFocus(null);
      setStillWaiting(null);
    }
  }
  const submittedPlanId = isActive && showRollup && focus?.kind === "submitted" ? focus.planId : null;
  useEffect(() => {
    if (!submittedPlanId) return;
    let cancelled = false;
    // If the list cannot be loaded, open the approval tab as before.
    void refetchPending().then((r) => {
      if (!cancelled) setStillWaiting(r.isError ? true : (r.data ?? []).some((p) => p.id === submittedPlanId));
    });
    return () => {
      cancelled = true;
    };
  }, [submittedPlanId, refetchPending]);
  // A tab that has gone (Team Targets in a quarter with no team) falls back
  // to the opening tab.
  const wanted = chosenTab ?? openingTab;
  const activeTab: PlanTabId | null = wanted && tabs.some((t) => t.id === wanted) ? wanted : openingTab;

  const tabBarRef = useRef<HTMLDivElement>(null);
  const showTabBar = tabs.length > 1 && activeTab !== null;
  useEffect(() => {
    if (!showTabBar || !activeTab) return;
    const timer = setTimeout(() => centerChip(tabBarRef.current, activeTab), 50);
    return () => clearTimeout(timer);
  }, [showTabBar, activeTab]);

  const invalidateAll = () => {
    queryClient.invalidateQueries({ queryKey: ["target-plans"] });
    // The Insights Dashboard's Target vs Actuals card shows plan statuses too.
    queryClient.invalidateQueries({ queryKey: ["planning", "target-vs-actuals"] });
    // Brand Target Tracking's Team committed adds up the same plans.
    queryClient.invalidateQueries({ queryKey: ["brand-rollups"] });
  };

  const openTargetDialog = (quarterPeriod: string, existing: TargetPlan | null, sbuId: string) => {
    setPlanDialog({ period: quarterPeriod, sbuId, existing });
  };

  const openDecision = (targetPlan: TargetPlan, status: "APPROVED" | "REJECTED") => {
    setNoteInput("");
    setDecision({ targetPlan, status });
  };

  const handleDecision = async () => {
    if (!decision) return;
    // The server refuses (409) unless this is still the version on screen.
    const body = {
      status: decision.status,
      note: noteInput.trim() || null,
      expected_updated_at: decision.targetPlan.updated_at,
    };
    setStaleNotice(null);
    try {
      if (decision.status === "APPROVED") {
        await approveTargetPlan(decision.targetPlan.id, body);
      } else {
        await rejectTargetPlan(decision.targetPlan.id, body);
      }
    } catch (err) {
      if (!(err instanceof ApiError && err.status === 409)) throw err;
      // Returning normally closes the dialog; the refetch below brings in
      // the latest version for the approver to review again.
      setStaleNotice(err.message);
    }
    invalidateAll();
  };

  return (
    <Box sx={{ height: "100%", overflow: "hidden", display: "flex", flexDirection: "column" }}>
      {/* Fixed: period picker + Quarterly/Annual toggle — do not scroll */}
      <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 1.5, flexShrink: 0, px: 3, pt: 3, pb: 2 }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
          <IconButton
            size="small"
            onClick={() => setPeriod((p) => shiftPlanningPeriod(p, isAnnual ? -4 : -1))}
            title={isAnnual ? "Previous fiscal year" : "Previous quarter"}
            aria-label={isAnnual ? "Previous fiscal year" : "Previous quarter"}
          >
            <ChevronLeftIcon fontSize="small" />
          </IconButton>
          <Typography sx={{ fontWeight: 700, minWidth: "6rem", textAlign: "center" }}>{periodLabel}</Typography>
          <IconButton
            size="small"
            onClick={() => setPeriod((p) => shiftPlanningPeriod(p, isAnnual ? 4 : 1))}
            title={isAnnual ? "Next fiscal year" : "Next quarter"}
            aria-label={isAnnual ? "Next fiscal year" : "Next quarter"}
          >
            <ChevronRightIcon fontSize="small" />
          </IconButton>
        </Box>
        <Box sx={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 1.5 }}>
          {/* Admin/GM's SBU choice, for every tab (D75, Tabs plan D8, D13). */}
          {showRollup && needsSbuChoice && (
            <TextField
              select
              size="small"
              label="SBU"
              value={rollupSbuId ?? ""}
              onChange={(e) => setSelectedSbuId(e.target.value)}
              sx={{ minWidth: "12rem", bgcolor: "background.paper" }}
            >
              {sbus.map((s) => (
                <MenuItem key={s.id} value={s.id}>{s.name}</MenuItem>
              ))}
            </TextField>
          )}
          <ToggleButtonGroup
            size="small"
            exclusive
            value={viewMode}
            onChange={(_e, v) => { if (v) setViewMode(v); }}
          >
            <ToggleButton value="quarterly">Quarterly</ToggleButton>
            <ToggleButton value="annual">Annual</ToggleButton>
          </ToggleButtonGroup>
        </Box>
      </Box>

      {/* One tab per section; a rep has two (My Targets, My Plans), so the bar shows (D17). */}
      {showTabBar && activeTab && <ChipTabs tabs={tabs} value={activeTab} onChange={setChosenTab} barRef={tabBarRef} />}

      {/* Scrollable content -- keyed on the tab so each opens at its top. */}
      <Box key={activeTab ?? "loading"} sx={{ flex: 1, overflowY: "auto", minHeight: 0, px: { xs: 1.5, sm: 3 }, pb: 3, display: "flex", flexDirection: "column", gap: 3 }}>
        {activeTab === null && showRollup && (
          <Box sx={{ display: "flex", justifyContent: "center", py: 4 }}>
            <CircularProgress size={28} />
          </Box>
        )}
        {/* The target, apart from the plan (D17). The GM has none of their own,
            so the GM's card is the chosen SBU's target. */}
        {activeTab === "my-targets" && showMyTarget && !myTargetSbuId && isCompanyWide && (
          <Box sx={{ display: "flex", justifyContent: "center", py: 4 }}>
            <CircularProgress size={28} />
          </Box>
        )}
        {activeTab === "my-targets" && showMyTarget && myTargetSbuId && (
          <Box sx={CARD_SX}>
            {isAnnual ? (
              <AnnualMyTargetsCard
                key={`my-targets-${myTargetSbuId}-${fyStartYear}`}
                sbuId={myTargetSbuId}
                sbuName={rollupSbuName}
                quarters={yearQuarters}
                yearLabel={periodLabel}
                companyWide={isCompanyWide}
              />
            ) : (
              <MyTargetCard key={`my-target-${myTargetSbuId}-${period}`} sbuId={myTargetSbuId} sbuName={rollupSbuName} period={period} companyWide={isCompanyWide} />
            )}
          </Box>
        )}

        {activeTab === "my-plans" && showMyTarget && (
        <Box sx={CARD_SX}>
          <Typography variant="h6" sx={{ fontWeight: 700, mb: 1.5 }}>{isAnnual ? "My Plans" : "My Plan"}</Typography>
          {!isAnnual ? (
            <>
              {planSbus.length > 1 && (
                <Typography sx={{ mb: 1.5 }}>
                  Total across SBUs: <strong>{formatLakhs(myPeriodTotal)}</strong>
                </Typography>
              )}
              <TableOrCards columns={[{ label: "SBU" }, { label: "Amount" }, { label: "Status" }, { label: "Actions", align: "right" }]}>
                {myPeriodTargets.map((t) => (
                  <TocRow key={t.id}>
                    <TocCell title>{t.sbu.name}</TocCell>
                    <TocCell label="Amount">
                      <PlanAmount amount={t.target_amount_lakhs} note={previousApprovedNote(t.status, t.previous_approved_total_lakhs)} />
                    </TocCell>
                    <TocCell label="Status"><StatusWithNote target={t} sbuHasBrands={mySbuHasBrands.has(t.sbu_id)} /></TocCell>
                    <TocCell action align="right">
                      <Button size="small" onClick={() => openTargetDialog(period, t, t.sbu_id)}>{t.status === "DRAFT" ? "Continue" : "Revise"}</Button>
                    </TocCell>
                  </TocRow>
                ))}
                {myAvailableSbus.map((sbu) => (
                  <TocRow key={sbu.id}>
                    <TocCell title>{sbu.name}</TocCell>
                    <TocCell colSpan={2}>
                      {sbu.id === rollupSbuId && nothingToPlanIn(roster) ? (
                        <Typography color="text.secondary">Nothing to plan — full target passed on</Typography>
                      ) : (
                        <Typography color="text.secondary">No plan set for {formatPlanningPeriod(period)} yet.</Typography>
                      )}
                    </TocCell>
                    <TocCell action align="right">
                      {!(sbu.id === rollupSbuId && nothingToPlanIn(roster)) && (
                        <Button size="small" variant="contained" onClick={() => openTargetDialog(period, null, sbu.id)}>Plan</Button>
                      )}
                    </TocCell>
                  </TocRow>
                ))}
              </TableOrCards>
            </>
          ) : (
            <>
              {myAnnualBySbu.length > 1 && (
                <Typography sx={{ mb: 1.5 }}>
                  Grand Total across SBUs: <strong>{formatLakhs(myAnnualGrandTotal)}</strong>
                </Typography>
              )}
              {/* On a phone each SBU is one card with its quarters inside. */}
              <TableOrCards columns={[{ label: "SBU / Quarter" }, { label: "Amount" }, { label: "Status" }, { label: "Actions", align: "right" }]}>
                {myAnnualBySbu.map((block) => (
                  <TocRow
                    key={block.sbu.id}
                    total
                    subRows={yearQuarters.map((q) => {
                      const t = block.byQuarter[q];
                      const nothingToPlan = !t && block.sbu.id === rollupSbuId && nothingToPlanIn(annualRosterQueries[yearQuarters.indexOf(q)]?.data);
                      return (
                        <TocRow key={`${block.sbu.id}-${q}`}>
                          <TocCell title sx={{ pl: { sm: 3 }, color: "text.secondary" }}>{formatPlanningPeriod(q)}</TocCell>
                          <TocCell label="Amount">
                            {t ? <PlanAmount amount={t.target_amount_lakhs} note={previousApprovedNote(t.status, t.previous_approved_total_lakhs)} /> : "—"}
                          </TocCell>
                          <TocCell label="Status">
                            {t ? <StatusWithNote target={t} sbuHasBrands={mySbuHasBrands.has(block.sbu.id)} /> : <Typography color="text.secondary" variant="body2">{nothingToPlan ? "Nothing to plan — full target passed on" : "Not set"}</Typography>}
                          </TocCell>
                          <TocCell action align="right">
                            {/* "Plan" is the same filled button as in the Quarter view (D17). */}
                            {!nothingToPlan && (
                              <Button size="small" variant={t ? "text" : "contained"} onClick={() => openTargetDialog(q, t ?? null, block.sbu.id)}>{!t ? "Plan" : t.status === "DRAFT" ? "Continue" : "Revise"}</Button>
                            )}
                          </TocCell>
                        </TocRow>
                      );
                    })}
                  >
                    <TocCell title>{block.sbu.name} — Annual Total</TocCell>
                    <TocCell label="Total">{formatLakhs(block.total)}</TocCell>
                    <TocCell phone={false} />
                    <TocCell phone={false} align="right" />
                  </TocRow>
                ))}
              </TableOrCards>
            </>
          )}
        </Box>
        )}

        {activeTab === "approval" && staleNotice && (
          <Alert severity="warning" onClose={() => setStaleNotice(null)}>
            {staleNotice}
          </Alert>
        )}

        {activeTab === "approval" && (
          <Box sx={CARD_SX}>
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 1.5 }}>Needs Your Approval</Typography>
            {pendingApproval.length === 0 ? (
              <Typography color="text.secondary">
                {pendingElsewhere > 0 ? `Nothing waiting for your approval in ${periodLabel}` : "Nothing waiting for your approval"}
              </Typography>
            ) : (
            <TableOrCards
              columns={[{ toggle: true }, { label: "Rep" }, { label: "Period" }, { label: "Customers", align: "right" }, { label: "Amount" }, { label: "Actions", align: "right" }]}
            >
              {pendingApproval.map((t) => {
                const open = expanded.has(t.id);
                const wasApproved = t.previous_approved_total_lakhs != null ? Number(t.previous_approved_total_lakhs) : null;
                const belowApproved = wasApproved !== null && Number(t.target_amount_lakhs) < wasApproved;
                return (
                  <TocRow key={t.id} detail={open && <TargetPlanDetails target={t} />}>
                    <TocCell toggle>
                      <ExpandToggle open={open} onClick={() => toggleExpanded(t.id)} />
                    </TocCell>
                    <TocCell title>
                      {t.user.display_name}
                      {/* Approval queue only: the note outlives the approval,
                          so in the team list this tag would never go away. */}
                      {t.change_note && <Chip label="Revised" variant="outlined" size="small" sx={{ ml: 0.5 }} />}
                    </TocCell>
                    <TocCell label="Period">{formatPlanningPeriod(t.planning_period)}</TocCell>
                    <TocCell label="Customers" align="right">{customerCount(t)}</TocCell>
                    <TocCell label="Amount">
                      <Box component="span" sx={belowApproved ? { color: "warning.main", fontWeight: 700 } : undefined}>
                        {formatLakhs(Number(t.target_amount_lakhs))}
                      </Box>
                      {wasApproved !== null && (
                        <Typography component="span" variant="body2" sx={{ color: belowApproved ? "warning.main" : "text.secondary" }}>
                          {" "}(was {formatLakhs(wasApproved)})
                        </Typography>
                      )}
                    </TocCell>
                    {/* Below the lines on a phone: two buttons beside a name don't fit. */}
                    <TocCell align="right">
                      <Box sx={{ display: "flex", justifyContent: { xs: "flex-start", sm: "flex-end" }, ml: { xs: -1, sm: 0 } }}>
                        <Button size="small" color="success" onClick={() => openDecision(t, "APPROVED")}>Approve</Button>
                        <Button size="small" color="error" onClick={() => openDecision(t, "REJECTED")}>Reject</Button>
                      </Box>
                    </TocCell>
                  </TocRow>
                );
              })}
            </TableOrCards>
            )}
            {pendingElsewhere > 0 && (
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1.5 }}>
                {pendingElsewhere} more waiting in {pendingElsewhere === 1 ? "another" : "other"}{" "}
                {needsSbuChoice ? (pendingElsewhere === 1 ? "period or SBU" : "periods or SBUs") : pendingElsewhere === 1 ? "period" : "periods"}
              </Typography>
            )}
          </Box>
        )}

        {/* Its own card, above Team Targets (D75). */}
        {activeTab === "team-targets" && showRollup && rollupSbuId && canSeeSbuTarget && (isAnnual ? (
          <AnnualSbuTargetCard key={`sbu-target-${rollupSbuId}-${fyStartYear}`} sbuId={rollupSbuId} quarters={yearQuarters} yearLabel={periodLabel} />
        ) : (
          <SbuTargetBox sbuId={rollupSbuId} period={period} />
        ))}

        {/* Its own card, above Team Plans (D75); hidden when no one reports to the viewer. */}
        {activeTab === "team-targets" && showRollup && rollupSbuId && (isAnnual ? (
          <AnnualTeamTargetsCard
            key={`team-targets-${rollupSbuId}-${fyStartYear}`}
            sbuId={rollupSbuId}
            quarters={yearQuarters}
            yearLabel={periodLabel}
            isCompanyWide={isCompanyWide}
          />
        ) : (
          <TeamTargetsPanel key={`team-targets-${rollupSbuId}-${period}`} sbuId={rollupSbuId} period={period} isCompanyWide={isCompanyWide} isAdmin={roleName === "Admin"} />
        ))}

        {activeTab === "team-plans" && showRollup && (
          <Box sx={CARD_SX}>
            <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 1, mb: 1.5 }}>
              {/* The SBU target and team targets have their own cards above (D75). */}
              <Typography variant="h6" sx={{ fontWeight: 700 }}>Team Plans</Typography>
            </Box>

            {!isAnnual ? (
              <>
                {roster && (
                  <Typography sx={{ mb: 1.5 }}>
                    Total: <strong>{formatLakhs(Number(roster.total_lakhs))}</strong>
                    {roster.roster_count > 0 && (
                      <Typography component="span" color={roster.not_submitted_count > 0 ? "warning.main" : "text.secondary"}>
                        {" · "}
                        {roster.not_submitted_count > 0
                          ? `${roster.not_submitted_count} of ${roster.roster_count} haven't submitted`
                          : `all ${roster.roster_count} submitted`}
                      </Typography>
                    )}
                    {roster.not_sent_manager_count > 0 && (
                      <Typography component="span" color="text.secondary">
                        {" · "}
                        {roster.not_sent_manager_count === 1
                          ? "1 manager hasn't sent a figure yet"
                          : `${roster.not_sent_manager_count} managers haven't sent a figure yet`}
                      </Typography>
                    )}
                  </Typography>
                )}
                {/* D9: the manager's own check, one line above their reps' cards. */}
                {myRepsCheck && (
                  <Box sx={{ mb: 1.5 }}>
                    {[myRepsCheck, ...myBrandLines].map((line) => (
                      <Typography key={line} variant="body2" color="text.secondary">{line}</Typography>
                    ))}
                  </Box>
                )}
                {/* On a phone each person's card is pushed in under their manager. */}
                <TableOrCards columns={[{ toggle: true }, { label: "Rep" }, { label: "Customers", align: "right" }, { label: "Amount" }, { label: "Target", align: "right" }, { label: "Status" }]}>
                  {rosterRows.map(({ person: p, depth, managerName }, i, rows) => {
                    const t = p.plan;
                    const open = t !== null && expanded.has(t.id);
                    const note = t && previousApprovedNote(p.plan_status, p.previous_approved_total_lakhs);
                    const waitingOrApproved = p.plan_status === "PENDING_APPROVAL" || p.plan_status === "APPROVED";
                    const gapNote = t && waitingOrApproved ? targetGapNote(t.target_amount_lakhs, p.target_lakhs) : null;
                    // D5: a rep's plan under a manager whose figure counts is shown, not added.
                    const notAdded = !!t && waitingOrApproved && !p.counts;
                    // D6: the manager's own figure isn't in yet; their reps are listed under them.
                    const repsUnder = p.figure_not_sent ? roster!.people.filter((r) => r.manager_id === p.user_id && r.on_team) : [];
                    // D9: shown to someone else looking at the manager (the manager has theirs above).
                    const repsCheck =
                      p.reps_total_lakhs !== null && p.user_id !== userProfile?.id
                        ? repsCheckText(`${p.display_name}'s`, p.reps_total_lakhs, t?.team_amount_lakhs ?? null)
                        : null;
                    const brandLines =
                      repsCheck && t ? repsBrandLines(`${p.display_name}'s`, p.reps_brand_totals, t.brand_splits) : [];
                    // Former members come last; head their group once.
                    const firstFormer = !p.on_team && (i === 0 || rows[i - 1].person.on_team);
                    return (
                      <Fragment key={p.user_id}>
                        {firstFormer && (
                          <TocMessage>
                            <Typography variant="body2" color="text.secondary" sx={{ fontWeight: 600 }}>
                              No longer on this team
                            </Typography>
                          </TocMessage>
                        )}
                        <TocRow indent={depth} detail={open && t && <TargetPlanDetails target={t} />}>
                          <TocCell toggle>
                            {t && <ExpandToggle open={open} onClick={() => toggleExpanded(t.id)} />}
                          </TocCell>
                          <TocCell title>
                            {p.display_name}
                            {managerName && (
                              <Typography variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>
                                reports to {managerName}
                              </Typography>
                            )}
                            {p.figure_not_sent && (
                              <Typography variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>
                                <Box component="span" sx={{ fontWeight: 700, color: "text.primary" }}>Figure:</Box> not sent yet
                              </Typography>
                            )}
                            {repsUnder.length > 0 && (
                              <Typography variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>
                                <Box component="span" sx={{ fontWeight: 700, color: "text.primary" }}>Reps:</Box>{" "}
                                {repsUnder.map(repLine).join(" · ")}
                              </Typography>
                            )}
                            {repsCheck && [repsCheck, ...brandLines].map((line) => (
                              <Typography key={line} variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>
                                {line}
                              </Typography>
                            ))}
                          </TocCell>
                          <TocCell label="Customers" align="right">{t ? customerCount(t) : "—"}</TocCell>
                          <TocCell label="Amount">
                            {t ? <PlanAmount amount={t.target_amount_lakhs} note={note} /> : "—"}
                            {gapNote && (
                              <Typography variant="caption" color="text.secondary" sx={{ display: "block" }}>
                                {gapNote}
                              </Typography>
                            )}
                            {notAdded && (
                              <Typography variant="caption" color="text.secondary" sx={{ display: "block" }}>
                                {notAddedText(managerName)}
                              </Typography>
                            )}
                          </TocCell>
                          <TocCell label="Target" align="right">
                            {p.target_lakhs !== null ? formatLakhs(Number(p.target_lakhs)) : "—"}
                          </TocCell>
                          <TocCell label="Status">
                            {t ? <StatusWithNote target={t} sbuHasBrands={rollupSbuHasBrands} /> : <RosterStatusOnly status={p.plan_status} nothingToPlan={p.nothing_to_plan} />}
                          </TocCell>
                        </TocRow>
                      </Fragment>
                    );
                  })}
                  {rosterFailed && !roster && (
                    <TocMessage>
                      <Typography color="error">Couldn't load the team list. Please refresh.</Typography>
                    </TocMessage>
                  )}
                  {roster && roster.people.length === 0 && (
                    <TocMessage>
                      <Typography color="text.secondary">No one in this team for {formatPlanningPeriod(period)}.</Typography>
                    </TocMessage>
                  )}
                </TableOrCards>
              </>
            ) : annualFailed ? (
              <Typography color="error">Couldn't load the team list. Please refresh.</Typography>
            ) : annualLoading ? (
              <Box sx={{ display: "flex", justifyContent: "center", py: 4 }}>
                <CircularProgress size={28} />
              </Box>
            ) : (
              <>
                <Typography sx={{ mb: 1.5 }}>
                  Total: <strong>{formatLakhs(annualRollupTotal)}</strong> across {teamAnnualList.length}{" "}
                  {teamAnnualList.length === 1 ? "person" : "people"} for {periodLabel}
                </Typography>
                {/* On a phone each person is one card with their quarters inside. */}
                <TableOrCards columns={[{ label: "Rep" }, { label: "Amount" }, { label: "Status" }]}>
                  {teamAnnualRows.map(({ person: p, depth, managerName }, i, rows) => (
                    <Fragment key={p.user_id}>
                    {!p.on_team && (i === 0 || rows[i - 1].person.on_team) && (
                      <TocMessage>
                        <Typography variant="body2" color="text.secondary" sx={{ fontWeight: 600 }}>
                          No longer on this team
                        </Typography>
                      </TocMessage>
                    )}
                    <TocRow
                      indent={depth}
                      total
                      subRows={yearQuarters.map((q) => {
                        const t = p.byQuarter[q];
                        return (
                          <TocRow key={`${p.user_id}-${q}`}>
                            <TocCell title sx={{ pl: { sm: 3 }, color: "text.secondary" }}>{formatPlanningPeriod(q)}</TocCell>
                            <TocCell label="Amount">
                              {t ? <PlanAmount amount={t.target_amount_lakhs} note={previousApprovedNote(t.status, t.previous_approved_total_lakhs)} /> : "—"}
                            </TocCell>
                            <TocCell label="Status">
                              {t ? <StatusWithNote target={t} sbuHasBrands={rollupSbuHasBrands} /> : <Typography color="text.secondary" variant="body2">Not set</Typography>}
                            </TocCell>
                          </TocRow>
                        );
                      })}
                    >
                      <TocCell title>
                        {p.display_name}
                        {managerName && (
                          <Typography variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>
                            reports to {managerName}
                          </Typography>
                        )}
                      </TocCell>
                      <TocCell label="Annual Total">
                        {formatLakhs(p.total)}
                        {notAddedUsers.has(p.user_id) && (managerName || p.total > 0) && (
                          <Typography variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>
                            {notAddedText(managerName)}
                          </Typography>
                        )}
                      </TocCell>
                      <TocCell phone={false}>Annual Total</TocCell>
                    </TocRow>
                    </Fragment>
                  ))}
                  {teamAnnualList.length === 0 && (
                    <TocMessage>
                      <Typography color="text.secondary">No one in this team for {periodLabel}.</Typography>
                    </TocMessage>
                  )}
                </TableOrCards>
              </>
            )}
          </Box>
        )}
      </Box>

      {planDialog && (
        <TargetPlanDialog
          sbuId={planDialog.sbuId}
          period={planDialog.period}
          existing={planDialog.existing}
          onClose={() => setPlanDialog(null)}
          onSaved={invalidateAll}
        />
      )}

      <FormModal
        isOpen={decision !== null}
        onClose={() => setDecision(null)}
        title={
          decision
            ? `${decision.status === "APPROVED" ? "Approve" : "Reject"} ${decision.targetPlan.user.display_name}'s plan?`
            : ""
        }
        onSubmit={handleDecision}
        submitLabel={decision?.status === "APPROVED" ? "Approve" : "Reject"}
      >
        <Typography color="text.secondary">
          {decision && `Target for ${formatPlanningPeriod(decision.targetPlan.planning_period)}: ${formatLakhs(Number(decision.targetPlan.target_amount_lakhs))}`}
        </Typography>
        <TextField
          label="Note (optional)"
          value={noteInput}
          onChange={(e) => setNoteInput(e.target.value)}
          fullWidth
          size="small"
          multiline
          minRows={2}
        />
      </FormModal>
    </Box>
  );
}
