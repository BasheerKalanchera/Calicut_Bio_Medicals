// Plans by brand (Brand Targets per Person, Stage 2). Figures are made-up.
import { describe, expect, it } from "vitest";

import {
  brandHint,
  brandTargets,
  managerSplits,
  mergeSplits,
  passedOnByBrand,
  planSplitLines,
  planTopLine,
  repsBrandLines,
  splitMismatchMessage,
  startingSplits,
  unsplitTeamAmount,
  wholePlan,
} from "./brandPlan";

const brand = (id: string, amount: string) => ({ brand_id: id, brand_name: id, amount_lakhs: amount });

describe("splitMismatchMessage", () => {
  const base = { customers: 45, brands: 40, planTotal: 45, target: "50", splitsTeam: false };
  const short = "Your customers add up to ₹45.00L, but your brands add up to ₹40.00L. "
    + "Add ₹5.00L more under Split by Brand so that both match.";

  it("asks for more under the brands when they are short", () => {
    expect(splitMismatchMessage(base)).toBe(short);
    expect(splitMismatchMessage({ ...base, target: null })).toBe(short);
    expect(splitMismatchMessage({ ...base, target: undefined })).toBe(short);
  });

  it("says planning above the target is fine only when the plan is above it", () => {
    expect(splitMismatchMessage({ ...base, target: "45" })).toBe(short);
    expect(splitMismatchMessage({ ...base, target: "44" })).toBe(`${short} You can plan above your target.`);
  });

  it("names Own Plan for a manager", () => {
    expect(splitMismatchMessage({ ...base, splitsTeam: true })).toContain('but your "Own Plan" brands add up to ₹40.00L.');
  });

  it("asks to raise the customers when the brands are more", () => {
    expect(splitMismatchMessage({ ...base, brands: 52, target: "10" })).toBe(
      "Your brands add up to ₹52.00L, but your customers add up to ₹45.00L. "
        + "Raise your customer amounts by ₹7.00L, or reduce the brand amounts, so that both match.",
    );
  });
});

describe("brandTargets", () => {
  it("is the person's own targets when nothing is passed on", () => {
    expect(brandTargets([brand("a", "30.00"), brand("b", "15.00")], [])).toMatchObject([
      { brand_id: "a", target: 30, left: 30 },
      { brand_id: "b", target: 15, left: 15 },
    ]);
  });

  it("takes off what the reports were given, and can go below zero", () => {
    const reports = [{ brands: [brand("a", "20.00")] }, { brands: [brand("a", "15.00")] }];
    expect(brandTargets([brand("a", "30.00")], reports)).toMatchObject([{ passedOn: 35, left: -5 }]);
  });

  it("is empty for a target not split by brand", () => {
    expect(brandTargets([], [{ brands: [brand("a", "20.00")] }])).toEqual([]);
  });
});

describe("startingSplits", () => {
  const targets = brandTargets(
    [brand("a", "30.00"), brand("b", "15.00"), brand("c", "10.00")],
    [{ brands: [brand("b", "15.00"), brand("c", "12.00")] }],
  );

  it("fills a new plan with what is left, skipping a brand fully passed on", () => {
    expect(startingSplits([], targets)).toEqual([
      { brand_id: "a", amount: "30" },
      { brand_id: "c", amount: "0" },
    ]);
  });

  it("keeps a saved plan's figures and adds a new brand at ₹0", () => {
    const saved = [{ brand_id: "c", amount: "40.00" }];
    expect(startingSplits(saved, targets)).toEqual([...saved, { brand_id: "a", amount: "0" }]);
  });
});

