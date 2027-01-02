// "How do I…?": which screens and questions are listed, search, and the Videos
// tab (How do I page plan D1 to D6). Who may read what is tested on the server.
import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import HowDoIScreen from "./HowDoIScreen";

const page = (view_id: string, purpose: string) => ({ view_id, title: "Help", purpose, manager_note: null, question_order: [] });
const question = (id: string, heading: string, screens: string[], extra = {}) => ({
  id, question: heading, answer: `${heading} answer`, audience: "EVERYONE", is_common_task: false, screens, is_hidden: false, ...extra,
});

vi.mock("../services/helpPages", () => ({
  listHelpPages: vi.fn(async () => [
    page("customers", "About accounts."),
    page("customer360", "About one account."),
    page("users", "About people."),
    page("popup_logActivity", "About logging."),
  ]),
  listHelpFaqs: vi.fn(async () => [
    question("a", "Shared?", ["customers", "customer360"]),
    question("b", "Hidden?", ["customers"], { is_hidden: true }),
    question("c", "Task?", ["customers"], { is_common_task: true }),
  ]),
}));
vi.mock("./TrainingVideosScreen", () => ({ default: () => <p>video list</p> }));

const open = (menuIds: string[], isMarketingUser = false) =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <HowDoIScreen menuIds={menuIds} isMarketingUser={isMarketingUser} />
    </QueryClientProvider>,
  );

describe("How do I…?", () => {
  it("lists common tasks, then only the screens on the menu, their record pages and the pop-ups", async () => {
    open(["customers"]);
    expect(await screen.findByRole("button", { name: "Task?" })).toBeTruthy();
    for (const name of ["Account Management", "Customer 360", "Log Activity"]) {
      expect(screen.getByRole("button", { name })).toBeTruthy();
    }
    expect(screen.queryByRole("button", { name: "User Directory" })).toBeNull();
  }, 20000);

  it("shows one result, naming both screens, for a shared question, and none for a hidden one", async () => {
    const user = userEvent.setup();
    open(["customers"]);
    await screen.findByRole("button", { name: "Task?" });
    await user.type(screen.getByLabelText("Search for an answer"), "shared");
    const result = screen.getByRole("button", { name: /Shared\?/ });
    expect(result.textContent).toContain("Account Management, Customer 360");
    await user.click(result);
    expect(await screen.findByText("Shared? answer")).toBeTruthy();
    await user.clear(screen.getByLabelText("Search for an answer"));
    await user.type(screen.getByLabelText("Search for an answer"), "hidden");
    expect(screen.getByText("No answer matches your search.")).toBeTruthy();
  }, 20000);

  it("does not search the app's own headings, and names a common task's record page", async () => {
    const user = userEvent.setup();
    open(["customers"]);
    await screen.findByRole("button", { name: "Task?" });
    const box = screen.getByLabelText("Search for an answer");
    await user.type(box, "what page");
    expect(screen.getByText("No answer matches your search.")).toBeTruthy();
    await user.clear(box);
    await user.type(box, "task");
    expect(screen.getByRole("button", { name: /Task\?/ }).textContent).toContain("Common task, Account Management");
  }, 20000);

  it("has a Videos tab that holds the video list only while selected", async () => {
    const user = userEvent.setup();
    open(["customers"]);
    expect(screen.queryByText("video list")).toBeNull();
    await user.click(screen.getByRole("tab", { name: "Videos" }));
    expect(screen.getByText("video list")).toBeTruthy();
  }, 20000);

  it("gives a Marketing User no Videos tab and no pop-up help", async () => {
    open(["marketingLeads", "customers"], true);
    expect(await screen.findByRole("button", { name: "Account Management" })).toBeTruthy();
    expect(screen.queryByRole("tab", { name: "Videos" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Log Activity" })).toBeNull();
  }, 20000);
});
