import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { Box, Button, ButtonBase, Link, MenuItem, TextField } from "@mui/material";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";
import dayjs from "dayjs";
import TableOrCards, { TocCell, TocRow } from "../components/TableOrCards";
import ChipTabs from "../components/ChipTabs";
import { centerChip } from "../utils/centerChip";
import { LoadingOrEmpty, SectionCard } from "../components/ReportingUI";
import CloseReminderModal from "../components/CloseReminderModal";
import LogActivityModal from "../components/LogActivityModal";
import { useAuth } from "../contexts/AuthContext";
import { getWeeklyFollowup } from "../services/reporting";
import { listRepUsers } from "../services/masterData";
import { formatLakhs, formatPlanningPeriod } from "../utils/formatter";
import { formatDate, formatNextActionDue } from "../utils/dates";
import { VISIT_FREQUENCY_LABEL } from "../utils/visitFrequency";
import { statusColors } from "../theme/statusColors";
import { shadows } from "../theme/shadows";
import type { MyWorkRequest } from "../types/reporting";
import type {
  ReminderResponse,
  WeeklyFollowupCustomerList,
  WeeklyFollowupOpportunityList,
  WeeklyFollowupOpportunityRow,
} from "../types/api-aliases";

// My Work -- the formal name is Weekly Follow-up (signed requirement 11.1);
// docs/Weekly-Follow-up-Daily-Hub-Implementation-Plan.md, changed by
// docs/My-Work-Redesign-Implementation-Plan.md ("Redesign" below).

// D6: opens at 30 days, and back to 30 each time the screen is opened.
const DEFAULT_IDLE_DAYS = 30;
// The server refuses more than ten years (idle_days le=3650).
const MAX_IDLE_DAYS = 3650;
// Redesign D4: the "70%+" choice.
const HIGH_CHANCE = 70;
// Who may look at someone else's My Work (D1: "Me" or one rep, no team view).
const MANAGER_TIER_ROLES = new Set(["SBU Manager", "Area Manager", "Admin", "General Manager"]);

// D30: one tab at a time, pill style copied from InsightsDashboardScreen.
// D33: always opens on Summary; a Summary box opens its tab at its list.
type TabId = "summary" | "opportunities" | "next-actions" | "customers";
const TABS: { id: TabId; label: string }[] = [
  { id: "summary", label: "Summary" },
  { id: "customers", label: "My Customers" },
  { id: "opportunities", label: "My Opportunities" },
  { id: "next-actions", label: "My Next Actions" },
];

// Redesign D1-D3: these two tabs show one list at a time, picked from a
// drop-down; both open on "All".
type OppListId = "all" | "high-priority" | "seventy-plus" | "closing-date-passed" | "not-visited";
type NextListId = "all" | "overdue" | "this-week" | "later";

type Selected = { id: string; name: string };

interface Props {
  isActive: boolean;
  onSelectAccount: (account: Selected) => void;
  onSelectOpportunity: (opportunity: Selected) => void;
  // Set by Insights' Overdue tab (Redesign D11).
  startRequest?: MyWorkRequest | null;
}

