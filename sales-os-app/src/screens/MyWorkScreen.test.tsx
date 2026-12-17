// My Work: what each tab opens on, the drop-down choices and their counts, and
// the two links in from Insights (My Work redesign plan sections 3 and 6).
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import MyWorkScreen from "./MyWorkScreen";
import { getWeeklyFollowup } from "../services/reporting";
import type { MyWorkRequest } from "../types/reporting";
import type {
  ReminderResponse,
  WeeklyFollowupOpportunityRow,
  WeeklyFollowupResponse,
} from "../types/api-aliases";

vi.mock("../services/reporting", () => ({ getWeeklyFollowup: vi.fn() }));
vi.mock("../services/masterData", () => ({ listRepUsers: vi.fn(async () => []) }));
vi.mock("../contexts/AuthContext", () => ({
  useAuth: () => ({ userProfile: { id: "me", role_name: "Sales Staff" } }),
}));
vi.mock("../components/CloseReminderModal", () => ({ default: () => null }));
vi.mock("../components/LogActivityModal", () => ({ default: () => null }));

// Made-up rows.
function opp(name: string, chance: number, over: Partial<WeeklyFollowupOpportunityRow> = {}): WeeklyFollowupOpportunityRow {
  return {
    opportunity_id: name,
    opportunity_name: name,
    account_id: "a1",
    account_name: "City Hospital",
    stage_name: "Demo",
    status_code: "ACTIVE",
    win_probability: String(chance),
    value_lakhs: "10",
    days_since_contact: 40,
    days_past_closing: null,
    ...over,
  } as WeeklyFollowupOpportunityRow;
}

function action(text: string, due: string): ReminderResponse {
  return {
    id: text,
    reminder_text: text,
    due_date: due,
    activity: { account: null, opportunity: null },
  } as unknown as ReminderResponse;
}

const list = (rows: WeeklyFollowupOpportunityRow[]) => ({ count: rows.length, value_lakhs: String(rows.length * 10), rows });
const actions = (rows: ReminderResponse[]) => ({ count: rows.length, rows });

const hot = opp("SonoScape hot", 80);
const warm = opp("SonoScape warm", 50);
const held = opp("SonoScape held", 90, { status_code: "ON_HOLD" });

const response: WeeklyFollowupResponse = {
  user_id: "me",
  idle_days: 30,
  today: "2026-12-17",
  week_end: "2026-12-20",
  all_opportunities: list([hot, warm, held]),
  high_priority: list([hot, warm]),
  closing_date_passed: list([{ ...warm, days_past_closing: 5 }]),
  not_visited: list([hot, warm]),
  overdue_next_actions: actions([action("Call back", "2026-12-14T10:00:00+05:30")]),
  next_actions_this_week: actions([action("Send quote", "2026-12-18T10:00:00+05:30")]),
  next_actions_later: actions([action("Plan demo", "2026-12-28T10:00:00+05:30")]),
  planning_period: "2026-Q3",
  planned_customers: {
    count: 1,
    rows: [{
      account_id: "a1",
      account_name: "City Hospital",
      last_visit_date: null,
      next_action_due: null,
      visit_frequency: "MONTHLY",
      behind_plan: true,
    }],
  },
};

const client = () => new QueryClient({ defaultOptions: { queries: { retry: false } } });

function open() {
  const queryClient = client();
  const view = (request: MyWorkRequest | null) => (
    <QueryClientProvider client={queryClient}>
      <MyWorkScreen isActive startRequest={request} onSelectAccount={() => {}} onSelectOpportunity={() => {}} />
    </QueryClientProvider>
  );
  const { rerender } = render(view(null));
  // A link from Insights reaches the screen after it is already mounted.
  return (request: MyWorkRequest) => rerender(view(request));
}

const tab = (name: string) => userEvent.click(screen.getByRole("button", { name }));
const dropDown = () => screen.getByRole("combobox", { name: /List/ });

async function choices() {
  await userEvent.click(dropDown());
  const found = within(screen.getByRole("listbox")).getAllByRole("option").map((o) => o.textContent);
  await userEvent.keyboard("{Escape}");
  return found;
}

