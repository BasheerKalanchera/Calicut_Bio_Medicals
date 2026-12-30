// Daily Activity Report: a day with more than 100 entries showed only the
// first 100, without saying so.
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import DailyActivityReportScreen from "./DailyActivityReportScreen";

vi.mock("../components/DateBox", () => ({ DateBox: () => null }));
vi.mock("../services/masterData", () => ({ listRepUsers: vi.fn(async () => []) }));
vi.mock("../lib/api", () => ({
  default: {
    get: vi.fn(async (_url: string, { params }: { params: { page: number; page_size: number } }) => {
      const all = Array.from({ length: 130 }, (_, i) => ({
        id: `a${i}`,
        activity_type: "Visit",
        activity_date: "2026-12-29T10:00:00Z",
        notes: `Note ${i}`,
        user: { id: "u", display_name: "Rep" },
      }));
      const items = all.slice((params.page - 1) * params.page_size, params.page * params.page_size);
      return { data: { data: { items, total: 130, total_pages: 2 } } };
    }),
  },
}));

const button = (name: string) => screen.getByRole("button", { name }) as HTMLButtonElement;

describe("Daily Activity Report", () => {
  it("pages through a day with more than 100 entries", async () => {
    render(
      <QueryClientProvider client={new QueryClient()}>
        <DailyActivityReportScreen />
      </QueryClientProvider>,
    );
    expect(await screen.findByText("1–100 of 130 entries")).toBeTruthy();
    expect(button("Prev").disabled).toBe(true);

    fireEvent.click(button("Next"));
    expect(await screen.findByText("101–130 of 130 entries")).toBeTruthy();
    expect(screen.getByText("Note 129")).toBeTruthy();
    expect(button("Next").disabled).toBe(true);

    fireEvent.click(button("Prev"));
    expect(await screen.findByText("1–100 of 130 entries")).toBeTruthy();
  });
});