export default function MyWorkScreen({ isActive, onSelectAccount, onSelectOpportunity, startRequest }: Props) {
  const queryClient = useQueryClient();
  const { userProfile } = useAuth();
  const profile = userProfile as { id?: string; role_name?: string } | null;
  const isManagerTier = MANAGER_TIER_ROLES.has(profile?.role_name ?? "");

  const [idleText, setIdleText] = useState(String(DEFAULT_IDLE_DAYS));
  const [userId, setUserId] = useState("");
  const [closing, setClosing] = useState<ReminderResponse | null>(null);
  const [logFor, setLogFor] = useState<{ accountId: string; opportunityId?: string } | null>(null);
  const [activeTab, setActiveTab] = useState<TabId>("summary");
  const [oppList, setOppList] = useState<OppListId>("all");
  const [nextList, setNextList] = useState<NextListId>("all");
  const chipBarRef = useRef<HTMLDivElement>(null);
  const listsRef = useRef<HTMLDivElement>(null);

  const centerTab = useCallback((tabId: TabId, behavior: ScrollBehavior = "smooth") => {
    setTimeout(() => centerChip(chipBarRef.current, tabId, behavior), 50);
  }, []);

  // Opens a tab at its top, or at one list when listId is given (D33, D34,
  // D38: on Opportunities and Next actions that means its drop-down choice).
  const scrollListsToTop = useCallback(() => {
    setTimeout(() => listsRef.current?.scrollTo({ top: 0 }), 50);
  }, []);

  const openTab = useCallback((tabId: TabId, listId?: string) => {
    setActiveTab(tabId);
    if (tabId === "opportunities" && listId) setOppList(listId as OppListId);
    if (tabId === "next-actions" && listId) setNextList(listId as NextListId);
    centerTab(tabId);
    scrollListsToTop();
  }, [centerTab, scrollListsToTop]);

  // Redesign D11: Insights' Overdue tab opens this screen on one person's
  // list. A new request (new nonce) sets who is shown, the tab and its
  // drop-down choice; the chip bar is centred once, below.
  const [start, setStart] = useState<{ tabId: TabId; nonce: number } | null>(null);
  const [handledNonce, setHandledNonce] = useState<number | null>(startRequest?.nonce ?? null);
  const scrolledNonce = useRef<number | null>(null);

  // D6, D33: everything back to its default whenever the screen is left
  // (state adjusted during render, same as InsightsDashboardScreen).
  const [wasActive, setWasActive] = useState(isActive);
  if (isActive !== wasActive) {
    setWasActive(isActive);
    if (!isActive) {
      setIdleText(String(DEFAULT_IDLE_DAYS));
      setUserId("");
      setActiveTab("summary");
      setStart(null);
      setOppList("all");
      setNextList("all");
    }
  }

  // D42: the days box belongs to the Opportunities tab; leaving it puts it
  // back to default so the Summary never carries a hidden filter.
  const [prevTab, setPrevTab] = useState(activeTab);
  if (activeTab !== prevTab) {
    setPrevTab(activeTab);
    if (prevTab === "opportunities") {
      setIdleText(String(DEFAULT_IDLE_DAYS));
    }
  }

  if (isActive && startRequest && startRequest.nonce !== handledNonce) {
    setHandledNonce(startRequest.nonce);
    setStart({ tabId: startRequest.tabId, nonce: startRequest.nonce });
    setUserId(startRequest.userId === profile?.id ? "" : startRequest.userId);
    setActiveTab(startRequest.tabId);
    // The list is a drop-down choice on each of these two tabs.
    if (startRequest.tabId === "opportunities") setOppList(startRequest.listId as OppListId);
    if (startRequest.tabId === "next-actions") setNextList(startRequest.listId as NextListId);
  }

  useEffect(() => {
    if (!isActive) centerTab("summary", "auto");
  }, [isActive, centerTab]);

  // A blank, zero, non-whole-number ("30.9", "1e3") or over-ten-years box
  // keeps showing the last good number's lists.
  const typed = /^\d+$/.test(idleText) ? Number.parseInt(idleText, 10) : 0;
  const [idleDays, setIdleDays] = useState(DEFAULT_IDLE_DAYS);
  if (typed >= 1 && typed <= MAX_IDLE_DAYS && typed !== idleDays) setIdleDays(typed);

  const { data: team = [] } = useQuery({
    queryKey: ["users", "reps", "scoped"],
    enabled: isManagerTier,
    queryFn: () => listRepUsers("scoped"),
  });
  // listRepUsers leaves out Marketing Users (they own no Opportunities or
  // follow-ups); only the viewer is dropped here.
  const others = team.filter((u) => u.id !== profile?.id);

  const query = useQuery({
    queryKey: ["reporting", "weekly-followup", userId, idleDays],
    queryFn: () => getWeeklyFollowup(idleDays, userId || undefined),
    placeholderData: keepPreviousData,
    // Always mounted (DemoApp), so only fetch while the screen is open.
    enabled: isActive,
  });
  const data = query.data;

  // The tab and its choice were set when the request arrived; this only
  // centres the tab's chip, once per request.
  useEffect(() => {
    if (!start || scrolledNonce.current === start.nonce) return;
    scrolledNonce.current = start.nonce;
    centerTab(start.tabId);
  }, [start, centerTab]);

  // D15: closing a next action records a visit or call as if it happened,
  // so someone else's lists are view-only. Not while the previous person's
  // lists are still on screen (keepPreviousData) after switching back to Me.
  const canAct = !userId && !query.isPlaceholderData;

  function refresh() {
    queryClient.invalidateQueries({ queryKey: ["reporting", "weekly-followup"] });
  }

  const notVisitedTitle = `Not visited in ${data?.idle_days ?? idleDays}+ days`;

  // Redesign D4: High Priority already holds every 70%+ Opportunity, so the
  // "70%+" list is picked out of it.
  let seventyPlus: WeeklyFollowupOpportunityList | undefined;
  if (data) {
    const rows = data.high_priority.rows.filter((r) => parseFloat(r.win_probability) >= HIGH_CHANCE);
    const value = rows.reduce((sum, r) => sum + parseFloat(r.value_lakhs), 0);
    seventyPlus = { count: rows.length, value_lakhs: String(value), rows };
  }

  // Redesign D2, D15: each choice, its count and its list.
  const oppChoices: (Choice<OppListId> & { list?: WeeklyFollowupOpportunityList; title: string })[] = [
    { id: "all", label: "All", title: "All Opportunities", list: data?.all_opportunities },
    { id: "high-priority", label: "High Priority", title: "High Priority", list: data?.high_priority },
    { id: "seventy-plus", label: "70%+", title: "70%+", list: seventyPlus },
    { id: "closing-date-passed", label: "Closing date passed", title: "Closing date passed", list: data?.closing_date_passed },
    { id: "not-visited", label: `Not visited in ${data?.idle_days ?? idleDays} days`, title: notVisitedTitle, list: data?.not_visited },
  ].map((c) => ({ ...c, id: c.id as OppListId, count: c.list?.count }));
  const oppChoice = oppChoices.find((c) => c.id === oppList);

  // Redesign D3: "All" is the three lists end to end, so overdue come first.
  const overdueRows = data?.overdue_next_actions.rows;
  const thisWeekRows = data?.next_actions_this_week.rows;
  const laterRows = data?.next_actions_later.rows;
  const allRows = data && [...data.overdue_next_actions.rows, ...data.next_actions_this_week.rows, ...data.next_actions_later.rows];
  const nextChoices: (Choice<NextListId> & { rows?: ReminderResponse[]; title: string })[] = [
    { id: "all", label: "All", title: "All next actions", rows: allRows },
    { id: "overdue", label: "Overdue", title: "Overdue next actions", rows: overdueRows },
    { id: "this-week", label: "Due this week", title: "Next actions due this week", rows: thisWeekRows },
    { id: "later", label: "Due later", title: "Next actions due later", rows: laterRows },
  ].map((c) => ({ ...c, id: c.id as NextListId, count: c.rows?.length }));
  const nextChoice = nextChoices.find((c) => c.id === nextList);

  // D32: the customer box's follow-up figures, from the rows already loaded.
  const customerRows = data?.planned_customers.rows ?? [];
  const neverVisited = customerRows.filter((r) => !r.last_visit_date).length;
  const behindPlan = customerRows.filter((r) => r.behind_plan).length;
  const overdueCustomers = data
    ? customerRows.filter((r) => r.next_action_due && dayjs(data.today).diff(dayjs(r.next_action_due).format("YYYY-MM-DD"), "day") >= 0).length
    : 0;

  return (
    <Box sx={{ flex: 1, overflow: "hidden", display: "flex", flexDirection: "column", bgcolor: "background.default" }}>
      {/* D31: "Showing" stays above the tabs, as it changes every tab. */}
      {isManagerTier && (
        <Box sx={{ px: 2, pt: 2, flexShrink: 0 }}>
          <TextField
            select
            size="small"
            label="Showing"
            value={userId}
            onChange={(e) => setUserId(e.target.value)}
            slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
            sx={{ minWidth: 200, mt: 1 }}
          >
            <MenuItem value="">Me</MenuItem>
            {others.map((u) => (
              <MenuItem key={u.id} value={u.id}>{u.display_name}</MenuItem>
            ))}
          </TextField>
        </Box>
      )}

      {/* Tab chip bar -- stays put while the tab content scrolls */}
      <ChipTabs tabs={TABS} value={activeTab} onChange={(id) => openTab(id)} barRef={chipBarRef} />

      {/* The drop-down picks the Opportunities / Next actions list and stays
          put, like the tab bar above, while the list scrolls; the days box
          shows only on the list it changes (D31). */}
      {(activeTab === "opportunities" || activeTab === "next-actions") && (
        <Box sx={{ px: 2, pb: 2, flexShrink: 0, display: "flex", flexWrap: "wrap", gap: 1.5 }}>
          {activeTab === "opportunities" ? (
            <ListPicker value={oppList} choices={oppChoices} onChange={(id) => { setOppList(id); scrollListsToTop(); }} />
          ) : (
            <ListPicker value={nextList} choices={nextChoices} onChange={(id) => { setNextList(id); scrollListsToTop(); }} />
          )}
          {activeTab === "opportunities" && oppList === "not-visited" && (
            <TextField
              size="small"
              type="number"
              label="Not visited for (days)"
              value={idleText}
              onChange={(e) => setIdleText(e.target.value)}
              slotProps={{ htmlInput: { min: 1 }, inputLabel: { shrink: true } }}
              sx={{ width: 170, mt: 1 }}
            />
          )}
        </Box>
      )}

      <Box ref={listsRef} sx={{ flex: 1, overflowY: "auto", minHeight: 0, px: 2, pb: 2 }}>
        <LoadingOrEmpty
          isLoading={query.isLoading}
          isError={query.isError}
          isEmpty={false}
          emptyText=""
          errorText="Couldn't load My Work."
          onRetry={() => query.refetch()}
        />
        {data && activeTab === "summary" && (
          // D32: one box per list; no grand total across boxes (D3).
          // D41: coloured edge per kind of list; a 0 goes grey and quiet.
          <Box sx={{ display: "flex", flexDirection: "column", gap: 2.5 }}>
            <SummaryGroup title="My customers" icon="🏥">
              <SummaryTile
                label={`My customers this quarter (${formatPlanningPeriod(data.planning_period)})`}
                value={data.planned_customers.count}
                tone="info"
                detail={data.planned_customers.count === 0
                  ? "No approved customer plan for this quarter."
                  : `${neverVisited} never visited · ${behindPlan} behind plan · ${overdueCustomers} overdue next action`}
                onClick={() => openTab("customers")}
              />
            </SummaryGroup>
            <SummaryGroup title="Opportunities" icon="📈" columns={3}>
              <SummaryTile label="High Priority" value={data.high_priority.count} tone="info" pill={formatLakhs(parseFloat(data.high_priority.value_lakhs))} onClick={() => openTab("opportunities", "high-priority")} />
              <SummaryTile label="Closing date passed" value={data.closing_date_passed.count} tone="danger" pill={formatLakhs(parseFloat(data.closing_date_passed.value_lakhs))} onClick={() => openTab("opportunities", "closing-date-passed")} />
              <SummaryTile label={notVisitedTitle} value={data.not_visited.count} tone="warning" pill={formatLakhs(parseFloat(data.not_visited.value_lakhs))} onClick={() => openTab("opportunities", "not-visited")} />
            </SummaryGroup>
            <SummaryGroup title="Next actions" icon="✅">
              <SummaryTile label="Overdue next actions" value={data.overdue_next_actions.rows.length} tone="danger" onClick={() => openTab("next-actions", "overdue")} />
              <SummaryTile label="Next actions due this week" value={data.next_actions_this_week.rows.length} tone="success" onClick={() => openTab("next-actions", "this-week")} />
            </SummaryGroup>
          </Box>
        )}
        {activeTab === "opportunities" && oppChoice?.list && (
          <OpportunitySection
            title={oppChoice.title}
            list={oppChoice.list}
            daysLabel={oppList === "closing-date-passed" ? "Days past closing" : "Days since visit"}
            days={(r) => (oppList === "closing-date-passed" ? r.days_past_closing ?? 0 : r.days_since_contact)}
            overdue={oppList === "closing-date-passed" || oppList === "not-visited"}
            canAct={canAct}
            onSelectAccount={onSelectAccount}
            onSelectOpportunity={onSelectOpportunity}
            onLog={setLogFor}
          />
        )}
        {data && activeTab === "next-actions" && nextChoice?.rows && (
          <NextActionSection
            title={nextChoice.title}
            list={nextList}
            rows={nextChoice.rows}
            today={data.today}
            canAct={canAct}
            onSelectAccount={onSelectAccount}
            onSelectOpportunity={onSelectOpportunity}
            onDone={setClosing}
          />
        )}
        {data && activeTab === "customers" && (
          <CustomerSection
            list={data.planned_customers}
            planningPeriod={data.planning_period}
            today={data.today}
            canAct={canAct}
            onSelectAccount={onSelectAccount}
            onLog={(accountId) => setLogFor({ accountId })}
          />
        )}
      </Box>

      <CloseReminderModal
        isOpen={!!closing}
        onClose={() => setClosing(null)}
        reminder={closing}
        onCompleted={() => { setClosing(null); refresh(); }}
      />
      <LogActivityModal
        isOpen={!!logFor}
        onClose={() => setLogFor(null)}
        accountId={logFor?.accountId}
        opportunityId={logFor?.opportunityId}
        currentUserId={profile?.id}
        onCreated={refresh}
      />
    </Box>
  );
}

