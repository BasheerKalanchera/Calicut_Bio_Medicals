// The Help Pages list: every screen is on it, and its buttons follow whether
// that screen has help (In-App Help Editor plan D5, D8).
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { onlineManager, QueryClient, QueryClientProvider } from "@tanstack/react-query";
import HelpPagesScreen from "./HelpPagesScreen";
import { listHelpPages, saveHelpPage } from "../services/helpPages";
import { getNavSections, MARKETING_NAV_SECTIONS } from "../utils/navSections";
import { HELP_SCREEN_GROUPS, POPUP_SCREENS } from "../utils/helpScreens";

vi.mock("../services/helpPages", () => ({
  listHelpPages: vi.fn(async () => [
    { view_id: "customers", title: "Account Management — Help", sections: [{ heading: "What this page is for", body: "Customers." }], manager_note: null },
  ]),
  saveHelpPage: vi.fn(async () => {
    throw { response: { data: { detail: "Section 1 needs both a heading and some text." } } };
  }),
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

  it("offers Edit and Preview where there is help, and Add where there is none", async () => {
    open();
    await screen.findByTestId("help-row-customers");
    expect(row("customers").getByRole("button", { name: "Edit help: Account Management" })).toBeTruthy();
    expect(row("customers").getByRole("button", { name: "Preview help: Account Management" })).toBeTruthy();
    expect(row("insights").getByRole("button", { name: "Add help: Insights Dashboard" })).toBeTruthy();
    expect(row("insights").getByText("No help yet")).toBeTruthy();
    expect(row("insights").queryByRole("button", { name: /Preview/ })).toBeNull();
  });

  it("fills in the title and first heading on Add, previews unsaved text, and shows the server's refusal", async () => {
    const user = userEvent.setup();
    open();
    await user.click(await screen.findByRole("button", { name: "Add help: Insights Dashboard" }));
    expect(((await screen.findByLabelText("Title")) as HTMLInputElement).value).toBe("Insights Dashboard — Help");
    expect((screen.getByLabelText("Heading") as HTMLInputElement).value).toBe("What this page is for");

    fireEvent.change(screen.getByLabelText("Text"), { target: { value: "Numbers at a glance." } });
    await user.click(screen.getByRole("button", { name: "Preview" }));
    expect(within(screen.getByRole("presentation")).getByText("Numbers at a glance.")).toBeTruthy();
    await user.click(screen.getByRole("button", { name: "Close help" }));

    await user.click(await screen.findByRole("button", { name: "Save" }));
    expect(await screen.findByText("Section 1 needs both a heading and some text.")).toBeTruthy();
    expect(saveHelpPage).toHaveBeenCalledWith("insights", {
      title: "Insights Dashboard — Help",
      sections: [{ heading: "What this page is for", body: "Numbers at a glance." }],
      manager_note: null,
    });
  }, 20000); // a whole screen with MUI fields is slow to drive in jsdom

  it("edits the help as it stands now, not as the app first loaded it", async () => {
    const user = userEvent.setup();
    open();
    await screen.findByTestId("help-row-customers");
    vi.mocked(listHelpPages).mockResolvedValueOnce([
      { view_id: "customers", title: "Rewritten since", sections: [{ heading: "H", body: "B" }], manager_note: null },
    ]);
    await user.click(row("customers").getByRole("button", { name: "Edit help: Account Management" }));
    expect(((await screen.findByLabelText("Title")) as HTMLInputElement).value).toBe("Rewritten since");
  }, 20000);

  it("does not open old help when it cannot be re-read, and keeps the list", async () => {
    const user = userEvent.setup();
    open();
    await screen.findByTestId("help-row-customers");
    vi.mocked(listHelpPages).mockRejectedValueOnce(new Error("offline"));
    await user.click(row("customers").getByRole("button", { name: "Edit help: Account Management" }));
    expect(await screen.findByText(/could not be opened/)).toBeTruthy();
    expect(screen.queryByLabelText("Title")).toBeNull();
    expect(screen.getByTestId("help-row-customers")).toBeTruthy();
  }, 20000);

  it("warns once if the help changed while the draft was open, then saves", async () => {
    const user = userEvent.setup();
    open();
    await user.click(await screen.findByRole("button", { name: "Edit help: Account Management" }));
    await screen.findByLabelText("Title");
    const theirs = [{ view_id: "customers", title: "Theirs", sections: [{ heading: "H", body: "B" }], manager_note: null }];
    vi.mocked(listHelpPages).mockResolvedValueOnce(theirs).mockResolvedValueOnce(theirs);

    await user.click(screen.getByRole("button", { name: "Save" }));
    expect(await screen.findByText(/Someone else has changed this help/)).toBeTruthy();
    expect(saveHelpPage).not.toHaveBeenCalled();

    await user.click(screen.getByRole("button", { name: "Save" }));
    await vi.waitFor(() => expect(saveHelpPage).toHaveBeenCalledTimes(1));
  }, 20000);

  it("fails with a message when there is no connection, instead of waiting", async () => {
    const user = userEvent.setup();
    open();
    await screen.findByTestId("help-row-customers");
    onlineManager.setOnline(false);
    vi.mocked(listHelpPages).mockRejectedValueOnce(new Error("offline"));
    await user.click(row("customers").getByRole("button", { name: "Edit help: Account Management" }));
    expect(await screen.findByText(/could not be opened/)).toBeTruthy();
    onlineManager.setOnline(true);
  }, 20000);

  it("locks the page while a save is running", async () => {
    const user = userEvent.setup();
    vi.mocked(saveHelpPage).mockImplementationOnce(() => new Promise(() => {}));
    open();
    await user.click(await screen.findByRole("button", { name: "Edit help: Account Management" }));
    await user.click(await screen.findByRole("button", { name: "Save" }));
    expect((screen.getByRole("group") as HTMLFieldSetElement).disabled).toBe(true);
  }, 20000);
});
