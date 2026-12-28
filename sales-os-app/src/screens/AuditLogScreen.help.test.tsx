// A change to a help page reads as headings and text, not as stored data
// (In-App Help Editor plan).
import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { LocalizationProvider } from "@mui/x-date-pickers/LocalizationProvider";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import AuditLogScreen from "./AuditLogScreen";

vi.mock("../contexts/AuthContext", () => ({ useAuth: () => ({ userProfile: { role_name: "Admin" } }) }));
vi.mock("../services/auditLog", () => ({
  listAuditLog: vi.fn(async () => ({
    total: 1,
    total_pages: 1,
    items: [{
      changed_at: "2026-12-28T10:00:00Z",
      changed_by_name: "Admin",
      entries: [{
        id: "1", table_name: "help_page", record_id: "h1", action: "UPDATE",
        owner_type: "help_page", owner_id: "h1", owner_label: "Insights", record_label: "Insights",
        old_data: { sections: [{ heading: "Old heading", body: "Old text." }] },
        new_data: { sections: [{ heading: "What this page is for", body: "New text." }] },
      }],
    }],
  })),
}));

describe("Audit Log, a help page change", () => {
  it("shows the sections as headings and text", async () => {
    const { container } = render(
      <LocalizationProvider dateAdapter={AdapterDayjs}>
        <QueryClientProvider client={new QueryClient()}>
          <AuditLogScreen />
        </QueryClientProvider>
      </LocalizationProvider>,
    );
    await screen.findByText("sections");
    expect(container.textContent).toContain("What this page is for\nNew text.");
    expect(container.textContent).not.toContain('"heading"');
  });
});