function sectionTitle(title: string, count: number) {
  return `${title} · ${count}`;
}

type Choice<T extends string> = { id: T; label: string; count?: number };

// Redesign D1, D15: the drop-down on My Opportunities and My Next Actions,
// each choice with its count. Full width on a phone.
function ListPicker<T extends string>({
  value,
  choices,
  onChange,
}: {
  value: T;
  choices: Choice<T>[];
  onChange: (id: T) => void;
}) {
  return (
    <TextField
      select
      size="small"
      label="List"
      value={value}
      onChange={(e) => onChange(e.target.value as T)}
      sx={{ width: { xs: "100%", sm: 320 }, mt: 1 }}
    >
      {choices.map((c) => (
        <MenuItem key={c.id} value={c.id}>
          {c.count === undefined ? c.label : `${c.label} (${c.count})`}
        </MenuItem>
      ))}
    </TextField>
  );
}

// The icon is the same emoji the side menu uses for that area (D41).
function SummaryGroup({ title, icon, columns = 2, children }: { title: string; icon: string; columns?: number; children: ReactNode }) {
  return (
    <Box>
      <Box sx={{ display: "flex", alignItems: "center", gap: 1.25, mb: 1.25 }}>
        <Box
          component="span"
          sx={{ display: "flex", alignItems: "center", justifyContent: "center", width: 36, height: 36, flexShrink: 0, typography: "h5", lineHeight: 1 }}
        >
          {icon}
        </Box>
        <Box sx={{ typography: "body2", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "text.primary" }}>{title}</Box>
      </Box>
      {/* One box per row on a phone; from tablet width, `columns` per row. */}
      <Box sx={{ display: "grid", gap: 1.5, gridTemplateColumns: { xs: "1fr", sm: `repeat(${columns}, 1fr)` } }}>{children}</Box>
    </Box>
  );
}

