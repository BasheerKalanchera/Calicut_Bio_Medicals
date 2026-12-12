// Automatic checks for the shared date display (Date Format Sweep plan D8).
// Timestamps are written without a zone ("2026-12-11T10:51:00") so the checks
// give the same answer on any computer's time zone.
import { describe, expect, it } from "vitest";
import dayjs from "dayjs";
import {
  EMPTY_DATE,
  formatDate,
  formatDateTime,
  formatMonthYear,
  formatNextActionDue,
  formatTime,
  formatWeekdayDate,
} from "./dates";

describe("formatDate", () => {
  it("shows day, short month and year", () => {
    expect(formatDate("2026-12-12")).toBe("12 Dec 2026");
  });
  it("has no leading zero on the day (D10)", () => {
    expect(formatDate("2026-12-01")).toBe("1 Dec 2026");
  });
  it("keeps a date-only string on the same calendar day", () => {
    expect(formatDate("2026-03-31")).toBe("31 Mar 2026");
    expect(formatDate("2027-01-01")).toBe("1 Jan 2027");
  });
  it("writes September as Sep, never Sept", () => {
    expect(formatDate("2026-09-10")).toBe("10 Sep 2026");
  });
  it("takes a dayjs value or a Date too", () => {
    expect(formatDate(dayjs("2026-12-12"))).toBe("12 Dec 2026");
    expect(formatDate(new Date(2026, 11, 12))).toBe("12 Dec 2026");
  });
  it("shows a dash for an empty or invalid value", () => {
    expect(formatDate(null)).toBe(EMPTY_DATE);
    expect(formatDate(undefined)).toBe(EMPTY_DATE);
    expect(formatDate("")).toBe(EMPTY_DATE);
    expect(formatDate("not a date")).toBe(EMPTY_DATE);
  });
});

describe("formatDateTime", () => {
  it("shows the year, a comma and capital AM/PM (D2)", () => {
    expect(formatDateTime("2026-12-11T10:51:00")).toBe("11 Dec 2026, 10:51 AM");
    expect(formatDateTime("2026-12-11T22:05:00")).toBe("11 Dec 2026, 10:05 PM");
  });
  it("has no leading zero on the day but keeps the hour's zero (D10)", () => {
    expect(formatDateTime("2026-12-01T09:05:00")).toBe("1 Dec 2026, 09:05 AM");
  });
  it("handles midnight and noon", () => {
    expect(formatDateTime("2026-12-11T00:00:00")).toBe("11 Dec 2026, 12:00 AM");
    expect(formatDateTime("2026-12-11T12:00:00")).toBe("11 Dec 2026, 12:00 PM");
  });
});

describe("formatTime", () => {
  it("keeps the hour's leading zero", () => {
    expect(formatTime("2026-12-01T09:05:00")).toBe("09:05 AM");
  });
});

describe("formatWeekdayDate", () => {
  it("shows weekday, day and month, no year", () => {
    expect(formatWeekdayDate("2026-12-11")).toBe("Fri 11 Dec");
  });
});

describe("formatNextActionDue (My Work, D3)", () => {
  it("says Today with the time when due today", () => {
    expect(formatNextActionDue("2026-12-11T09:05:00", 0)).toBe("Today 09:05 AM");
  });
  it("uses the weekday label only 1 to 7 days ahead", () => {
    expect(formatNextActionDue("2026-12-12", -1)).toBe("Sat 12 Dec");
    expect(formatNextActionDue("2026-12-18", -7)).toBe("Fri 18 Dec");
  });
  it("shows the full date with the year from 8 days ahead", () => {
    expect(formatNextActionDue("2026-12-19", -8)).toBe("19 Dec 2026");
    expect(formatNextActionDue("2027-02-15", -66)).toBe("15 Feb 2027");
  });
});

describe("formatMonthYear", () => {
  it("shows month and year", () => {
    expect(formatMonthYear("2027-04-01")).toBe("Apr 2027");
  });
});
