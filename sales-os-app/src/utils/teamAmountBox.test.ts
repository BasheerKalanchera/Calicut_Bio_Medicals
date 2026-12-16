// Automatic checks for who gets the "My team" box (Target Plan Fixes D2).
// Found at E2E G8, 16 Dec: the General Manager's pop-up showed the box, filled
// with the total passed on to his managers, and the server refused the save.
import { describe, expect, it } from "vitest";
import { showsTeamAmountBox } from "./teamAmountBox";

describe("showsTeamAmountBox", () => {
  it("never shows the box to a General Manager, even when team figures are loaded", () => {
    expect(showsTeamAmountBox("General Manager", true, null)).toBe(false);
  });

  it("never shows the box to a General Manager whose saved plan carries a figure", () => {
    expect(showsTeamAmountBox("General Manager", false, "40.00")).toBe(false);
  });

  it("never shows the box to an Admin", () => {
    expect(showsTeamAmountBox("Admin", true, null)).toBe(false);
  });

  it("shows the box to an Area Manager with people reporting to them", () => {
    expect(showsTeamAmountBox("Area Manager", true, null)).toBe(true);
  });

  it("keeps showing a saved figure to an Area Manager, even before the team list has loaded", () => {
    expect(showsTeamAmountBox("Area Manager", false, "40.00")).toBe(true);
  });

  it("does not show the box to someone with no reports and no saved figure", () => {
    expect(showsTeamAmountBox("Sales Executive", false, null)).toBe(false);
  });

  it("keeps a saved figure showing while the role is still loading, so a save can't drop it", () => {
    expect(showsTeamAmountBox(undefined, false, "40.00")).toBe(true);
  });

  it("shows nothing while the role is still loading and there is no team and no saved figure", () => {
    expect(showsTeamAmountBox(undefined, false, null)).toBe(false);
  });
});