// D41: a Summary box. The coloured left edge and figure show the kind of
// list; a figure of 0 turns grey so the eye goes to what needs attention.
function SummaryTile({
  label,
  value,
  tone,
  pill,
  detail,
  onClick,
}: {
  label: string;
  value: number;
  tone: "info" | "danger" | "warning" | "success";
  pill?: string;
  detail?: string;
  onClick: () => void;
}) {
  const colors = value === 0 ? statusColors.neutral : statusColors[tone];
  return (
    <ButtonBase
      onClick={onClick}
      sx={{
        display: "flex", alignItems: "center", justifyContent: "space-between", gap: 1.5, textAlign: "left", font: "inherit",
        minHeight: 84, p: 2, bgcolor: "background.paper", borderRadius: "1rem", border: 1, borderColor: "gray.100",
        borderLeft: 6, borderLeftColor: colors.text, boxShadow: shadows.sm, transition: "border-color 0.2s",
        "&:hover": { borderColor: "blue.300", borderLeftColor: colors.text },
      }}
    >
      <Box sx={{ minWidth: 0 }}>
        <Box sx={{ typography: "body2", fontWeight: 700, color: value === 0 ? "gray.500" : "text.primary" }}>{label}</Box>
        {pill && (
          <Box component="span" sx={{ display: "inline-block", mt: 0.75, typography: "caption", fontWeight: 700, px: 1, py: 0.25, borderRadius: 1, bgcolor: colors.bg, color: colors.text }}>
            {pill}
          </Box>
        )}
        {detail && <Box sx={{ typography: "caption", color: "gray.500", mt: 0.5 }}>{detail}</Box>}
      </Box>
      <Box sx={{ display: "flex", alignItems: "center", gap: 0.5, flexShrink: 0 }}>
        <Box sx={{ typography: "h4", fontWeight: 900, color: colors.text, fontVariantNumeric: "tabular-nums" }}>{value}</Box>
        <ChevronRightIcon sx={{ color: "gray.400" }} />
      </Box>
    </ButtonBase>
  );
}

