// Plans by brand (Brand Targets per Person, Stage 2). Figures are made-up.
import { describe, expect, it } from "vitest";

import { brandHint, brandTargets, planTopLine, startingSplits } from "./brandPlan";

const brand = (id: string, amount: string) => ({ brand_id: id, brand_name: id, amount_lakhs: amount });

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