describe("a manager's two splits", () => {
  // Target a 45, b 15; the reps were given a 30, b 15.
  const targets = brandTargets(
    [brand("a", "45.00"), brand("b", "15.00")],
    [{ brands: [brand("a", "30.00"), brand("b", "15.00")] }],
  );
  const split = (id: string, total: string, team: string | null) => ({
    brand_id: id,
    split_amount_lakhs: total,
    team_split_amount_lakhs: team,
  });
  const team = [{ brand_id: "a", amount: "30" }, { brand_id: "b", amount: "15" }];

  it("opens a new plan with what the reps were given and what is left", () => {
    expect(managerSplits(null, targets)).toEqual({ own: [{ brand_id: "a", amount: "15" }], team });
  });

  it("splits a saved plan's figures back into the two", () => {
    const plan = { team_amount_lakhs: "35.00", brand_splits: [split("a", "45.00", "35.00")] };
    expect(managerSplits(plan, targets)).toEqual({
      own: [{ brand_id: "a", amount: "10" }],
      team: [{ brand_id: "a", amount: "35" }, { brand_id: "b", amount: "0" }],
    });
  });

  it("does not refill \"Own Plan\" when every saved figure is \"My Team\"", () => {
    const plan = { team_amount_lakhs: "30.00", brand_splits: [split("a", "30.00", "30.00")] };
    expect(managerSplits(plan, targets).own).toEqual([{ brand_id: "a", amount: "0" }]);
  });

  it("opens a plan sent before Stage 2 with the reps' figures taken out (D38)", () => {
    const plan = { team_amount_lakhs: "50.00", brand_splits: [split("a", "50.00", null), split("b", "10.00", null)] };
    expect(managerSplits(plan, targets)).toEqual({ own: [{ brand_id: "a", amount: "20" }], team });
  });

  it("saves each brand's whole figure and its \"My Team\" part", () => {
    expect(mergeSplits([{ brand_id: "a", amount: "15" }], team)).toEqual([
      { brand_id: "a", split_amount_lakhs: 45, team_split_amount_lakhs: 30 },
      { brand_id: "b", split_amount_lakhs: 15, team_split_amount_lakhs: 15 },
    ]);
  });

  it("compares the whole plan with the targets", () => {
    expect(wholePlan([{ brand_id: "a", amount: "10" }], team, targets)).toEqual([
      { brand_id: "a", planned: 40, target: 45, short: 5 },
      { brand_id: "b", planned: 15, target: 15, short: 0 },
    ]);
  });
});

const savedSplit = (name: string, total: string, team: string | null) => ({
  brand_id: name,
  brand: { name },
  split_amount_lakhs: total,
  team_split_amount_lakhs: team,
});

describe("planSplitLines", () => {
  it("shows a manager's two splits apart", () => {
    const splits = [savedSplit("EDAN", "45.00", "30.00"), savedSplit("Maquet", "15.00", "15.00")];
    expect(planSplitLines("45.00", splits)).toEqual([
      { label: "Own Plan", brands: "EDAN ₹15.00L" },
      { label: "My Team", brands: "EDAN ₹30.00L · Maquet ₹15.00L" },
    ]);
  });

  it("shows one split without \"My Team\" parts", () => {
    expect(planSplitLines("45.00", [savedSplit("EDAN", "45.00", null)])).toEqual([
      { label: "Brand split", brands: "EDAN ₹45.00L" },
    ]);
    expect(planSplitLines(null, [])).toEqual([]);
  });
});

describe("repsBrandLines", () => {
  const splits = [savedSplit("EDAN", "45.00", "30.00"), savedSplit("Maquet", "15.00", "15.00")];

  it("lists only the brands where the reps differ", () => {
    const reps = [brand("EDAN", "35.00"), brand("Maquet", "15.00")].map((b) => ({ ...b, brand_name: b.brand_id }));
    expect(repsBrandLines("your", reps, splits)).toEqual(["EDAN: reps ₹35.00L, ₹5.00L above your ₹30.00L"]);
  });

  it("counts a brand missing on either side as ₹0", () => {
    const reps = [{ brand_id: "Medion", brand_name: "Medion", amount_lakhs: "5.00" }];
    expect(repsBrandLines("Arun's", reps, [savedSplit("EDAN", "30.00", "30.00")])).toEqual([
      "EDAN: reps ₹0.00L, ₹30.00L below Arun's ₹30.00L",
      "Medion: reps ₹5.00L, ₹5.00L above Arun's ₹0.00L",
    ]);
  });

  it("shows nothing for a plan sent before Stage 2", () => {
    expect(repsBrandLines("your", [], [savedSplit("EDAN", "30.00", null)])).toEqual([]);
    expect(repsBrandLines("your", null, splits)).toEqual([]);
  });
});