// D35: a column headed "Days ..." shows the bare number (the word "days" made
// the cell wrap at tablet width); `unit` is for a column whose heading doesn't
// say what the number is.
function DaysBadge({ days, overdue, unit }: { days: number; overdue?: boolean; unit?: string }) {
  const colors = overdue ? statusColors.overdue : statusColors.warning;
  return (
    <Box component="span" sx={{ typography: "caption", fontWeight: 700, px: 1, py: 0.25, borderRadius: 1, whiteSpace: "nowrap", bgcolor: colors.bg, color: colors.text }}>
      {days}{unit ? ` ${unit}` : ""}
    </Box>
  );
}

function NameLink({ children, onClick }: { children: ReactNode; onClick: () => void }) {
  return (
    <Link component="button" type="button" underline="hover" onClick={onClick} sx={{ textAlign: "left", typography: "body2", fontWeight: 600 }}>
      {children}
    </Link>
  );
}

// A short word beside a row's name ("On Hold", "Behind plan").
function NameMark({ children, tone }: { children: ReactNode; tone: "warning" | "overdue" }) {
  const colors = statusColors[tone];
  return (
    <Box component="span" sx={{ display: "inline-block", ml: 1, typography: "caption", fontWeight: 700, px: 1, py: 0.25, borderRadius: 1, whiteSpace: "nowrap", bgcolor: colors.bg, color: colors.text }}>
      {children}
    </Box>
  );
}

