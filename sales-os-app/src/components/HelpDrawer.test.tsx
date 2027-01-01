// The `?` panel: which headings are open (In-App Help Editor plan D17) and
// Product Catalog's second, Admin and GM, text (D16).
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import HelpDrawer from "./HelpDrawer";

const page = (title: string, sections: [string, string][], manager_note: string | null = null) => ({
  title,
  sections: sections.map(([heading, body]) => ({ heading, body })),
  manager_note,
});
const open = (name: string) => screen.getByRole("button", { name }).getAttribute("aria-expanded");
const HINT = "Press a question to open it.";

describe("HelpDrawer", () => {
  it("keeps the first section open and the others closed until pressed", () => {
    render(
      <HelpDrawer isOpen onClose={vi.fn()} page={page("Help", [["About", "Intro."], ["How to log?", "Log."], ["For a colleague?", "Pick."]], "Note.")} />,
    );
    expect(screen.queryByRole("button", { name: "About" })).toBeNull();
    expect(screen.getByText(HINT)).toBeTruthy();
    expect(open("How to log?")).toBe("false");
    expect(open("If you're a Manager")).toBe("false");
    fireEvent.click(screen.getByRole("button", { name: "How to log?" }));
    fireEvent.click(screen.getByRole("button", { name: "For a colleague?" }));
    expect(open("How to log?")).toBe("true");
    expect(open("For a colleague?")).toBe("true");
  });

  it("keeps the opened question open when a question is added above it", () => {
    const drawer = (questions: string[]) => (
      <HelpDrawer isOpen onClose={vi.fn()} page={page("Help", [["About", "Intro."], ...questions.map((q): [string, string] => [q, "Answer."])])} />
    );
    const { rerender } = render(drawer(["How to log?", "For a colleague?"]));
    fireEvent.click(screen.getByRole("button", { name: "For a colleague?" }));
    rerender(drawer(["Who sees this?", "How to log?", "For a colleague?"]));
    expect(open("For a colleague?")).toBe("true");
    expect(open("How to log?")).toBe("false");
  });

  it("shows the manager part open when there is only one section", () => {
    render(<HelpDrawer isOpen onClose={vi.fn()} page={page("Help", [["Learn this screen", "Watch."]], "Note.")} />);
    expect(screen.queryByText(HINT)).toBeNull();
    expect(screen.getByText("If you're a Manager")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "If you're a Manager" })).toBeNull();
    expect(screen.getByText("Note.")).toBeTruthy();
  });

  it("shows the Admin and GM text below the general help, all closed", () => {
    render(
      <HelpDrawer
        isOpen
        onClose={vi.fn()}
        page={page("Product Catalog — Help", [["About", "Find a product."]])}
        adminPage={page("Admin", [["Adding products", "Add a product."]])}
      />,
    );
    const text = screen.getByRole("presentation").textContent ?? "";
    expect(text.indexOf("Find a product.")).toBeLessThan(text.indexOf("For Admin and GM"));
    expect(text.indexOf("For Admin and GM")).toBeLessThan(text.indexOf("Adding products"));
    expect(open("Adding products")).toBe("false");
  });

  it("keeps a one-section Admin and GM text's manager part closed", () => {
    render(
      <HelpDrawer
        isOpen
        onClose={vi.fn()}
        page={page("Product Catalog — Help", [["About", "Find a product."]])}
        adminPage={page("Admin", [["Adding products", "Add a product."]], "Note.")}
      />,
    );
    expect(open("If you're a Manager")).toBe("false");
  });

  it("shows only the general help when there is no Admin text", () => {
    render(<HelpDrawer isOpen onClose={vi.fn()} page={page("Product Catalog — Help", [["About", "Find a product."]])} />);
    expect(screen.queryByText("For Admin and GM")).toBeNull();
  });
});