describe("a manager whose own target isn't split by brand", () => {
  const reps = passedOnByBrand([{ brands: [brand("a", "20.00")] }, { brands: [brand("a", "25.00")] }]);

  it("still opens \"My Team\" with what the reps were given", () => {
    expect(managerSplits(null, [], reps)).toEqual({ own: [], team: [{ brand_id: "a", amount: "45" }] });
    expect(unsplitTeamAmount(null, 45, reps, 45)).toBe(0);
  });
});

describe("amounts with more than two decimals", () => {
  it("saves own plus team as the two are saved on their own", () => {
    expect(mergeSplits([{ brand_id: "a", amount: "10.004" }], [{ brand_id: "a", amount: "5.004" }])).toEqual([
      { brand_id: "a", split_amount_lakhs: 15, team_split_amount_lakhs: 5 },
    ]);
  });
});

describe("unsplitTeamAmount", () => {
  const olderPlan = {
    team_amount_lakhs: "50.00",
    brand_splits: [{ brand_id: "a", split_amount_lakhs: "60.00", team_split_amount_lakhs: null }],
  };
  const passed = brandTargets([brand("a", "60.00")], [{ brands: [brand("a", "45.00")] }]);

  it("is an older plan's \"My team\" when the reps have no brand figures", () => {
    expect(unsplitTeamAmount(olderPlan, 50, [], 0)).toBe(50);
  });

  it("is what the reps were given outside any brand, for a new plan", () => {
    expect(unsplitTeamAmount(null, 45, [], 0)).toBe(45);
    expect(unsplitTeamAmount(null, 45, passed, 45)).toBe(0);
  });

  it("goes down as it is typed in", () => {
    expect(unsplitTeamAmount(null, 45, [], 40)).toBe(5);
    expect(unsplitTeamAmount(null, 45, [], 45)).toBe(0);
  });

  it("says nothing when the manager lowers a figure the reps' brands account for", () => {
    expect(unsplitTeamAmount(null, 45, passed, 30)).toBe(0);
  });
});

describe("planTopLine", () => {
  it("is just the target for someone who passes nothing on", () => {
    expect(planTopLine(false, "45.00", 0, false)).toEqual(["Your target ₹45.00L"]);
  });

  it("shows the General Manager what is left of the SBU target", () => {
    expect(planTopLine(true, "100.00", 95, true)).toEqual([
      "SBU target ₹100.00L",
      "passed on ₹95.00L",
      "left for you ₹5.00L",
    ]);
  });

  it("says by how much more was passed on than the target", () => {
    expect(planTopLine(true, "100.00", 105, true)[2]).toBe("₹5.00L more than the SBU target");
  });

  it("is nothing without a target", () => {
    expect(planTopLine(false, null, 0, false)).toEqual([]);
  });
});

describe("brandHint", () => {
  const [plain] = brandTargets([brand("a", "15.00")], []);

  it("warns below a plain target and says nothing at or above it", () => {
    expect(brandHint(plain, 10, false, false)).toEqual({
      under: "target ₹15.00L",
      note: { text: "₹5.00L below its target", warning: true },
    });
    expect(brandHint(plain, 20, false, false).note).toBeNull();
  });

  it("compares with what is left in neutral words", () => {
    expect(brandHint(plain, 20, true, true)).toEqual({
      under: "left for you ₹15.00L",
      note: { text: "₹5.00L above what is left for you", warning: false },
    });
  });

  it("says when more of a brand was passed on than held", () => {
    const [over] = brandTargets([brand("a", "30.00")], [{ brands: [brand("a", "35.00")] }]);
    expect(brandHint(over, 0, true, false)).toEqual({
      under: "passed on ₹5.00L more than your target",
      note: null,
    });
  });
});