function Nothing() {
  return <Box sx={{ color: "text.secondary", typography: "body2", fontStyle: "italic" }}>Nothing here.</Box>;
}

function OpportunitySection({
  title,
  list,
  daysLabel,
  days,
  overdue,
  canAct,
  onSelectAccount,
  onSelectOpportunity,
  onLog,
}: {
  title: string;
  list: WeeklyFollowupOpportunityList;
  daysLabel: string;
  days: (row: WeeklyFollowupOpportunityRow) => number;
  overdue?: boolean;
  canAct: boolean;
  onSelectAccount: (account: Selected) => void;
  onSelectOpportunity: (opportunity: Selected) => void;
  onLog: (target: { accountId: string; opportunityId: string }) => void;
}) {
  // D3/D21: each Opportunity card shows its own count and ₹ total.
  return (
    <SectionCard
      title={sectionTitle(title, list.count)}
      action={<Box sx={{ typography: "body2", fontWeight: 700 }}>{formatLakhs(parseFloat(list.value_lakhs))}</Box>}
    >
      {list.rows.length === 0 ? <Nothing /> : (
        <TableOrCards
          columns={[
            { label: "Opportunity" },
            { label: "Customer" },
            { label: "Stage" },
            { label: "Chance", align: "right" },
            { label: "Value", align: "right" },
            { label: daysLabel, align: "right" },
            ...(canAct ? [{ label: "", align: "right" as const }] : []),
          ]}
        >
          {list.rows.map((r) => (
            <TocRow key={r.opportunity_id}>
              <TocCell title>
                <NameLink onClick={() => onSelectOpportunity({ id: r.opportunity_id, name: r.opportunity_name })}>{r.opportunity_name}</NameLink>
                {r.status_code === "ON_HOLD" && <NameMark tone="warning">On Hold</NameMark>}
              </TocCell>
              <TocCell label="Customer">
                <NameLink onClick={() => onSelectAccount({ id: r.account_id, name: r.account_name })}>{r.account_name}</NameLink>
              </TocCell>
              <TocCell label="Stage">{r.stage_name}</TocCell>
              <TocCell label="Chance" align="right">{parseFloat(r.win_probability)} %</TocCell>
              <TocCell label="Value" align="right">{formatLakhs(parseFloat(r.value_lakhs))}</TocCell>
              <TocCell label={daysLabel} align="right"><DaysBadge days={days(r)} overdue={overdue} /></TocCell>
              {canAct && (
                <TocCell action align="right">
                  <Button size="small" variant="outlined" onClick={() => onLog({ accountId: r.account_id, opportunityId: r.opportunity_id })}>
                    Log Activity
                  </Button>
                </TocCell>
              )}
            </TocRow>
          ))}
        </TableOrCards>
      )}
    </SectionCard>
  );
}

