// The Help Pages list: every screen is on it, and its buttons follow whether
// that screen has help (In-App Help Editor plan D5, D8). Editing is off until
// the How do I page plan's step 3.
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import HelpPagesScreen from "./HelpPagesScreen";
import { listHelpPages } from "../services/helpPages";
import { getNavSections, MARKETING_NAV_SECTIONS } from "../utils/navSections";
import { HELP_SCREEN_GROUPS, POPUP_SCREENS } from "../utils/helpScreens";

const question = (id: string, heading: string) => ({
  id, question: heading, answer: `${heading} answer`, audience: "EVERYONE", is_common_task: false, screens: ["customers"], is_hidden: false,
});

vi.mock("../services/helpPages", () => ({
  listHelpPages: vi.fn(async () => [
    { view_id: "customers", title: "Account Management — Help", purpose: "Customers.", manager_note: null, question_order: ["b", "a"] },
  ]),
  listHelpFaqs: vi.fn(async () => [
    question("a", "Second?"),
    question("b", "First?"),
    { ...question("c", "Hidden?"), is_hidden: true },
    { ...question("d", "Task?"), is_common_task: true },
  ]),
}));

const open = () =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <HelpPagesScreen />
    </QueryClientProvider>,
  );
const row = (id: string) => within(screen.getByTestId(`help-row-${id}`));

beforeEach(() => vi.clearAllMocks());

describe("Help Pages screen list", () => {
  const listed = HELP_SCREEN_GROUPS.flatMap((g) => g.screens.map((s) => s.id));

  it("has every menu screen, Help Pages included, for every role", () => {
    const menu = [...getNavSections(true), ...getNavSections(false), ...MARKETING_NAV_SECTIONS]
      .flatMap((section) => section.items.map((item) => item.id));
    for (const id of menu) expect(listed).toContain(id);
    expect(listed).toContain("helpPages");
  });

  it("has the record pages, pop-ups and the Admin catalog text, 38 rows in all, each once", () => {
    expect(listed[listed.indexOf("catalog") + 1]).toBe("catalogAdmin");
    for (const id of ["customer360", "opportunityDetail", "projectDetail"]) expect(listed).toContain(id);
    expect(POPUP_SCREENS).toHaveLength(9);
    expect(listed).toHaveLength(38);
    expect(new Set(listed).size).toBe(38);
  });

  it("offers Preview where there is help, with Add and Edit switched off", async () => {
    open();
    await screen.findByTestId("help-row-customers");
    expect(screen.getByText(/Editing help is switched off/)).toBeTruthy();
    expect((row("customers").getByRole("button", { name: "Edit help: Account Management" }) as HTMLButtonElement).disabled).toBe(true);
    expect((row("insights").getByRole("button", { name: "Add help: Insights Dashboard" }) as HTMLButtonElement).disabled).toBe(true);
    expect(row("insights").getByText("No help yet")).toBeTruthy();
    expect(row("insights").queryByRole("button", { name: /Preview/ })).toBeNull();
  });

  it("previews the purpose, then the questions in the screen's order, without hidden ones or common tasks", async () => {
    const user = userEvent.setup();
    open();
    await user.click(await screen.findByRole("button", { name: "Preview help: Account Management" }));
    const help = screen.getByRole("presentation");
    expect(within(help).getByText("Customers.")).toBeTruthy();
    const text = help.textContent ?? "";
    expect(text.indexOf("First?")).toBeLessThan(text.indexOf("Second?"));
    expect(text).not.toMatch(/Hidden\?|Task\?/);
  }, 20000);

  it("reads the help again each time the page is opened", async () => {
    const client = new QueryClient();
    const page = (active: boolean) => (
      <QueryClientProvider client={client}>
        <HelpPagesScreen active={active} />
      </QueryClientProvider>
    );
    const { rerender } = render(page(true));
    await screen.findByTestId("help-row-customers");
    const before = vi.mocked(listHelpPages).mock.calls.length;
    rerender(page(false));
    rerender(page(true));
    await vi.waitFor(() => expect(vi.mocked(listHelpPages).mock.calls.length).toBeGreaterThan(before));
  });
});
