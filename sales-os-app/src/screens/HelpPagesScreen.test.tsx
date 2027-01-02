// The Help Pages list: every screen is on it, and its buttons follow whether
// that screen has help (In-App Help Editor plan D5, D8). Then the two editing
// tabs (How do I page plan, step 3). Who may save is tested on the server.
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import HelpPagesScreen from "./HelpPagesScreen";
import { listHelpFaqs, listHelpPages, saveHelpFaq, saveHelpPage, saveHelpQuestionOrder } from "../services/helpPages";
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
    { ...question("d", "Task?"), is_common_task: true, screens: ["customers", "insights"] },
  ]),
  saveHelpPage: vi.fn(async () => ({})),
  saveHelpQuestionOrder: vi.fn(async () => ({})),
  saveHelpFaq: vi.fn(async () => ({})),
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
    expect(row("insights").getByRole("button", { name: "Add help: Insights Dashboard" })).toBeTruthy();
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
    expect(text).not.toMatch(/Hidden\?/);
    // A common task comes last, as a related question (How do I page D9).
    expect(text.indexOf("Related questions")).toBeLessThan(text.indexOf("Task?"));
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

describe("Help Pages editing", () => {
  const editCustomers = async () => {
    const user = userEvent.setup();
    open();
    await user.click(await screen.findByRole("button", { name: "Edit help: Account Management" }));
    await screen.findByLabelText("Title");
    return user;
  };
  const faqsTab = async () => {
    const user = userEvent.setup();
    open();
    await screen.findByTestId("help-row-customers");
    await user.click(screen.getByRole("tab", { name: "FAQs" }));
    return user;
  };

  it("saves a screen's own text, and warns once if someone changed it meanwhile", async () => {
    const user = await editCustomers();
    vi.mocked(listHelpPages).mockResolvedValue([
      { view_id: "customers", title: "Theirs", purpose: "Customers.", manager_note: null, question_order: ["b", "a"] },
    ]);
    await user.click(screen.getByRole("button", { name: "Save" }));
    expect(await screen.findByText(/Someone else has changed this help/)).toBeTruthy();
    expect(saveHelpPage).not.toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Save" }));
    await vi.waitFor(() =>
      expect(saveHelpPage).toHaveBeenCalledWith("customers", {
        title: "Account Management — Help",
        purpose: "Customers.",
        manager_note: null,
      }),
    );
  }, 20000);

  it("lists the screen's questions, hidden ones marked, and saves a new order", async () => {
    const user = await editCustomers();
    expect(screen.getByText("Hidden")).toBeTruthy();
    expect(screen.queryByText("Task?")).toBeNull();
    await user.click(screen.getByRole("button", { name: "Move down: First?" }));
    await vi.waitFor(() => expect(saveHelpQuestionOrder).toHaveBeenCalledWith("customers", ["a", "b", "c"]));
  }, 20000);

  it("keeps unsaved screen text while a question is added", async () => {
    const user = await editCustomers();
    await user.type(screen.getByLabelText("Tip for managers (optional)"), "Tip");
    await user.click(screen.getByRole("button", { name: "Add question" }));
    await user.type(screen.getByLabelText("Question"), "New?");
    await user.type(screen.getByLabelText("Answer"), "Yes.");
    await user.click(screen.getAllByRole("button", { name: "Save" })[0]);
    await vi.waitFor(() =>
      expect(saveHelpFaq).toHaveBeenCalledWith(null, expect.objectContaining({ question: "New?", screens: ["customers"] })),
    );
    expect(await screen.findByDisplayValue("Tip")).toBeTruthy();
  }, 20000);

  it("hides a question on one screen at once, and names the screens first for several", async () => {
    const user = await faqsTab();
    await user.click(screen.getByRole("button", { name: "Hide: First?" }));
    await vi.waitFor(() => expect(saveHelpFaq).toHaveBeenCalledWith("b", expect.objectContaining({ is_hidden: true })));
    vi.mocked(saveHelpFaq).mockClear();
    await user.click(screen.getByRole("button", { name: "Hide: Task?" }));
    const ask = await screen.findByRole("dialog");
    expect(within(ask).getByText("Insights Dashboard")).toBeTruthy();
    expect(saveHelpFaq).not.toHaveBeenCalled();
    await user.click(within(ask).getByRole("button", { name: "Hide" }));
    await vi.waitFor(() => expect(saveHelpFaq).toHaveBeenCalledWith("d", expect.objectContaining({ is_hidden: true })));
  }, 20000);

  it("searches questions and answers, and ✕ brings the list back", async () => {
    const user = await faqsTab();
    const box = screen.getByLabelText("Search questions and answers");
    await user.type(box, "answer first");
    expect(screen.getByText("First?")).toBeTruthy();
    expect(screen.queryByText("Second?")).toBeNull();
    await user.type(box, " zzz");
    expect(screen.getByText("No question matches your search.")).toBeTruthy();
    await user.click(screen.getByRole("button", { name: "Clear search" }));
    expect(screen.getByText("Second?")).toBeTruthy();
  }, 20000);

  it("names the screens a question is being taken off before saving", async () => {
    const user = await faqsTab();
    await user.click(screen.getByRole("button", { name: "Edit: Task?" }));
    await user.click(await screen.findByLabelText("Screens"));
    await user.click(screen.getByRole("option", { name: "Insights Dashboard" }));
    await user.keyboard("{Escape}");
    await user.click(screen.getByRole("button", { name: "Save" }));
    const ask = screen.getByRole("dialog");
    expect(within(ask).getByText(/Insights Dashboard \(being removed\)/)).toBeTruthy();
    expect(saveHelpFaq).not.toHaveBeenCalled();
  }, 20000);

  it("holds Add and Edit while a question is opening, and says so if it can't be opened", async () => {
    const user = await editCustomers();
    let fail = () => {};
    vi.mocked(listHelpPages).mockImplementationOnce(
      () => new Promise((_, reject) => (fail = () => reject(new Error("offline")))),
    );
    await user.click(screen.getByRole("button", { name: "Edit: First?" }));
    expect(screen.getByRole<HTMLButtonElement>("button", { name: "Add question" }).disabled).toBe(true);
    expect(screen.getByRole<HTMLButtonElement>("button", { name: "Edit: Second?" }).disabled).toBe(true);
    fail();
    expect(await screen.findByText(/could not be opened/)).toBeTruthy();
  }, 20000);

  it("does not open a question after the screen has been left", async () => {
    const user = await editCustomers();
    let finish = () => {};
    vi.mocked(listHelpPages).mockImplementationOnce(() => new Promise((done) => (finish = () => done([]))));
    await user.click(screen.getByRole("button", { name: "Edit: First?" }));
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    finish();
    await new Promise((done) => setTimeout(done, 50));
    expect(screen.queryByLabelText("Answer")).toBeNull();
    expect(screen.getByRole("tab", { name: "FAQs" })).toBeTruthy();
  }, 20000);

  it("does not open a question after the tab has been changed", async () => {
    const user = await faqsTab();
    let finish = () => {};
    vi.mocked(listHelpPages).mockImplementationOnce(() => new Promise((done) => (finish = () => done([]))));
    await user.click(screen.getByRole("button", { name: "Edit: First?" }));
    await user.click(screen.getByRole("tab", { name: "By screen" }));
    finish();
    await new Promise((done) => setTimeout(done, 50));
    expect(screen.queryByLabelText("Answer")).toBeNull();
  }, 20000);

  it("does not ask about screens once the user has left Help Pages", async () => {
    const user = userEvent.setup();
    const client = new QueryClient();
    const page = (active: boolean) => (
      <QueryClientProvider client={client}>
        <HelpPagesScreen active={active} />
      </QueryClientProvider>
    );
    const view = render(page(true));
    await user.click(await screen.findByRole("tab", { name: "FAQs" }));
    let finish = () => {};
    vi.mocked(listHelpFaqs).mockImplementationOnce(
      () => new Promise((done) => (finish = () => done([{ ...question("d", "Task?"), screens: ["customers", "insights"] }]))),
    );
    await user.click(screen.getByRole("button", { name: "Hide: Task?" }));
    view.rerender(page(false));
    view.rerender(page(true)); // back again before the slow read finishes
    finish();
    await new Promise((done) => setTimeout(done, 50));
    expect(screen.queryByRole("dialog")).toBeNull();
  }, 20000);

  it("names a screen someone else has just added before a second Save takes the question off it", async () => {
    const user = await faqsTab();
    await user.click(screen.getByRole("button", { name: "Edit: First?" }));
    await screen.findByLabelText("Answer");
    vi.mocked(listHelpFaqs).mockResolvedValueOnce([{ ...question("b", "First?"), screens: ["customers", "insights"] }]);
    await user.click(screen.getByRole("button", { name: "Save" }));
    await screen.findByText(/Someone else has changed this help/);
    await user.click(screen.getByRole("button", { name: "Save" }));
    const ask = await screen.findByRole("dialog");
    expect(within(ask).getByText(/Insights Dashboard \(being removed\)/)).toBeTruthy();
    expect(saveHelpFaq).not.toHaveBeenCalled();
  }, 20000);

  it("shows the server's reason when a save is refused", async () => {
    const user = await faqsTab();
    vi.mocked(saveHelpFaq).mockRejectedValueOnce({ response: { data: { message: "Choose at least one screen." } } });
    await user.click(screen.getByRole("button", { name: "Add question" }));
    await user.click(screen.getByRole("button", { name: "Save" }));
    expect(await screen.findByText("Choose at least one screen.")).toBeTruthy();
  }, 20000);
});
