// The one place the app turns a date into text (Date Format Sweep plan, D1-D2,
// D6, D9, D10; Frontend standards "Dates and times"). Every screen shows dates
// through these functions, never with its own toLocale...String or
// dayjs().format -- `npm run lint` refuses that outside this file.
//
//   formatDate("2026-12-01")              -> "1 Dec 2026"
//   formatDateTime("2026-12-01T10:51:00") -> "1 Dec 2026, 10:51 AM"
//   formatTime("2026-12-01T09:05:00")     -> "09:05 AM"
//
// No leading zero on the day (D10); the hour keeps its zero; AM/PM in capitals.
// A date-only string ("2026-12-01") is read as that calendar day in the
// browser's own time zone, so it can never shift to the day before or after.
import dayjs from "dayjs";

export const DATE_FORMAT = "D MMM YYYY";
export const DATE_TIME_FORMAT = "D MMM YYYY, hh:mm A";
export const TIME_FORMAT = "hh:mm A";
const WEEKDAY_DATE_FORMAT = "ddd D MMM YYYY";
const MONTH_YEAR_FORMAT = "MMM YYYY";

export const EMPTY_DATE = "—";

type DateInput = string | Date | dayjs.Dayjs | null | undefined;

function show(value: DateInput, format: string): string {
  if (value === null || value === undefined || value === "") return EMPTY_DATE;
  const parsed = dayjs(value);
  return parsed.isValid() ? parsed.format(format) : EMPTY_DATE;
}

/** "1 Dec 2026" */
export function formatDate(value: DateInput): string {
  return show(value, DATE_FORMAT);
}

/** "1 Dec 2026, 10:51 AM" */
export function formatDateTime(value: DateInput): string {
  return show(value, DATE_TIME_FORMAT);
}

/**
 * For a value whose field is only known at run time (Audit Log change cards):
 * a stored date or date-time is shown in the app's style, anything else comes
 * back unchanged.
 */
const STORED_DATE = /^\d{4}-\d{2}-\d{2}$/;
const STORED_DATE_TIME = /^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}(:?\d{2})?)?$/;
export function formatIfStoredDate(text: string): string {
  if (STORED_DATE.test(text)) return formatDate(text);
  if (STORED_DATE_TIME.test(text)) return formatDateTime(text);
  return text;
}

/** "10:51 AM" (hour keeps its zero: "09:05 AM") */
export function formatTime(value: DateInput): string {
  return show(value, TIME_FORMAT);
}

/** "Fri 11 Dec 2026" -- only for a date within the next 7 days on My Work (D3). */
export function formatWeekdayDate(value: DateInput): string {
  return show(value, WEEKDAY_DATE_FORMAT);
}

/** "Dec 2026" -- a month and year, for text such as "starts in Apr 2027". */
export function formatMonthYear(value: DateInput): string {
  return show(value, MONTH_YEAR_FORMAT);
}

/**
 * My Work, "Next action due" (D3). `daysLate` is how many days past due it is
 * (0 = today, negative = still ahead); the caller shows an overdue badge for a
 * positive number, so this is only for today and later:
 *   today              -> "Today 10:51 AM"
 *   1 to 7 days ahead  -> "Fri 11 Dec 2026"  (with the weekday)
 *   further ahead      -> "15 Feb 2027"
 */
export const WEEKDAY_LABEL_MAX_DAYS_AHEAD = 7;
export function formatNextActionDue(value: DateInput, daysLate: number): string {
  if (daysLate === 0) return `Today ${formatTime(value)}`;
  if (daysLate < 0 && daysLate >= -WEEKDAY_LABEL_MAX_DAYS_AHEAD) return formatWeekdayDate(value);
  return formatDate(value);
}