function CustomerSection({
  list,
  planningPeriod,
  today,
  canAct,
  onSelectAccount,
  onLog,
}: {
  list: WeeklyFollowupCustomerList;
  planningPeriod: string;
  today: string;
  canAct: boolean;
  onSelectAccount: (account: Selected) => void;
  onLog: (accountId: string) => void;
}) {
  // The customers on the approved plan, behind plan first (Redesign D10, the
  // server's order), each with how often the plan says to visit. Last visit is this person's own (D27, D28); next action is
  // their earliest open one at the hospital (D29).
  return (
    <SectionCard title={sectionTitle(`My customers this quarter (${formatPlanningPeriod(planningPeriod)})`, list.count)}>
      {list.rows.length === 0 ? (
        <Box sx={{ color: "text.secondary", typography: "body2", fontStyle: "italic" }}>
          No approved customer plan for this quarter.
        </Box>
      ) : (
        <TableOrCards
          columns={[
            { label: "Customer" },
            { label: "Planned visits" },
            { label: "Last visit", align: "right" },
            { label: "Next action due", align: "right" },
            ...(canAct ? [{ label: "", align: "right" as const }] : []),
          ]}
        >
          {list.rows.map((r) => {
            const daysAgo = r.last_visit_date ? dayjs(today).diff(dayjs(r.last_visit_date).format("YYYY-MM-DD"), "day") : null;
            const daysLate = r.next_action_due ? dayjs(today).diff(dayjs(r.next_action_due).format("YYYY-MM-DD"), "day") : null;
            return (
              <TocRow key={r.account_id}>
                <TocCell title>
                  <NameLink onClick={() => onSelectAccount({ id: r.account_id, name: r.account_name })}>{r.account_name}</NameLink>
                  {r.behind_plan && <NameMark tone="overdue">Behind plan</NameMark>}
                </TocCell>
                <TocCell label="Planned visits">{VISIT_FREQUENCY_LABEL[r.visit_frequency]}</TocCell>
                <TocCell label="Last visit" align="right">
                  {daysAgo === null ? "Never" : `${formatDate(r.last_visit_date)} · ${daysAgo} ${daysAgo === 1 ? "day" : "days"} ago`}
                </TocCell>
                <TocCell label="Next action due" align="right">
                  {daysLate === null ? "—" : daysLate > 0 ? <DaysBadge days={daysLate} overdue unit={daysLate === 1 ? "day overdue" : "days overdue"} /> : formatNextActionDue(r.next_action_due, daysLate)}
                </TocCell>
                {canAct && (
                  <TocCell action align="right">
                    <Button size="small" variant="outlined" onClick={() => onLog(r.account_id)}>Log Activity</Button>
                  </TocCell>
                )}
              </TocRow>
            );
          })}
        </TableOrCards>
      )}
    </SectionCard>
  );
}

