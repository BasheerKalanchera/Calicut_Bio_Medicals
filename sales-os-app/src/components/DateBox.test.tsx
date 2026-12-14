// Automatic checks for the shared date boxes (Date Format Sweep plan D8). The
// clock is India time (vite.config.ts test.env).
import { describe, expect, it, vi } from "vitest";
import { useState, type ReactNode } from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { LocalizationProvider } from "@mui/x-date-pickers/LocalizationProvider";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import { PICKER_LOCALE } from "../utils/datePicker";
import { DateBox, DateTimeBox } from "./DateBox";

function inApp(node: ReactNode) {
  return render(
    <LocalizationProvider dateAdapter={AdapterDayjs} adapterLocale={PICKER_LOCALE}>{node}</LocalizationProvider>,
  );
}

// Holds the value the way a form does.
function Form({ start, onSaved, max }: { start: string; onSaved: (v: string) => void; max?: string }) {
  const [value, setValue] = useState(start);
  return <DateBox label="Date" value={value} max={max} onChange={(v) => { setValue(v); onSaved(v); }} />;
}

// What the box reads, without the invisible direction marks the picker adds.
const boxText = () =>
  (document.querySelector(".MuiPickersSectionList-root")?.textContent ?? "").replace(/\p{Cf}/gu, "");

const openCalendar = () => userEvent.click(screen.getByRole("button", { name: /choose date/i }));

describe("DateBox", () => {
  it("runs on India time", () => {
    expect(new Date(2026, 11, 12).getTimezoneOffset()).toBe(-330);
  });

  it('shows "12 Dec 2026"', () => {
    inApp(<Form start="2026-12-12" onSaved={() => {}} />);
    expect(boxText()).toBe("12 Dec 2026");
  });

  it('hints "DD MMM YYYY" when empty', () => {
    inApp(<Form start="" onSaved={() => {}} />);
    expect(boxText()).toBe("DD MMM YYYY");
  });

  it("saves the day that was picked", async () => {
    const saved = vi.fn();
    inApp(<Form start="2026-12-01" onSaved={saved} />);
    await openCalendar();
    await userEvent.click(screen.getByRole("gridcell", { name: "12" }));
    expect(saved).toHaveBeenLastCalledWith("2026-12-12");
    expect(boxText()).toBe("12 Dec 2026");
  });

  it("empties with Clear", async () => {
    const saved = vi.fn();
    inApp(<Form start="2026-12-12" onSaved={saved} />);
    await userEvent.click(screen.getByTitle("Clear"));
    expect(saved).toHaveBeenLastCalledWith("");
  });

  it("greys out the days after the limit (PO Date)", async () => {
    inApp(<Form start="2026-12-10" max="2026-12-12" onSaved={() => {}} />);
    await openCalendar();
    expect(screen.getByRole("gridcell", { name: "12" })).toBeEnabled();
    expect(screen.getByRole("gridcell", { name: "13" })).toBeDisabled();
  });

  it("starts the week on Monday", async () => {
    inApp(<Form start="2026-12-12" onSaved={() => {}} />);
    await openCalendar();
    expect(screen.getAllByRole("columnheader")[0]).toHaveAccessibleName("Monday");
  });

  it("follows a value the screen sets itself", () => {
    const { rerender } = inApp(<DateBox label="Date" value="2026-12-12" onChange={() => {}} />);
    rerender(
      <LocalizationProvider dateAdapter={AdapterDayjs} adapterLocale={PICKER_LOCALE}>
        <DateBox label="Date" value="2027-01-05" onChange={() => {}} />
      </LocalizationProvider>,
    );
    expect(boxText()).toBe("5 Jan 2027");
  });
});

describe("DateTimeBox", () => {
  it('shows "12 Dec 2026 10:51 PM" on a 12-hour clock', () => {
    inApp(<DateTimeBox label="Date & Time" value="2026-12-12T22:51:00" onChange={() => {}} />);
    expect(boxText()).toBe("12 Dec 2026 10:51 PM");
  });

  it('hints "DD MMM YYYY" when empty', () => {
    inApp(<DateTimeBox label="Date & Time" value="" onChange={() => {}} />);
    expect(boxText()).toMatch(/^DD MMM YYYY /);
  });

  it("drops the zero on the day but keeps it on the hour (D10)", () => {
    inApp(<DateTimeBox label="Date & Time" value="2026-12-05T09:05:00" onChange={() => {}} />);
    expect(boxText()).toBe("5 Dec 2026 09:05 AM");
  });
});
