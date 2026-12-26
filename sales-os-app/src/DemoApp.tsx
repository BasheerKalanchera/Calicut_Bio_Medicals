import { useEffect, useRef, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { Backdrop, Box, Button, IconButton, ToggleButton, ToggleButtonGroup, Typography } from "@mui/material";
import { alpha } from "@mui/material/styles";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { useAuth } from "./contexts/AuthContext";
import useActivityTypes from "./hooks/useActivityTypes";
import ErrorBoundary from "./components/ErrorBoundary";
import QuickLeadModal from "./components/QuickLeadModal";
import LogActivityModal from "./components/LogActivityModal";
import CustomerDirectoryScreen from "./screens/CustomerDirectoryScreen";
import Customer360Screen from "./screens/Customer360Screen";
import ProductCatalogScreen from "./screens/ProductCatalogScreen";
import ProjectDirectoryScreen from "./screens/ProjectDirectoryScreen";
import HelpDrawer from "./components/HelpDrawer";
import { HELP_CONTENT } from "./utils/helpContent";
import OpportunityPipelineScreen from "./screens/OpportunityPipelineScreen";
import OpportunityDetailScreen from "./screens/OpportunityDetailScreen";
import NextActionsScreen from "./screens/NextActionsScreen";
import MyWorkScreen from "./screens/MyWorkScreen";
import LoginRemindersDialog from "./components/LoginRemindersDialog";
import NotificationBell from "./components/NotificationBell";
import UrgentNotificationDialog from "./components/UrgentNotificationDialog";
import DailyActivityReportScreen from "./screens/DailyActivityReportScreen";
import InsightsDashboardScreen from "./screens/InsightsDashboardScreen";
import StagnantOpportunitiesReportScreen from "./screens/StagnantOpportunitiesReportScreen";
import NoActivityCustomersReportScreen from "./screens/NoActivityCustomersReportScreen";
import OpportunitiesOnHoldReportScreen from "./screens/OpportunitiesOnHoldReportScreen";
import ProductPerformanceReportScreen from "./screens/ProductPerformanceReportScreen";
import PipelineReportScreen from "./screens/PipelineReportScreen";
import SalesReportScreen from "./screens/SalesReportScreen";
import MarginReportScreen from "./screens/MarginReportScreen";
import SalesLossReportScreen from "./screens/SalesLossReportScreen";
import UserDirectoryScreen from "./screens/UserDirectoryScreen";
import TerritoryAdminScreen from "./screens/TerritoryAdminScreen";
import AuditLogScreen from "./screens/AuditLogScreen";
import MarketingLeadEntryScreen from "./screens/MarketingLeadEntryScreen";
import MarketingLeadReviewQueueScreen from "./screens/MarketingLeadReviewQueueScreen";
import TargetPlanningScreen from "./screens/TargetPlanningScreen";
import RateCustomersScreen from "./screens/RateCustomersScreen";
import BrandTargetTrackingScreen from "./screens/BrandTargetTrackingScreen";
import TrainingVideosScreen from "./screens/TrainingVideosScreen";
import type { PipelineOpportunity } from "./types/api-aliases";
import type { MyWorkRequest } from "./types/reporting";
import type { TargetPlanFocus } from "./types/targetPlanning";
import { shadows } from "./theme/shadows";

const ADMIN_ROLES = new Set(["Admin", "General Manager"]);
const MARKETING_ROLE = "Marketing User";

const SIDEBAR_COLLAPSE_STORAGE_KEY = "cabio_sidebar_collapsed_sections";
const DEFAULT_COLLAPSED_NAV_SECTIONS: Record<string, boolean> = { REPORTS: true, ADMINISTRATION: true };

// Product Catalog sits in a different nav section depending on the role:
// Admin/GM manage it (Administration, alongside the other admin screens),
// everyone else only browses it (Sales Execution, a day-to-day activity) --
// see getNavSections below.
const CATALOG_NAV_ITEM = { id: "catalog", label: "Product Catalog", icon: "📦" };
// Always the last item under Sales Execution (Training Videos plan D12).
const TRAINING_VIDEOS_NAV_ITEM = { id: "trainingVideos", label: "Training Videos", icon: "🎬" };

const SALES_EXECUTION_ITEMS = [
  // Weekly Follow-up plan D19: first on the menu. Marketing Users have
  // their own menu (MARKETING_NAV_SECTIONS) and don't get it.
  { id: "myWork",        label: "My Work",            icon: "🗓️" },
  { id: "customers",     label: "Account Management", icon: "🏥" },
  { id: "opportunities", label: "Opportunity Pipeline", icon: "📈" },
  { id: "marketingLeadQueue", label: "Marketing Lead Queue", icon: "📥" },
  { id: "nextActions",   label: "Next Actions",       icon: "✅" },
  { id: "insights", label: "Insights Dashboard", icon: "📊" },
  { id: "targetPlanning", label: "Target & Coverage Planning", icon: "🎯" },
];

// Insights-Dashboard-Implementation-Plan.md's Dashboard-vs-Reports split
// (2026-09-11): a Dashboard is small at-a-glance tiles (Insights, above);
// a Report is a full standalone screen of specific records -- Daily
// Activity Report fits this exactly (moved here 2026-09-11, previously
// sat under Sales Execution before the split existed). No role gate on
// any of these -- the backend's TEAM_SCOPE_BUILDERS scoping already
// produces the right per-role slice (a rep sees their own, a manager
// sees their team's).
const REPORTS_SECTION = {
  title: "REPORTS",
  items: [
    { id: "dailyActivity", label: "Daily Activity Report", icon: "📋" },
    { id: "stagnantOpportunities", label: "Stagnant Opportunities", icon: "🥶" },
    { id: "noActivityCustomers", label: "Customer with No Activity", icon: "💤" },
    { id: "opportunitiesOnHold", label: "Opportunities On Hold", icon: "⏸️" },
    { id: "productPerformance", label: "Product Performance", icon: "🏆" },
    { id: "pipelineReport", label: "Pipeline Report", icon: "🧭" },
    { id: "salesReport", label: "Sales Report", icon: "💰" },
    { id: "salesLossReport", label: "Sales Loss Report", icon: "📉" },
  ],
};

// Reports only Admin/GM see: cost and margin are theirs alone (Margin Report
// plan D9).
const ADMIN_REPORTS_SECTION = {
  ...REPORTS_SECTION,
  items: [...REPORTS_SECTION.items, { id: "marginReport", label: "Margin Report", icon: "🧮" }],
};

// Admin/GM get an Administration section (Product Catalog management, plus
// the other admin-only screens); every other role never sees this section
// at all -- it would otherwise show up with only Product Catalog under it,
// mislabeling a plain browse action as an "Administration" task.
function getNavSections(isAdmin: boolean) {
  if (isAdmin) {
    return [
      { title: "SALES EXECUTION", items: [...SALES_EXECUTION_ITEMS, TRAINING_VIDEOS_NAV_ITEM] },
      ADMIN_REPORTS_SECTION,
      {
        title: "ADMINISTRATION",
        items: [
          CATALOG_NAV_ITEM,
          { id: "users",       label: "User Directory",  icon: "👥" },
          { id: "territories", label: "Territory Map",   icon: "🗺️" },
          { id: "auditLog",    label: "Audit Log",       icon: "📜" },
          { id: "rateCustomers", label: "Rate Customers", icon: "⭐" },
          { id: "brandTargetTracking", label: "Brand Target Tracking", icon: "🏷️" },
        ],
      },
    ];
  }
  return [
    { title: "SALES EXECUTION", items: [...SALES_EXECUTION_ITEMS, CATALOG_NAV_ITEM, TRAINING_VIDEOS_NAV_ITEM] },
    REPORTS_SECTION,
  ];
}

// Marketing User has zero pipeline visibility (docs/Lead-Management-
// Implementation-Plan.md) -- rather than adding one nav item to the normal
// sections above, their whole sidebar is replaced with just this. Every
// other view (customers, opportunities, catalog, ...) stays unreachable
// since nothing in their nav links to it -- the always-mounted screens
// underneath are simply never shown display:flex for this role.
const MARKETING_NAV_SECTIONS = [
  {
    title: "MARKETING",
    items: [{ id: "marketingLeads", label: "Marketing Leads", icon: "📥" }],
  },
];

export default function DemoApp() {
  const { userProfile, signOut } = useAuth();
  const queryClient = useQueryClient();
  const isMarketingUser = (userProfile as { role_name?: string } | null)?.role_name === MARKETING_ROLE;
  // Loads the activity type list at sign-in, so forms have it when opened.
  // Skipped for a Marketing User: they log no Activity, and the server refuses
  // them this list.
  useActivityTypes(false, !isMarketingUser);
  // The signed-in person's name, shown in the top header.
  const headerName = (userProfile as { display_name?: string } | null)?.display_name;
  // Lazy initializer -- AuthGate only mounts DemoApp once auth has resolved,
  // so userProfile is already populated at first render here; reading it
  // once up front avoids a flash of the wrong starting view before a later
  // effect could correct it. Everyone else opens on My Work, not Pipeline or
  // Account Management (Weekly Follow-up plan D9a/D9b).
  const [view, setView] = useState(() => (isMarketingUser ? "marketingLeads" : "myWork"));
  // The plan a bell click asked to open; nonce re-mounts Target & Coverage
  // Planning even when the same plan is clicked twice.
  const [targetPlanFocus, setTargetPlanFocus] = useState<(TargetPlanFocus & { nonce: number }) | null>(null);
  const [isSidebarOpen, setIsSidebarOpen]       = useState(false);
  // Insights' Overdue tab opening My Work on one person's list.
  const [myWorkRequest, setMyWorkRequest]       = useState<MyWorkRequest | null>(null);
  // My Work D43: true while My Work is showing because of that request; drives
  // the "Back to Insights" bar. A main-tab tap (navigate) clears it.
  const [myWorkFromInsights, setMyWorkFromInsights] = useState(false);
  // Back from My Work: Insights reopens on its Overdue tab, not Target vs Actuals.
  const [insightsRequest, setInsightsRequest] = useState<{ tabId: "overdue"; nonce: number } | null>(null);
  // Sidebar sections collapse independently -- Sales Execution open by
  // default (daily-use), Reports/Administration start collapsed since most
  // sessions don't touch them every visit. Remembered per-browser so a
  // user's choice persists across logins.
  const [collapsedNavSections, setCollapsedNavSections] = useState<Record<string, boolean>>(() => {
    try {
      const saved = localStorage.getItem(SIDEBAR_COLLAPSE_STORAGE_KEY);
      return saved ? JSON.parse(saved) : DEFAULT_COLLAPSED_NAV_SECTIONS;
    } catch {
      return DEFAULT_COLLAPSED_NAV_SECTIONS;
    }
  });
  useEffect(() => {
    try {
      localStorage.setItem(SIDEBAR_COLLAPSE_STORAGE_KEY, JSON.stringify(collapsedNavSections));
    } catch {
      // Best-effort only -- a private window or blocked storage just means
      // the collapse state resets next session, nothing breaks.
    }
  }, [collapsedNavSections]);
  const [selectedAccount, setSelectedAccount]   = useState<{ id: string; name: string } | null>(null);
  // Where to return to on Back — Customer360/OpportunityDetail now have more than
  // one entry point (Directory/Pipeline, or Next Actions via Reminder click-through).
  const [accountReturnView, setAccountReturnView]         = useState("customers");
  const [opportunityReturnView, setOpportunityReturnView] = useState("opportunities");
  // Only ever set to something other than "customers" when a project is opened
  // from outside the Projects list itself (e.g. Customer 360's Projects tab) —
  // consumed and reset back to "customers" on Back, see handleBackFromProjectDetail.
  const [projectReturnView, setProjectReturnView]         = useState("customers");
  // Often just an {id, name} reference (Reminder click-through) rather than a
  // full PipelineOpportunity (Pipeline navigation) — OpportunityDetailScreen
  // fetches the rest itself and reports back via onOpportunityUpdate.
  const [selectedOpportunity, setSelectedOpportunity] = useState<PipelineOpportunity | { id: string; name: string } | null>(null);
  // Lifted out of UrgentNotificationDialog so *any* navigation to an Opportunity
  // (bell dropdown, pipeline, search, the urgent dialog itself, ...) suppresses
  // it -- otherwise it can reappear on top of the screen handleSelectOpportunity
  // just navigated to, since it only hides once its own dataUpdatedAt/dismissedAt
  // check passes.
  const [urgentDialogDismissedAt, setUrgentDialogDismissedAt] = useState(0);
  // Set by the Customer 360 stakeholder bridge list, so OpportunityDetailScreen
  // can open straight on the tab the user actually came here for, instead of
  // always defaulting to Overview.
  const [selectedOpportunityInitialTab, setSelectedOpportunityInitialTab] = useState<string | undefined>(undefined);
  // Which Customer 360 tab to reopen on when Back returns there from
  // Opportunity Detail (e.g. the stakeholder bridge list) — reset to
  // undefined (defaults to Overview) on any fresh account open.
  const [customer360InitialTab, setCustomer360InitialTab] = useState<string | undefined>(undefined);
  // Customer 360 Opportunities tab: Show All (true) vs Active only (false).
  // Lives here, not in the screen, so it survives a tab switch and Back from
  // Opportunity Detail; reset on any fresh account open or leaving the customer.
  const [customer360ShowAllOpps, setCustomer360ShowAllOpps] = useState(false);
  // Activity id to scroll to and highlight on whichever Activity tab opens
  // next -- set by a comment/manager-note notification click, since both
  // Opportunity Detail and Customer 360 route through the same two handlers
  // below regardless of which one a notification targets.
  const [highlightActivityId, setHighlightActivityId] = useState<string | undefined>(undefined);
  const [selectedProject, setSelectedProject]   = useState<{ id: string; name: string; account: { id: string; name: string } } | null>(null);
  const [accountSubTab, setAccountSubTab]       = useState("customers");
  const [projectDetailMode, setProjectDetailMode] = useState(false);
  const [showQuickLead, setShowQuickLead]       = useState(false);
  const [showLogActivity, setShowLogActivity]   = useState(false);
  const [showHelp, setShowHelp]                 = useState(false);
  // Lifted out of OpportunityPipelineScreen so the Kanban/List toggle can sit
  // in this header row next to the "Opportunity Pipeline" title, freeing the filter row
  // below for the Owner/Zone selects (narrow-viewport layout fix).
  const [pipelineViewMode, setPipelineViewMode] = useState<"kanban" | "list">("kanban");
  // Set when the post-login reminders banner is clicked -- consumed by
  // NextActionsScreen to pre-filter to "due today or overdue" instead of
  // opening with no date filter applied.
  const [nextActionsInitialDueBefore, setNextActionsInitialDueBefore] = useState<string | undefined>(undefined);
  // Report Drill-down (Feature 11.2): set when a bar/card in Pipeline
  // Report, Sales Report, or Product Performance Report is clicked --
  // consumed once by OpportunityPipelineScreen to pre-filter to exactly
  // the deals behind that number, same one-shot pattern as
  // nextActionsInitialDueBefore above.
  const [pipelineInitialFilter, setPipelineInitialFilter] = useState<
    | { ownerId?: string; zoneId?: string; sbuId?: string; productId?: string; brandId?: string; tradeInsOnly?: boolean; noProductsOnly?: boolean; openOnly?: boolean; zoneExact?: boolean; closedFrom?: string; closedTo?: string; statusId?: string; stageId?: string; expectedCount?: number; label: string }
    | undefined
  >(undefined);
  // Which report screen a drill-down came from, so the banner's back arrow
  // (distinct from "Clear filter") can return there — same returnView
  // pattern as accountReturnView/projectReturnView above.
  const [pipelineReturnView, setPipelineReturnView] = useState<string | null>(null);
  // Goes up by 1 when Back returns from a Pipeline list opened by the Product Catalog's
  // Deactivate pop-up, so the Catalog can reopen that pop-up.
  const [catalogReopenSignal, setCatalogReopenSignal] = useState(0);

  const customerCreateRef        = useRef<(() => void) | null>(null);
  const projectCreateRef         = useRef<(() => void) | null>(null);
  const projectOppsRefreshRef    = useRef<(() => void) | null>(null);
  const projectResetRef          = useRef<(() => void) | null>(null);
  const projectOpenRef           = useRef<((p: { id: string; name: string }) => void) | null>(null);
  const openLogActivityRef       = useRef<(() => void) | null>(null);
  useEffect(() => {
    openLogActivityRef.current = () => setShowLogActivity(true);
  }, []);

  function handleSelectAccount(account: { id: string; name: string }, initialTab?: string, highlightActivityId?: string) {
    // Only capture the return view when entering from elsewhere — Customer360Screen
    // also calls this internally for parent/child account links, and in that case
    // view is already "customer360", so capturing it would make Back a no-op.
    if (view !== "customer360") setAccountReturnView(view);
    // Any fresh account open (including a parent/child link to a different
    // account) starts on Overview by default -- callers that need a specific
    // tab (e.g. a Manager Note notification landing on Activity) pass one.
    setCustomer360InitialTab(initialTab);
    setCustomer360ShowAllOpps(false);
    // Unconditional, same reasoning as handleSelectOpportunity's customer360Tab
    // below -- a caller that doesn't pass one must clear a stale id left over
    // from a previous notification click, not leave the old Activity highlighted.
    setHighlightActivityId(highlightActivityId);
    setSelectedAccount(account);
    setView("customer360");
  }

  function handleBack360() {
    setSelectedAccount(null);
    setCustomer360ShowAllOpps(false);
    setView(accountReturnView);
  }

  // detailTab and customer360Tab are deliberately separate params, not one
  // shared value -- bug fix, 2026-08-19. They were previously conflated into a
  // single `initialTab`, which happened to work only for the stakeholder-bridge
  // flow because OpportunityDetailScreen and Customer360Screen both happen to
  // have a tab literally called "stakeholders". Passing Customer360's own tab
  // id ("opportunities") through the same param for the plain Opportunities-tab
  // click broke that coincidence: OpportunityDetailScreen has no "opportunities"
  // tab, so nothing matched and its content area rendered blank.
  function handleSelectOpportunity(
    opp: PipelineOpportunity | { id: string; name: string },
    detailTab?: string,
    customer360Tab?: string,
    highlightActivityId?: string,
  ) {
    setUrgentDialogDismissedAt(Date.now());
    setHighlightActivityId(highlightActivityId);
    // Only capture a *new* return view when not already on Opportunity Detail --
    // otherwise opening a second Opportunity from within the first one's detail
    // screen (e.g. picking another notification from the bell dropdown while
    // already viewing an Opportunity) would overwrite this with "opportunityDetail"
    // itself, and Back would land on that view with no selectedOpportunity, i.e.
    // the blank-screen bug. Keeping the original entry view preserves it correctly
    // across any number of chained Detail -> Detail navigations.
    if (view !== "opportunityDetail") setOpportunityReturnView(view);
    // Unconditional (not gated on truthiness) so a future call site that
    // forgets to pass one falls back to Overview, not a stale tab.
    if (view === "customer360") setCustomer360InitialTab(customer360Tab);
    setSelectedOpportunity(opp);
    setSelectedOpportunityInitialTab(detailTab);
    setView("opportunityDetail");
  }

  function handleBackToOpportunities() {
    setSelectedOpportunity(null);
    setView(opportunityReturnView);
  }

  function handleSelectProject(project: { id: string; name: string }) {
    // Project Detail isn't its own top-level view — it lives inside the
    // Accounts view's Projects sub-tab — so opening one from elsewhere means
    // switching there first, then telling that (always-mounted) screen which
    // project to show via projectOpenRef.
    if (view !== "customers") setProjectReturnView(view);
    if (view === "customer360") setCustomer360InitialTab("projects");
    setAccountSubTab("projects");
    setView("customers");
    projectOpenRef.current?.(project);
  }

  function handleBackFromProjectDetail() {
    // Only redirect if this project was opened from outside the Projects
    // list (projectReturnView was left at its "customers" default otherwise).
    // Consumed once so a later direct open-from-list Back doesn't misfire.
    if (projectReturnView !== "customers") {
      const target = projectReturnView;
      setProjectReturnView("customers");
      setView(target);
    }
  }

  // Report Drill-down (Feature 11.2): a bar/card click in a report screen
  // calls this with the filter that identifies its slice, plus a plain
  // label for the "Showing: <label>" banner. Lands on the Pipeline
  // board's List view (a filtered table reads better than a filtered
  // Kanban board), pre-scoped to exactly those deals.
  function handleDrillToPipeline(
    filter: Omit<NonNullable<typeof pipelineInitialFilter>, "label">,
    label: string,
  ) {
    setPipelineReturnView(view);
    setPipelineInitialFilter({ ...filter, label });
    setPipelineViewMode("list");
    navigate("opportunities");
  }

  function handleBackFromPipelineDrill() {
    if (pipelineReturnView === "catalog") setCatalogReopenSignal((n) => n + 1);
    setPipelineInitialFilter(undefined);
    setView(pipelineReturnView ?? "opportunities");
    setPipelineReturnView(null);
  }

  function navigate(viewId: string) {
    setView(viewId);
    setMyWorkFromInsights(false);
    setSelectedAccount(null);
    setSelectedOpportunity(null);
    setSelectedProject(null);
    setProjectReturnView("customers");
    setIsSidebarOpen(false);
    setProjectDetailMode(false);
    projectResetRef.current?.();
  }

  // Project 360 is a sub-state of "customers" (Account Management), not its
  // own top-level view -- distinguish it here so Help shows the right topic.
  const helpViewId = view === "customers" && projectDetailMode ? "projectDetail" : view;

  function handleReviewLoginReminders() {
    const endOfToday = new Date();
    endOfToday.setHours(23, 59, 59, 999);
    setNextActionsInitialDueBefore(endOfToday.toISOString());
    navigate("nextActions");
  }

  return (
    <Box sx={{ height: "100dvh", display: "flex", flexDirection: "column", bgcolor: "gray.100", overflow: "hidden", position: "relative" }}>
      {/* Sidebar overlay */}
      {isSidebarOpen && (
        <Backdrop open sx={{ zIndex: 200 }} onClick={() => setIsSidebarOpen(false)} />
      )}

      {/* Sidebar drawer */}
      <Box
        sx={{
          position: "fixed",
          top: 0,
          left: 0,
          "@media (min-width:896px)": { left: "calc((100vw - 56rem) / 2)" },
          height: "100%",
          width: 280,
          zIndex: 210,
          overflow: "hidden",
          transition: "box-shadow 300ms ease-in-out",
          boxShadow: isSidebarOpen ? shadows.xxl : "none",
          pointerEvents: isSidebarOpen ? "auto" : "none",
        }}
      >
        <Box
          sx={{
            width: "100%",
            height: "100%",
            bgcolor: "background.paper",
            transform: isSidebarOpen ? "translateX(0)" : "translateX(-100%)",
            transition: "transform 300ms ease-in-out",
            display: "flex",
            flexDirection: "column",
          }}
        >
          {/* Sidebar header */}
          <Box sx={{ p: 2.5, borderBottom: 1, borderColor: "gray.100", display: "flex", justifyContent: "space-between", alignItems: "center", bgcolor: "blue.900", color: "common.white", flexShrink: 0 }}>
            <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
              <Box sx={{ width: 40, height: 40, bgcolor: "background.paper", borderRadius: "0.75rem", display: "flex", alignItems: "center", justifyContent: "center", p: 0.75, boxShadow: shadows.lg }}>
                <Box component="img" src="/Cabio%20logo.jpeg" alt="Logo" sx={{ width: "100%", height: "100%", objectFit: "contain" }} />
              </Box>
              <Typography component="h2" sx={{ typography: "lead", fontWeight: 800, letterSpacing: "-0.025em" }}>Sales OS</Typography>
            </Box>
            <IconButton onClick={() => setIsSidebarOpen(false)} sx={{ color: (theme) => alpha(theme.palette.common.white, 0.7), "&:hover": { color: "common.white" } }}>
              <Box component="span" sx={{ typography: "h5", lineHeight: 1 }}>&times;</Box>
            </IconButton>
          </Box>

          {/* Navigation */}
          <Box sx={{ flex: 1, overflowY: "auto", p: 2, display: "flex", flexDirection: "column", gap: 3, minHeight: 0 }}>
            {(isMarketingUser ? MARKETING_NAV_SECTIONS : getNavSections(ADMIN_ROLES.has((userProfile as any)?.role_name))).map((section) => {
              // Marketing User only ever has the one section -- nothing to
              // collapse, and doing so would just hide their only nav.
              const isCollapsible = !isMarketingUser;
              const isCollapsed = isCollapsible && !!collapsedNavSections[section.title];
              return (
                <Box component="section" key={section.title}>
                  <Box
                    component={isCollapsible ? "button" : "div"}
                    type={isCollapsible ? "button" : undefined}
                    onClick={
                      isCollapsible
                        ? () =>
                            setCollapsedNavSections((prev) => ({ ...prev, [section.title]: !prev[section.title] }))
                        : undefined
                    }
                    sx={{
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "space-between",
                      width: "100%",
                      mb: 1,
                      px: 1,
                      py: 0,
                      bgcolor: "transparent",
                      border: "none",
                      cursor: isCollapsible ? "pointer" : "default",
                      textAlign: "left",
                    }}
                  >
                    <Typography component="h3" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em" }}>
                      {section.title}
                    </Typography>
                    {isCollapsible && (
                      <ExpandMoreIcon
                        aria-hidden="true"
                        fontSize="small"
                        sx={{
                          color: "gray.500",
                          transform: isCollapsed ? "rotate(-90deg)" : "none",
                          transition: "transform 0.15s",
                        }}
                      />
                    )}
                  </Box>
                  {!isCollapsed && (
                    <Box sx={{ display: "flex", flexDirection: "column", gap: 0.25 }}>
                      {section.items.map((item) => {
                        const isActive =
                          view === item.id ||
                          (item.id === "customers"     && view === "customer360") ||
                          (item.id === "opportunities" && view === "opportunityDetail");
                        return (
                          <Button
                            key={item.id}
                            onClick={() => navigate(item.id)}
                            sx={{
                              width: "100%",
                              justifyContent: "flex-start",
                              textAlign: "left", // a label that wraps (e.g. "Target & Coverage Planning") stays left-aligned — §6.6 item 2
                              gap: 1.5,
                              px: 1.75,
                              py: 1,
                              typography: { xs: "caption", sm: "body2" },
                              // per-width, or each width's variant brings back its normal weight
                              fontWeight: { xs: 700, sm: 700 },
                              textTransform: "none",
                              transition: "all 0.15s",
                              ...(isActive
                                ? { bgcolor: "blue.50", color: "blue.700", boxShadow: shadows.sm }
                                : { color: "gray.500", "&:hover": { bgcolor: "gray.50" } }),
                            }}
                          >
                            <Box component="span" sx={{ typography: "lead" }}>{item.icon}</Box>
                            {item.label}
                          </Button>
                        );
                      })}
                    </Box>
                  )}
                </Box>
              );
            })}
          </Box>

          {/* Profile footer */}
          {userProfile && (
            <Box sx={{ p: 2, borderTop: 1, borderColor: "gray.100", flexShrink: 0, bgcolor: "background.paper" }}>
              <Box sx={{ p: 1.5, background: (theme) => `linear-gradient(135deg, ${theme.palette.blue[900]}, ${theme.palette.indigo[900]})`, borderRadius: "0.75rem", color: "common.white", boxShadow: shadows.lg }}>
                <Box sx={{ typography: "micro", fontWeight: 900, opacity: 0.6, textTransform: "uppercase", mb: 0.25 }}>Logged in as</Box>
                <Box sx={{ typography: { xs: "caption", sm: "body2" }, fontWeight: { xs: 700, sm: 700 }, display: "flex", alignItems: "center", gap: 1, mb: 0.25 }}>
                  <Box
                    sx={{
                      width: 6,
                      height: 6,
                      bgcolor: "green.400",
                      borderRadius: "50%",
                      animation: "demoAppPulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
                      "@keyframes demoAppPulse": {
                        "0%, 100%": { opacity: 1 },
                        "50%": { opacity: 0.5 },
                      },
                    }}
                  />
                  {(userProfile as any).display_name}
                </Box>
                <Box sx={{ typography: "micro", opacity: 0.85, lineHeight: "normal", borderTop: 1, borderColor: (theme) => alpha(theme.palette.common.white, 0.1), pt: 0.5, mt: 0.5 }}>
                  <Box>
                    {(userProfile as any).role_name}
                    {/* Marketing User isn't territory-scoped (same reasoning as the
                        SBU badge below) -- suppress a leftover zone value too. */}
                    {(userProfile as any).zone && !isMarketingUser ? ` • ${(userProfile as any).zone.name}` : ""}
                  </Box>
                  {/* BR-OP-12: Admin/GM's sbu_id is a meaningless NOT-NULL placeholder,
                      not a real assignment -- don't display it as if it were one. Same
                      for Marketing User (found 2026-09-02): they pick an SBU per-lead
                      in the create form, not scoped to their own profile's leftover
                      value -- see docs/Lead-Management-Implementation-Plan.md. */}
                  {!ADMIN_ROLES.has((userProfile as any)?.role_name) && !isMarketingUser && (
                    <Box sx={{ typography: "micro", fontWeight: 700, color: "blue.200", textTransform: "uppercase", letterSpacing: "0.05em", mt: 0.25, bgcolor: (theme) => alpha(theme.palette.common.white, 0.1), px: 0.5, py: 0.25, borderRadius: "4px", width: "fit-content" }}>
                      SBU: {(userProfile as any).sbu?.name}
                    </Box>
                  )}
                </Box>
              </Box>
            </Box>
          )}
        </Box>
      </Box>

      {/* Top header */}
      <Box sx={{ bgcolor: "background.paper", boxShadow: shadows.sm, borderBottom: 1, borderColor: "gray.100", zIndex: 100 }}>
        <Box sx={{ maxWidth: "56rem", mx: "auto", width: "100%", px: 2, py: 1.5, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <Box sx={{ display: "flex", alignItems: "center", gap: { xs: 1, sm: 1.5 } }}>
            <IconButton
              onClick={() => setIsSidebarOpen(true)}
              sx={{ width: 40, height: 40, flexShrink: 0, borderRadius: "0.75rem", bgcolor: "gray.50", color: "gray.600", "&:hover": { bgcolor: "gray.100" }, boxShadow: shadows.sm }}
            >
              <Box component="span" sx={{ typography: "h6" }}>☰</Box>
            </IconButton>
            <Box sx={{ display: "flex", alignItems: "center", gap: { xs: 1, sm: 1.5 } }}>
              <Box component="img" src="/Cabio%20logo.jpeg" alt="Logo" sx={{ height: 40, flexShrink: 0, objectFit: "contain" }} />
              <Typography component="h1" sx={{ typography: "lead", fontWeight: 900, color: "gray.800", letterSpacing: "-0.025em", display: { xs: "none", sm: "block" } }}>
                Sales OS
              </Typography>
            </Box>
          </Box>

          <Box sx={{ display: "flex", alignItems: "center", gap: { xs: 0.5, sm: 1 }, minWidth: 0 }}>
            {/* Hidden for Marketing User: creating an Opportunity directly here
                bypasses the whole Convert/Discard review workflow this role
                exists to enforce (docs/Lead-Management-Implementation-Plan.md).
                Their own "+ New Marketing Lead" lives on the Marketing Leads
                screen instead. */}
            {!isMarketingUser && (
              <Button
                variant="contained"
                onClick={() => setShowQuickLead(true)}
                sx={{ px: { xs: 1, sm: 1.5 }, py: 1, typography: "caption", fontWeight: 900, letterSpacing: "0.05em", whiteSpace: "nowrap", bgcolor: "emerald.600", "&:hover": { bgcolor: "emerald.700" } }}
              >
                + Lead
              </Button>
            )}
            {!isMarketingUser && (
              <Button
                variant="contained"
                color="primary"
                onClick={() => setShowLogActivity(true)}
                sx={{ px: { xs: 1, sm: 1.5 }, py: 1, typography: "caption", fontWeight: 900, letterSpacing: "0.05em", whiteSpace: "nowrap" }}
              >
                + Log
              </Button>
            )}
            {/* Hidden for Marketing User: this role never owns Opportunities or
                approves gate overrides, so nothing would ever notify them --
                and clicking through a notification navigates via
                onSelectOpportunity straight into OpportunityDetailScreen, an
                escape hatch around the restricted nav. Found live during
                Group A E2E testing, 2026-09-02. */}
            {!isMarketingUser && (
              <NotificationBell
                onSelectOpportunity={handleSelectOpportunity}
                onSelectAccount={handleSelectAccount}
                onSelectMarketingLead={() => setView("marketingLeadQueue")}
                onSelectTargetPlan={(focus) => {
                  setTargetPlanFocus({ ...focus, nonce: Date.now() });
                  setView("targetPlanning");
                }}
              />
            )}
            {HELP_CONTENT[helpViewId] && (
              <IconButton
                onClick={() => setShowHelp(true)}
                aria-label="Help"
                sx={{ width: 40, height: 40, flexShrink: 0, borderRadius: "0.75rem", bgcolor: "gray.50", color: "gray.600", "&:hover": { bgcolor: "gray.100" }, boxShadow: shadows.sm }}
              >
                <Box component="span" sx={{ typography: "body1", fontWeight: 900 }}>?</Box>
              </IconButton>
            )}
            {/* Name only, shown at every width, so it is clear whose window is
                whose. */}
            {headerName && (
              <Typography
                noWrap
                title={headerName}
                sx={{ typography: "caption", fontWeight: 700, color: "gray.600", minWidth: 0, maxWidth: { xs: "7rem", sm: "12rem" }, flexShrink: 1 }}
              >
                {headerName}
              </Typography>
            )}
            <Button
              onClick={() => signOut()}
              sx={{
                bgcolor: "gray.100",
                color: "gray.600",
                "&:hover": { bgcolor: "red.50", color: "red.600" },
                fontWeight: 900,
                px: 1.25,
                py: 1,
                minWidth: 0,
              }}
            >
              <Box component="span" sx={{ display: { xs: "none", sm: "inline" }, typography: "caption", fontWeight: "inherit", letterSpacing: "0.1em", textTransform: "uppercase" }}>Sign Out</Box>
              <Box
                component="svg"
                sx={{ display: { xs: "block", sm: "none" }, width: 16, height: 16 }}
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth={2.5}
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                <polyline points="16 17 21 12 16 7" />
                <line x1="21" y1="12" x2="9" y2="12" />
              </Box>
            </Button>
          </Box>
        </Box>
      </Box>

      <LoginRemindersDialog onReview={handleReviewLoginReminders} />
      <UrgentNotificationDialog
        onSelectOpportunity={handleSelectOpportunity}
        onSelectAccount={handleSelectAccount}
        dismissedAt={urgentDialogDismissedAt}
        onDismiss={() => setUrgentDialogDismissedAt(Date.now())}
      />

      {/* Main content */}
      <Box sx={{ flex: 1, overflow: "hidden", display: "flex", flexDirection: "column", maxWidth: "56rem", mx: "auto", width: "100%" }}>
        <ErrorBoundary>
          {/* Account Management — always mounted, sub-tabbed */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "customers" ? "flex" : "none", flexDirection: "column" }}>
            {!projectDetailMode && (
              <>
                <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
                  <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                    Account Management
                  </Typography>
                </Box>
                <Box sx={{ display: "flex", alignItems: "center", gap: 1, px: 2, py: 1, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
                  <Box sx={{ display: "flex", gap: 1, flex: 1 }}>
                    {[
                      { id: "customers", label: "Customers" },
                      { id: "projects",  label: "Projects" },
                    ].map((tab) => (
                      <Button
                        key={tab.id}
                        onClick={() => { setAccountSubTab(tab.id); setProjectDetailMode(false); }}
                        sx={{
                          px: 2,
                          py: 1,
                          typography: "caption",
                          fontWeight: 900,
                          letterSpacing: "0.05em",
                          borderRadius: "0.5rem",
                          ...(accountSubTab === tab.id
                            ? { bgcolor: "primary.main", color: "common.white", "&:hover": { bgcolor: "primary.main" } }
                            : { color: "gray.400", "&:hover": { color: "gray.600", bgcolor: "gray.100" } }),
                        }}
                      >
                        {tab.label}
                      </Button>
                    ))}
                  </Box>
                  <Button
                    variant="contained"
                    color="primary"
                    onClick={() =>
                      accountSubTab === "customers"
                        ? customerCreateRef.current?.()
                        : projectCreateRef.current?.()
                    }
                    sx={{ px: 2, py: 1, typography: "caption", fontWeight: 900, letterSpacing: "0.05em", flexShrink: 0 }}
                  >
                    + Add
                  </Button>
                </Box>
              </>
            )}
            <Box sx={{ flex: 1, overflow: "hidden", display: accountSubTab === "customers" ? "flex" : "none", flexDirection: "column" }}>
              <CustomerDirectoryScreen
                onSelectAccount={handleSelectAccount}
                openCreateRef={customerCreateRef}
              />
            </Box>
            <Box sx={{ flex: 1, overflow: "hidden", display: accountSubTab === "projects" ? "flex" : "none", flexDirection: "column" }}>
              <ProjectDirectoryScreen
                onDetailModeChange={setProjectDetailMode}
                openCreateRef={projectCreateRef}
                refreshOppsRef={projectOppsRefreshRef}
                onSelectProject={setSelectedProject}
                openLogActivityRef={openLogActivityRef}
                resetDetailRef={projectResetRef}
                onSelectOpportunity={handleSelectOpportunity}
                openProjectRef={projectOpenRef}
                onDetailBack={handleBackFromProjectDetail}
              />
            </Box>
          </Box>

          {view === "customer360" && selectedAccount && (
            <Customer360Screen
              accountId={selectedAccount.id}
              initialAccount={selectedAccount as any}
              onBack={handleBack360}
              onSelectAccount={handleSelectAccount}
              onSelectOpportunity={handleSelectOpportunity}
              onSelectProject={handleSelectProject}
              initialTab={customer360InitialTab}
              highlightActivityId={highlightActivityId}
              showAllOpportunities={customer360ShowAllOpps}
              onShowAllOpportunitiesChange={setCustomer360ShowAllOpps}
            />
          )}

          {/* Opportunity Pipeline */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "opportunities" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 1 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Opportunity Pipeline
              </Typography>
              <ToggleButtonGroup
                value={pipelineViewMode}
                exclusive
                onChange={(_, value) => { if (value !== null) setPipelineViewMode(value); }}
                sx={{ border: 1, borderColor: "gray.200", borderRadius: "0.75rem", overflow: "hidden", flexShrink: 0 }}
              >
                {(["kanban", "list"] as const).map((mode) => (
                  <ToggleButton
                    key={mode}
                    value={mode}
                    disableRipple
                    sx={{
                      px: 1.5, py: 0.75, typography: "tiny", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em",
                      border: "none", color: "gray.400", bgcolor: "background.paper",
                      "&:hover": { bgcolor: "background.default" },
                      "&.Mui-selected": { bgcolor: "primary.main", color: "common.white" },
                      "&.Mui-selected:hover": { bgcolor: "primary.main" },
                    }}
                  >
                    {mode === "kanban" ? "⬛ Kanban" : "☰ List"}
                  </ToggleButton>
                ))}
              </ToggleButtonGroup>
            </Box>
            <OpportunityPipelineScreen
              onSelectOpportunity={handleSelectOpportunity}
              viewMode={pipelineViewMode}
              initialFilter={pipelineInitialFilter}
              onClearInitialFilter={() => { setPipelineInitialFilter(undefined); setPipelineReturnView(null); }}
              onBackToReport={pipelineReturnView ? handleBackFromPipelineDrill : undefined}
            />
          </Box>

          {/* Opportunity Detail — push navigation */}
          {view === "opportunityDetail" && selectedOpportunity && (
            <OpportunityDetailScreen
              opportunityId={selectedOpportunity.id}
              initialOpportunity={selectedOpportunity}
              onBack={handleBackToOpportunities}
              onOpportunityUpdate={setSelectedOpportunity}
              initialTab={selectedOpportunityInitialTab as any}
              highlightActivityId={highlightActivityId}
            />
          )}

          {/* Product Catalog — always mounted, hidden when not active */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "catalog" ? "flex" : "none", flexDirection: "column" }}>
            <ProductCatalogScreen onDrillToPipeline={handleDrillToPipeline} reopenDeactivateSignal={catalogReopenSignal} />
          </Box>

          {/* User Directory — always mounted, hidden when not active; nav entry is Admin/GM-gated */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "users" ? "flex" : "none", flexDirection: "column" }}>
            <UserDirectoryScreen />
          </Box>

          {/* Territory Map — always mounted, hidden when not active; nav entry is Admin/GM-gated */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "territories" ? "flex" : "none", flexDirection: "column" }}>
            <TerritoryAdminScreen />
          </Box>

          {/* Audit Log — always mounted, hidden when not active; nav entry is Admin/GM-gated */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "auditLog" ? "flex" : "none", flexDirection: "column" }}>
            <AuditLogScreen onSelectOpportunity={handleSelectOpportunity} onSelectAccount={handleSelectAccount} />
          </Box>

          {/* Rate Hospitals — always mounted, hidden when not active; nav entry is Admin/GM-gated.
              active gates its query so it doesn't fetch in the background. */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "rateCustomers" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Rate Customers
              </Typography>
            </Box>
            <RateCustomersScreen active={view === "rateCustomers"} />
          </Box>

          {/* Marketing Leads — Marketing User's entry screen, always mounted (for every
              role, not just Marketing User), hidden when not active. active gates the
              screen's own query -- GET /marketing-leads also marks the caller's own
              MARKETING_LEAD_ASSIGNED notifications read server-side, so it must not
              fire just because this stays mounted in the background for every user. */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "marketingLeads" ? "flex" : "none", flexDirection: "column" }}>
            <MarketingLeadEntryScreen active={view === "marketingLeads"} />
          </Box>

          {/* Marketing Lead Review Queue — always mounted, hidden when not active; not shown to Marketing User (nothing is ever assigned to them).
              active gates the screen's own query -- GET /marketing-leads also
              marks MARKETING_LEAD_ASSIGNED notifications read server-side, so
              it must not fire just because this stays mounted in the background. */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "marketingLeadQueue" ? "flex" : "none", flexDirection: "column" }}>
            <MarketingLeadReviewQueueScreen active={view === "marketingLeadQueue"} />
          </Box>

          {/* My Work (Weekly Follow-up) — always mounted, hidden when not active */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "myWork" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                My Work
              </Typography>
            </Box>
            {myWorkFromInsights && (
              <Box sx={{ px: 2, py: 0.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
                <Button
                  size="small"
                  startIcon={<ArrowBackIcon fontSize="small" />}
                  onClick={() => {
                    setMyWorkFromInsights(false);
                    setInsightsRequest({ tabId: "overdue", nonce: Date.now() });
                    setView("insights");
                  }}
                  sx={{ textTransform: "none" }}
                >
                  Back to Insights
                </Button>
              </Box>
            )}
            <MyWorkScreen
              isActive={view === "myWork"}
              onSelectAccount={handleSelectAccount}
              onSelectOpportunity={handleSelectOpportunity}
              startRequest={myWorkRequest}
            />
          </Box>

          {/* Next Actions — always mounted, hidden when not active */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "nextActions" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Next Actions
              </Typography>
            </Box>
            <NextActionsScreen
              onSelectAccount={handleSelectAccount}
              onSelectOpportunity={handleSelectOpportunity}
              initialDueBefore={nextActionsInitialDueBefore}
            />
          </Box>

          {/* Daily Activity Report — always mounted, hidden when not active; scoped per
              user's own tier (self/team/SBU/everyone), not admin-gated */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "dailyActivity" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Daily Activity Report
              </Typography>
            </Box>
            <DailyActivityReportScreen onSelectAccount={handleSelectAccount} onSelectOpportunity={handleSelectOpportunity} />
          </Box>

          {/* Insights — always mounted, hidden when not active; role-adaptive
              inside the screen itself, no admin gate on visibility (see
              docs/Insights-Dashboard-Implementation-Plan.md) */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "insights" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Insights Dashboard
              </Typography>
            </Box>
            <InsightsDashboardScreen
              isActive={view === "insights"}
              startRequest={insightsRequest}
              onOpenMyWork={(request) => {
                setMyWorkRequest({ ...request, nonce: Date.now() });
                setMyWorkFromInsights(true);
                setView("myWork");
              }}
            />
          </Box>

          {/* Reports — always mounted, hidden when not active; no admin
              gate on visibility, same reasoning as Insights above */}
          <Box sx={{ flex: 1, overflow: "hidden", display: view === "stagnantOpportunities" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Stagnant Opportunities
              </Typography>
            </Box>
            <StagnantOpportunitiesReportScreen onSelectOpportunity={handleSelectOpportunity} />
          </Box>

          <Box sx={{ flex: 1, overflow: "hidden", display: view === "noActivityCustomers" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Customer with No Activity
              </Typography>
            </Box>
            <NoActivityCustomersReportScreen isActive={view === "noActivityCustomers"} onSelectAccount={handleSelectAccount} />
          </Box>

          <Box sx={{ flex: 1, overflow: "hidden", display: view === "opportunitiesOnHold" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Opportunities On Hold
              </Typography>
            </Box>
            <OpportunitiesOnHoldReportScreen onSelectOpportunity={handleSelectOpportunity} />
          </Box>

          <Box sx={{ flex: 1, overflow: "hidden", display: view === "productPerformance" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Product Performance
              </Typography>
            </Box>
            <ProductPerformanceReportScreen onDrillToPipeline={handleDrillToPipeline} />
          </Box>

          <Box sx={{ flex: 1, overflow: "hidden", display: view === "pipelineReport" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Pipeline Report
              </Typography>
            </Box>
            <PipelineReportScreen onDrillToPipeline={handleDrillToPipeline} />
          </Box>

          <Box sx={{ flex: 1, overflow: "hidden", display: view === "salesReport" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Sales Report
              </Typography>
            </Box>
            <SalesReportScreen onDrillToPipeline={handleDrillToPipeline} />
          </Box>

          <Box sx={{ flex: 1, overflow: "hidden", display: view === "salesLossReport" ? "flex" : "none", flexDirection: "column" }}>
            <SalesLossReportScreen isActive={view === "salesLossReport"} onSelectOpportunity={handleSelectOpportunity} />
          </Box>

          {/* Mounted for Admin/GM only, so no other role asks the server for it. */}
          {ADMIN_ROLES.has((userProfile as { role_name?: string } | null)?.role_name ?? "") && (
            <Box sx={{ flex: 1, overflow: "hidden", display: view === "marginReport" ? "flex" : "none", flexDirection: "column" }}>
              <MarginReportScreen isActive={view === "marginReport"} onDrillToPipeline={handleDrillToPipeline} />
            </Box>
          )}

          <Box sx={{ flex: 1, overflow: "hidden", display: view === "targetPlanning" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Target & Coverage Planning
              </Typography>
            </Box>
            {/* Re-mounted on each plan notification click so it opens on
                that plan's quarter and SBU (Annual Target Planning D21). */}
            <TargetPlanningScreen key={targetPlanFocus?.nonce ?? 0} initialFocus={targetPlanFocus} isActive={view === "targetPlanning"} />
          </Box>

          {/* Mounted only while open: leaving the page stops the video. */}
          {view === "trainingVideos" && (
            <Box sx={{ flex: 1, overflow: "hidden", display: "flex", flexDirection: "column" }}>
              <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
                <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                  Training Videos
                </Typography>
              </Box>
              <TrainingVideosScreen />
            </Box>
          )}

          <Box sx={{ flex: 1, overflow: "hidden", display: view === "brandTargetTracking" ? "flex" : "none", flexDirection: "column" }}>
            <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
              <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
                Brand Target Tracking
              </Typography>
            </Box>
            <BrandTargetTrackingScreen />
          </Box>
        </ErrorBoundary>
      </Box>

      <QuickLeadModal
        isOpen={showQuickLead}
        onClose={() => setShowQuickLead(false)}
        onCreated={() => {
          projectOppsRefreshRef.current?.();
          queryClient.invalidateQueries({ queryKey: ["pipeline"] });
        }}
        sbuId={(userProfile as any)?.sbu?.id}
        initialAccountId={
          view === "customer360" ? selectedAccount?.id :
          view === "opportunityDetail" ? (selectedOpportunity as PipelineOpportunity | null)?.account?.id :
          projectDetailMode ? selectedProject?.account.id :
          undefined
        }
        initialProjectId={projectDetailMode ? selectedProject?.id : undefined}
      />
      <LogActivityModal
        isOpen={showLogActivity}
        onClose={() => setShowLogActivity(false)}
        accountId={
          view === "customer360" ? selectedAccount?.id :
          view === "opportunityDetail" ? (selectedOpportunity as PipelineOpportunity | null)?.account?.id :
          projectDetailMode ? selectedProject?.account.id :
          undefined
        }
        opportunityId={view === "opportunityDetail" ? selectedOpportunity?.id : undefined}
        projectId={projectDetailMode ? selectedProject?.id : undefined}
        projectName={projectDetailMode ? selectedProject?.name : undefined}
        currentUserId={(userProfile as any)?.id}
      />
      <HelpDrawer isOpen={showHelp} onClose={() => setShowHelp(false)} viewId={helpViewId} />
    </Box>
  );
}