function NextActionSection({
  title,
  list,
  rows,
  today,
  canAct,
  onSelectAccount,
  onSelectOpportunity,
  onDone,
}: {
  title: string;
  list: NextListId;
  rows: ReminderResponse[];
  today: string;
  canAct: boolean;
  onSelectAccount: (account: Selected) => void;
  onSelectOpportunity: (opportunity: Selected) => void;
  onDone: (reminder: ReminderResponse) => void;
}) {
  // D21: next-action cards show a count only. D35: the overdue list's column
  // is "Days overdue" (bare number); the others' is "Due" (a date), where an
  // overdue row in "All" says so in words.
  const overdueList = list === "overdue";
  const dueLabel = overdueList ? "Days overdue" : "Due";
  return (
    <SectionCard title={sectionTitle(title, rows.length)}>
      {rows.length === 0 ? <Nothing /> : (
        <TableOrCards
          columns={[
            { label: "Next action" },
            { label: "Customer" },
            { label: "Opportunity" },
            { label: dueLabel, align: "right" },
            ...(canAct ? [{ label: "", align: "right" as const }] : []),
          ]}
        >
          {rows.map((r) => {
            const account = r.activity.account;
            const opportunity = r.activity.opportunity;
            const daysLate = dayjs(today).diff(dayjs(r.due_date).format("YYYY-MM-DD"), "day");
            return (
              <TocRow key={r.id}>
                <TocCell title><Box sx={{ whiteSpace: "pre-line" }}>{r.reminder_text}</Box></TocCell>
                <TocCell label="Customer">
                  {account ? <NameLink onClick={() => onSelectAccount(account)}>{account.name}</NameLink> : "—"}
                </TocCell>
                <TocCell label="Opportunity">
                  {opportunity ? <NameLink onClick={() => onSelectOpportunity(opportunity)}>{opportunity.name}</NameLink> : "—"}
                </TocCell>
                <TocCell label={dueLabel} align="right">
                  {overdueList ? <DaysBadge days={Math.max(daysLate, 0)} overdue />
                    : daysLate > 0 ? <DaysBadge days={daysLate} overdue unit={daysLate === 1 ? "day overdue" : "days overdue"} />
                    : formatNextActionDue(r.due_date, daysLate)}
                </TocCell>
                {canAct && (
                  <TocCell action align="right">
                    <Button size="small" variant="contained" onClick={() => onDone(r)}>Done</Button>
                  </TocCell>
                )}
              </TocRow>
            );
          })}
        </TableOrCards>
      )}
    </SectionCard>
  );
}
