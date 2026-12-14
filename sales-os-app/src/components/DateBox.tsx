// The only date box and date-and-time box in the app (Date Format Sweep plan
// D4, D5, D10; Frontend standards "Dates and times"). Both read "12 Dec 2026",
// and the calendar starts on Monday.
import { useState } from "react";
import { DatePicker } from "@mui/x-date-pickers/DatePicker";
import { MobileDateTimePicker } from "@mui/x-date-pickers/MobileDateTimePicker";
import type { SxProps, Theme } from "@mui/material/styles";
import dayjs, { type Dayjs } from "dayjs";
import { DATE_BOX_FORMAT, DATE_TIME_BOX_FORMAT, PICKER_TOOLBAR } from "../utils/datePicker";

// The picker keeps its own copy of what is being picked or typed. Rebuilding it
// from the saved text on every key press would garble a half-typed year (year 2
// reads back as 1902), so the copy is replaced only when the screen itself sets
// a different value (opening another record, a filter reset).
function usePickerValue(value: string, toText: (picked: Dayjs | null) => string) {
  const toPicked = (text: string) => (text ? dayjs(text) : null);
  const [seen, setSeen] = useState(value);
  const [picked, setPicked] = useState(() => toPicked(value));
  if (value !== seen) {
    setSeen(value);
    if (value !== toText(picked)) setPicked(toPicked(value));
  }
  return [picked, setPicked] as const;
}

const toDayText = (picked: Dayjs | null) => (picked?.isValid() ? picked.format("YYYY-MM-DD") : "");
const toMomentText = (picked: Dayjs | null) => (picked?.isValid() ? picked.toISOString() : "");

// The hint in an empty box. The library's own reads "MMMM" (a full month name).
const HINTS = { fieldMonthPlaceholder: () => "MMM" };

interface BoxProps {
  label: string;
  onChange: (value: string) => void;
  fullWidth?: boolean;
  sx?: SxProps<Theme>;
}

interface DateBoxProps extends BoxProps {
  /** "YYYY-MM-DD", or "" when empty. */
  value: string;
  /** Days before `min` or after `max` ("YYYY-MM-DD") are greyed out. */
  min?: string;
  max?: string;
  helperText?: string;
  /** Off only where the screen cannot do without a date. */
  clearable?: boolean;
}

export function DateBox({ label, value, onChange, min, max, helperText, clearable = true, fullWidth, sx }: DateBoxProps) {
  const [picked, setPicked] = usePickerValue(value, toDayText);
  return (
    <DatePicker
      label={label}
      format={DATE_BOX_FORMAT}
      localeText={HINTS}
      value={picked}
      // A half-filled box sends "" too; FormModal refuses Save for it.
      onChange={(next) => { setPicked(next); onChange(toDayText(next)); }}
      minDate={min ? dayjs(min) : undefined}
      maxDate={max ? dayjs(max) : undefined}
      // Without this the box pads the day to "05" (D10).
      slotProps={{ textField: { size: "small", fullWidth, helperText }, field: { clearable, shouldRespectLeadingZeros: true }, toolbar: PICKER_TOOLBAR }}
      sx={sx}
    />
  );
}

interface DateTimeBoxProps extends BoxProps {
  /** An ISO date-and-time, or "" when empty. */
  value: string;
}

export function DateTimeBox({ label, value, onChange, fullWidth, sx }: DateTimeBoxProps) {
  const [picked, setPicked] = usePickerValue(value, toMomentText);
  return (
    <MobileDateTimePicker
      label={label}
      format={DATE_TIME_BOX_FORMAT}
      localeText={HINTS}
      // The Indian setting defaults to a 24-hour clock; the app shows AM/PM (D2).
      ampm
      value={picked}
      onChange={(next) => { setPicked(next); onChange(toMomentText(next)); }}
      slotProps={{ textField: { size: "small", fullWidth }, field: { shouldRespectLeadingZeros: true }, toolbar: PICKER_TOOLBAR }}
      sx={sx}
    />
  );
}
