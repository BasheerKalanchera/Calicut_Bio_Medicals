// Plans by brand (Brand Targets per Person, Stage 2): what the Plan & Coverage
// pop-up fills in from the brand targets, and what it says beside each figure.
// Kept apart from the pop-up so the rules can be checked on their own.
import type { PersonBrandAmount } from "../types/targetPlanning";
import { roundToPrecision } from "./allocationSplit";

// Plan figures show 2 decimals, matching the paisa-level
// isAllocationBalanced(..., 2) rule (E2E 2026-09-23).
export function formatLakhs2(v: number) {
  return `₹${v.toFixed(2)}L`;
}

export interface BrandTarget {
  brand_id: string;
  brand_name: string;
  target: number;
  // What the person's reports were given of this brand (D25).
  passedOn: number;
  // Target less passed on; below zero when more was passed on than held (D30).
  left: number;
}

export interface SplitRow {
  brand_id: string;
  amount: string;
}

// compareTo is the person's own brand targets (for the General Manager, the
// SBU's). Empty (a target not split by brand, D11) means there is nothing to
// fill in or compare with.
export function brandTargets(
  compareTo: PersonBrandAmount[],
  reports: { brands: PersonBrandAmount[] }[],
): BrandTarget[] {
  if (compareTo.length === 0) return [];
  const byBrand = new Map<string, BrandTarget>();
  const entry = (b: PersonBrandAmount) => {
    let found = byBrand.get(b.brand_id);
    if (!found) {
      found = { brand_id: b.brand_id, brand_name: b.brand_name, target: 0, passedOn: 0, left: 0 };
      byBrand.set(b.brand_id, found);
    }
    return found;
  };
  for (const b of compareTo) entry(b).target += Number(b.amount_lakhs);
  for (const r of reports) for (const b of r.brands) entry(b).passedOn += Number(b.amount_lakhs);
  return [...byBrand.values()].map((t) => ({ ...t, left: roundToPrecision(t.target - t.passedOn, 2) }));
}

// The split a plan opens with (D13, D27): the saved rows as they are, plus a
// row for each brand that has something left to plan (or more passed on than
// held, D30) and no saved row, starting at what is left, never below ₹0.
export function startingSplits(saved: SplitRow[], targets: BrandTarget[]): SplitRow[] {
  const have = new Set(saved.map((s) => s.brand_id));
  const added = targets
    .filter((t) => !have.has(t.brand_id) && t.left !== 0)
    // A saved plan gets the new brand at ₹0 and keeps its own figures (D16).
    .map((t) => ({ brand_id: t.brand_id, amount: saved.length > 0 ? "0" : String(Math.max(t.left, 0)) }));
  return [...saved, ...added];
}

// The line at the top of the pop-up (D25, D32), as the parts it wraps between.
export function planTopLine(
  isGeneralManager: boolean,
  target: string | null | undefined,
  passedOn: number,
  passesOn: boolean,
): string[] {
  if (target == null) return [];
  const value = Number(target);
  const first = `${isGeneralManager ? "SBU target" : "Your target"} ${formatLakhs2(value)}`;
  if (!passesOn) return [first];
  const left = roundToPrecision(value - passedOn, 2);
  return [
    first,
    `passed on ${formatLakhs2(passedOn)}`,
    left < 0
      ? `${formatLakhs2(-left)} more than ${isGeneralManager ? "the SBU target" : "your target"}`
      : `left for you ${formatLakhs2(left)}`,
  ];
}

export interface BrandHint {
  // Shown under the brand's name.
  under: string;
  // Shown when the planned figure differs: a warning below a plain target
  // (D14), neutral words against what is left after passing on (D25).
  note: { text: string; warning: boolean } | null;
}

export function brandHint(
  target: BrandTarget,
  planned: number,
  passesOn: boolean,
  isGeneralManager: boolean,
): BrandHint {
  if (!passesOn) {
    const short = roundToPrecision(target.target - planned, 2);
    return {
      under: `target ${formatLakhs2(target.target)}`,
      note: short > 0 ? { text: `${formatLakhs2(short)} below its target`, warning: true } : null,
    };
  }
  const gap = roundToPrecision(planned - Math.max(target.left, 0), 2);
  return {
    under:
      target.left < 0
        ? `passed on ${formatLakhs2(-target.left)} more than ${isGeneralManager ? "the SBU target" : "your target"}`
        : `left for you ${formatLakhs2(target.left)}`,
    note:
      gap === 0
        ? null
        : {
            text: `${formatLakhs2(Math.abs(gap))} ${gap < 0 ? "below" : "above"} what is left for you`,
            warning: false,
          },
  };
}
