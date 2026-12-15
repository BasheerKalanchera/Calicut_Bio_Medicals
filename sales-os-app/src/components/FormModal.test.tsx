// A pop-up form with a date box: what Save does while the box is half filled.
import { describe, expect, it, vi } from "vitest";
import { useState } from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { LocalizationProvider } from "@mui/x-date-pickers/LocalizationProvider";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import { PICKER_LOCALE } from "../utils/datePicker";
import { DateBox } from "./DateBox";
import FormModal from "./FormModal";

function Popup({ start, max, onSaved }: { start: string; max?: string; onSaved: (v: string) => void }) {
  const [value, setValue] = useState(start);
  return (
    <FormModal isOpen onClose={() => {}} title="Edit" onSubmit={async () => onSaved(value)}>
      <DateBox label="PO Date" value={value} max={max} onChange={setValue} />
    </FormModal>
  );
}

function open(start: string, max?: string) {
  const saved = vi.fn();
  render(
    <LocalizationProvider dateAdapter={AdapterDayjs} adapterLocale={PICKER_LOCALE}>
      <Popup start={start} max={max} onSaved={saved} />
    </LocalizationProvider>,
  );
  return saved;
}

const save = () => userEvent.click(screen.getByRole("button", { name: "Save" }));
const refusal = () => screen.queryByText(/Please check PO Date/);

async function deleteYear() {
  await userEvent.click(screen.getByRole("spinbutton", { name: "Year" }));
  await userEvent.keyboard("{Backspace}");
}

describe("FormModal with a date box", () => {
  it("saves a complete date", async () => {
    const saved = open("2026-12-12");
    await save();
    expect(saved).toHaveBeenCalledWith("2026-12-12");
  });

  it("saves an empty box as no date", async () => {
    const saved = open("");
    await save();
    expect(saved).toHaveBeenCalledWith("");
  });

  it("refuses Save when the year has been deleted", async () => {
    const saved = open("2026-12-12");
    await deleteYear();
    await save();
    expect(saved).not.toHaveBeenCalled();
    expect(refusal()).not.toBeNull();
  });

  it("refuses Save when only the day is typed into an empty box", async () => {
    const saved = open("");
    await userEvent.click(screen.getByRole("spinbutton", { name: "Day" }));
    await userEvent.keyboard("12");
    await save();
    expect(saved).not.toHaveBeenCalled();
    expect(refusal()).not.toBeNull();
  });

  it("refuses Save for a day past the limit", async () => {
    const saved = open("2027-01-01", "2026-12-12");
    await save();
    expect(saved).not.toHaveBeenCalled();
    expect(refusal()).not.toBeNull();
  });

  it("does not offer clearing for a required date", async () => {
    render(
      <LocalizationProvider dateAdapter={AdapterDayjs} adapterLocale={PICKER_LOCALE}>
        <FormModal isOpen onClose={() => {}} title="Edit" onSubmit={async () => {}}>
          <DateBox label="Reactivation Date *" value="2026-01-01" min="2026-12-13" onChange={() => {}} />
        </FormModal>
      </LocalizationProvider>,
    );
    await save();
    expect(screen.queryByText("Please check Reactivation Date: complete it or pick an allowed day.")).not.toBeNull();
  });

  it("drops the red message on Clear, then saves no date", async () => {
    const saved = open("2027-01-01", "2026-12-12");
    await save();
    await userEvent.click(screen.getByTitle("Clear"));
    expect(refusal()).toBeNull();
    await save();
    expect(saved).toHaveBeenCalledWith("");
  });

  it("drops the red message when the person types in the date", async () => {
    open("2026-12-12");
    await deleteYear();
    await save();
    await userEvent.click(screen.getByRole("spinbutton", { name: "Year" }));
    await userEvent.keyboard("2");
    expect(refusal()).toBeNull();
  });
});

describe("FormModal's red message and buttons inside the form", () => {
  it("goes away when a button changes the form", async () => {
    const refuse = async () => {
      throw new Error("Brands do not add up.");
    };
    render(
      <FormModal isOpen onClose={() => {}} title="Edit" onSubmit={refuse}>
        <button type="button">Add</button>
      </FormModal>,
    );
    await save();
    expect(screen.queryByText("Brands do not add up.")).not.toBeNull();
    await userEvent.click(screen.getByRole("button", { name: "Add" }));
    expect(screen.queryByText("Brands do not add up.")).toBeNull();
  });
});
