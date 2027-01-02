// Every screen and pop-up that can carry help, in the order the Help Pages
// screen lists them (In-App Help Editor plan D5, D14). `id` is the help_page
// view_id.
import { getNavSections, MARKETING_NAV_SECTIONS } from "./navSections";

export interface HelpScreen {
  id: string;
  label: string;
  // What a new page is titled, before " — Help".
  titleName: string;
  popup?: boolean;
  // A record page or a second text, listed under the screen it belongs to.
  child?: boolean;
}

export interface HelpScreenGroup {
  title: string;
  screens: HelpScreen[];
}

const screen = (id: string, label: string, extra: Partial<HelpScreen> = {}): HelpScreen => ({
  id,
  label,
  titleName: label,
  ...extra,
});

// D16: Product Catalog's second text, which the server sends to Admin and
// General Manager only. The `?` panel on Product Catalog shows it below the
// general help.
export const CATALOG_ADMIN_HELP_ID = "catalogAdmin";

const EXTRA_ROWS: Record<string, HelpScreen[]> = {
  catalog: [screen(CATALOG_ADMIN_HELP_ID, "Product Catalog (Admin and GM)", { child: true })],
  customers: [
    screen("customer360", "Customer 360", { child: true }),
    screen("projectDetail", "Project page", { child: true }),
  ],
  opportunities: [screen("opportunityDetail", "Opportunity page", { child: true })],
};

export const POPUP_SCREENS: HelpScreen[] = [
  screen("popup_logActivity", "Log Activity", { popup: true }),
  screen("popup_closeNextAction", "Close Next Action", { popup: true }),
  screen("popup_whyThisChange", "Why this change? (stage or status)", { popup: true, titleName: "Why this change?" }),
  screen("popup_whyThisChangeProducts", "Why this change? (products)", { popup: true }),
  screen("popup_firstActivity", "First activity", { popup: true }),
  screen("popup_editOpportunity", "Edit Opportunity", { popup: true }),
  screen("popup_newStakeholder", "New Stakeholder", { popup: true }),
  screen("popup_newCustomer", "New Customer", { popup: true }),
  screen("popup_newOpportunity", "New Opportunity", { popup: true }),
];

// "SALES EXECUTION" -> "Sales Execution"
const titleCase = (text: string) => text.toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase());

// The two menus share an item, which is listed once.
const adminIds = new Set(getNavSections(true).flatMap((section) => section.items.map((item) => item.id)));
const marketingOnly = MARKETING_NAV_SECTIONS.map((section) => ({
  ...section,
  items: section.items.filter((item) => !adminIds.has(item.id)),
}));

export const HELP_SCREEN_GROUPS: HelpScreenGroup[] = [
  ...[...getNavSections(true), ...marketingOnly].map((section) => ({
    title: titleCase(section.title),
    screens: section.items.flatMap((item) => [screen(item.id, item.label), ...(EXTRA_ROWS[item.id] ?? [])]),
  })),
  { title: "Pop-ups", screens: POPUP_SCREENS },
];