async function pick(name: string) {
  await userEvent.click(dropDown());
  await userEvent.click(screen.getByRole("option", { name }));
}

beforeEach(() => {
  vi.mocked(getWeeklyFollowup).mockResolvedValue(response);
  // The simulated page has no scrolling.
  Element.prototype.scrollTo = () => {};
});

describe("My Work", () => {
  it("opens on Summary, with the customers behind plan counted", async () => {
    open();
    expect(await screen.findByText("1 never visited · 1 behind plan · 0 overdue next action")).toBeInTheDocument();
    expect(screen.queryByRole("combobox")).toBeNull();
  });

  it("counts a customer's next action due today as overdue", async () => {
    const [row] = response.planned_customers.rows;
    vi.mocked(getWeeklyFollowup).mockResolvedValue({
      ...response,
      planned_customers: { count: 1, rows: [{ ...row, next_action_due: "2026-12-17T10:00:00+05:30" }] },
    });
    open();
    expect(await screen.findByText("1 never visited · 1 behind plan · 1 overdue next action")).toBeInTheDocument();
  });

  it("opens My Opportunities on All and counts every choice", async () => {
    open();
    await screen.findByText(/never visited/);
    await tab("My Opportunities");
    expect(dropDown()).toHaveTextContent("All (3)");
    expect(screen.getByText("On Hold")).toBeInTheDocument();
    expect(await choices()).toEqual([
      "All (3)",
      "High Priority (2)",
      "70%+ (1)",
      "Closing date passed (1)",
      "Not visited in 30 days (2)",
    ]);
  });

  it("shows only 70 % and above under 70%+", async () => {
    open();
    await screen.findByText(/never visited/);
    await tab("My Opportunities");
    await pick("70%+ (1)");
    expect(screen.getByRole("button", { name: "SonoScape hot" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "SonoScape warm" })).toBeNull();
  });

  it("shows the days box only on the Not visited choice", async () => {
    open();
    await screen.findByText(/never visited/);
    await tab("My Opportunities");
    expect(screen.queryByLabelText("Not visited for (days)")).toBeNull();
    await pick("Not visited in 30 days (2)");
    expect(screen.getByLabelText("Not visited for (days)")).toHaveValue(30);
  });

  it("opens My Next Actions on All, overdue first", async () => {
    open();
    await screen.findByText(/never visited/);
    await tab("My Next Actions");
    expect(dropDown()).toHaveTextContent("All (3)");
    const text = document.body.textContent ?? "";
    expect(text.indexOf("Call back")).toBeLessThan(text.indexOf("Send quote"));
    expect(text.indexOf("Send quote")).toBeLessThan(text.indexOf("Plan demo"));
    expect(screen.getByText("3 days overdue")).toBeInTheDocument();
    expect(await choices()).toEqual(["All (3)", "Overdue (1)", "Due this week (1)", "Due later (1)"]);
  });

  it("marks a customer behind plan and shows the planned visits", async () => {
    open();
    await screen.findByText(/never visited/);
    await tab("My Customers");
    expect(screen.getByText("Behind plan")).toBeInTheDocument();
    expect(screen.getByText("Monthly")).toBeInTheDocument();
  });

  it("opens a Summary box's own choice", async () => {
    open();
    await userEvent.click(await screen.findByRole("button", { name: /Closing date passed/ }));
    expect(dropDown()).toHaveTextContent("Closing date passed (1)");
  });

  it("opens Closing date passed from the Insights link", async () => {
    const link = open();
    await screen.findByText(/never visited/);
    link({ userId: "me", tabId: "opportunities", listId: "closing-date-passed", nonce: 1 });
    expect(await screen.findByRole("combobox", { name: /List/ })).toHaveTextContent("Closing date passed (1)");
  });

  it("opens Overdue from the Insights link", async () => {
    const link = open();
    await screen.findByText(/never visited/);
    link({ userId: "me", tabId: "next-actions", listId: "overdue", nonce: 2 });
    expect(await screen.findByRole("combobox", { name: /List/ })).toHaveTextContent("Overdue (1)");
  });
});
