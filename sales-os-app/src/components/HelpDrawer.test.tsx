// The `?` panel with Product Catalog's second, Admin and GM, text (In-App Help
// Editor plan D16).
import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import HelpDrawer from "./HelpDrawer";

const page = (title: string, body: string) => ({
  title,
  sections: [{ heading: "What this page is for", body }],
  manager_note: null,
});

describe("HelpDrawer", () => {
  it("shows the Admin and GM text below the general help", () => {
    render(
      <HelpDrawer isOpen onClose={vi.fn()} page={page("Product Catalog — Help", "Find a product.")} adminPage={page("Admin", "Add a product.")} />,
    );
    const text = screen.getByRole("presentation").textContent ?? "";
    expect(text.indexOf("Find a product.")).toBeLessThan(text.indexOf("For Admin and GM"));
    expect(text.indexOf("For Admin and GM")).toBeLessThan(text.indexOf("Add a product."));
  });

  it("shows only the general help when there is no Admin text", () => {
    render(<HelpDrawer isOpen onClose={vi.fn()} page={page("Product Catalog — Help", "Find a product.")} />);
    expect(screen.queryByText("For Admin and GM")).toBeNull();
  });
});
