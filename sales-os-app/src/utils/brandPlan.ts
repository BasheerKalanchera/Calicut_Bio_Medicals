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
export function startingSplits(
  saved: SplitRow[],
  targets: BrandTarget[],
  keepsFigures: boolean = saved.length > 0,
): SplitRow[] {
  const have = new Set(saved.map((s) => s.brand_id));
  const added = targets
    .filter((t) => !have.has(t.brand_id) && t.left !== 0)
    // A saved plan gets the new brand at ₹0 and keeps its own figures (D16).
    .map((t) => ({ brand_id: t.brand_id, amount: keepsFigures ? "0" : String(Math.max(t.left, 0)) }));
  return [...saved, ...added];
}

// What a saved plan holds, as far as the two splits need it.
export interface SavedPlanSplit {
  team_amount_lakhs: string | null;
  brand_splits: { brand_id: string; split_amount_lakhs: string; team_split_amount_lakhs?: string | null }[];
}

// The two splits a manager's form opens with (D12). "My Team" starts at what
// the reps were given of each brand; "Own Plan" at what is left (D13). A saved
// plan keeps its figures, the saved brand figure being the two together. A plan
// with a "My team" amount but no brand parts was sent before Stage 2: its
// "My Team" opens with what the reps were given (D35).
export function managerSplits(
  plan: SavedPlanSplit | null,
  targets: BrandTarget[],
): { own: SplitRow[]; team: SplitRow[] } {
  const passed = targets.filter((t) => t.passedOn > 0);
  if (!plan) {
    return {
      own: startingSplits([], targets),
      team: passed.map((t) => ({ brand_id: t.brand_id, amount: String(t.passedOn) })),
    };
  }
  const sentBefore =
    Number(plan.team_amount_lakhs ?? 0) > 0 && plan.brand_splits.every((s) => s.team_split_amount_lakhs == null);
  const parts = plan.brand_splits.map((s) => {
    const team = sentBefore
      ? (passed.find((t) => t.brand_id === s.brand_id)?.passedOn ?? 0)
      : Number(s.team_split_amount_lakhs ?? 0);
    const own = Math.max(roundToPrecision(Number(s.split_amount_lakhs) - team, 2), 0);
    return { brand_id: s.brand_id, own, team };
  });
  const own = parts
    .filter((p) => p.own > 0 || p.team === 0)
    .map((p) => ({ brand_id: p.brand_id, amount: String(p.own) }));
  const team = parts.filter((p) => p.team > 0).map((p) => ({ brand_id: p.brand_id, amount: String(p.team) }));
  const added = passed
    .filter((t) => !team.some((r) => r.brand_id === t.brand_id))
    .map((t) => ({ brand_id: t.brand_id, amount: sentBefore ? String(t.passedOn) : "0" }));
  return { own: startingSplits(own, targets, plan.brand_splits.length > 0), team: [...team, ...added] };
}

const amountOf = (rows: SplitRow[], brandId: string) =>
  Number(rows.find((r) => r.brand_id === brandId)?.amount) || 0;

const brandIds = (...lists: { brand_id: string }[][]) => [...new Set(lists.flat().map((r) => r.brand_id))];

// What is saved for a manager: each brand's whole figure, and how much of it
// is "My Team".
export function mergeSplits(own: SplitRow[], team: SplitRow[]) {
  return brandIds(own, team).map((id) => ({
    brand_id: id,
    split_amount_lakhs: roundToPrecision(amountOf(own, id) + amountOf(team, id), 2),
    team_split_amount_lakhs: roundToPrecision(amountOf(team, id), 2),
  }));
}

// "Whole plan by brand": both splits together against the person's targets.
export function wholePlan(own: SplitRow[], team: SplitRow[], targets: BrandTarget[]) {
  return brandIds(targets, own, team)
    .map((id) => {
      const target = targets.find((t) => t.brand_id === id)?.target ?? null;
      const planned = roundToPrecision(amountOf(own, id) + amountOf(team, id), 2);
      const short = target === null ? 0 : Math.max(roundToPrecision(target - planned, 2), 0);
      return { brand_id: id, planned, target, short };
    })
    .filter((line) => line.planned > 0 || (line.target ?? 0) > 0);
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
