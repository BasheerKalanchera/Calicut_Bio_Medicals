// The side menu. Kept here, not in DemoApp.tsx, because the Help Pages screen
// lists every screen from the same lists.

// Product Catalog sits in a different nav section depending on the role:
// Admin/GM manage it (Administration, alongside the other admin screens),
// everyone else only browses it (Sales Execution, a day-to-day activity) --
// see getNavSections below.
const CATALOG_NAV_ITEM = { id: "catalog", label: "Product Catalog", icon: "📦" };
// Always the last item under Sales Execution (Training Videos plan D12). The
// id is the page's old name, kept so its saved help keeps its key.
const HOW_DO_I_NAV_ITEM = { id: "trainingVideos", label: "How do I…?", icon: "💡" };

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
export function getNavSections(isAdmin: boolean) {
  if (isAdmin) {
    return [
      { title: "SALES EXECUTION", items: [...SALES_EXECUTION_ITEMS, HOW_DO_I_NAV_ITEM] },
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
          { id: "helpPages",   label: "Help Pages",      icon: "❓" },
        ],
      },
    ];
  }
  return [
    { title: "SALES EXECUTION", items: [...SALES_EXECUTION_ITEMS, CATALOG_NAV_ITEM, HOW_DO_I_NAV_ITEM] },
    REPORTS_SECTION,
  ];
}

// Marketing User has zero pipeline visibility (docs/Lead-Management-
// Implementation-Plan.md) -- rather than adding one nav item to the normal
// sections above, their whole sidebar is replaced with just this. Every
// other view (customers, opportunities, catalog, ...) stays unreachable
// since nothing in their nav links to it -- the always-mounted screens
// underneath are simply never shown display:flex for this role.
export const MARKETING_NAV_SECTIONS = [
  {
    title: "MARKETING",
    items: [{ id: "marketingLeads", label: "Marketing Leads", icon: "📥" }, HOW_DO_I_NAV_ITEM],
  },
];
