// The `?` in a pop-up's title bar (In-App Help Editor plan D5).
import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import FormModal from "./FormModal";

vi.mock("../services/helpPages", () => ({
  listHelpPages: vi.fn(async () => [
    { view_id: "popup_logActivity", title: "Log Activity — Help", purpose: "A visit or call.", manager_note: null, question_order: [] },
  ]),
  listHelpFaqs: vi.fn(async () => []),
}));

function open(helpKey?: string) {
  const saved = vi.fn(async () => {});
  const closed = vi.fn();
  render(
    <QueryClientProvider client={new QueryClient()}>
      <FormModal isOpen onClose={closed} title="Log Activity" helpKey={helpKey} onSubmit={saved}>
        <input aria-label="Notes" />
      </FormModal>
    </QueryClientProvider>,
  );
  return { saved, closed };
}

describe("a pop-up's help", () => {
  it("opens over the pop-up and closes again without saving or closing the form", async () => {
    const user = userEvent.setup();
    const { saved, closed } = open("popup_logActivity");
    await user.click(await screen.findByRole("button", { name: "Help" }));
    expect(screen.getByText("A visit or call.")).toBeTruthy();
    await user.click(screen.getByRole("button", { name: "Close help" }));
    expect(saved).not.toHaveBeenCalled();
    expect(closed).not.toHaveBeenCalled();
  });

  it("has no ? without a help key, or while that help isn't written", async () => {
    open();
    expect(screen.queryByRole("button", { name: "Help" })).toBeNull();
    open("popup_notWritten");
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(screen.queryByRole("button", { name: "Help" })).toBeNull();
  });
});
