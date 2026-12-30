// Plans by brand (Brand Targets per Person, Stage 2): what the Plan & Coverage
// pop-up fills in from the brand targets, and what it says beside each figure.
// Kept apart from the pop-up so the rules can be checked on their own.
import type { PersonBrandAmount } from "../types/targetPlanning";
import { roundToPrecision, sumAllocation } from "./allocationSplit";

// Plan figures show 2 decimals, matching the paisa-level
// isAllocationBalanced(..., 2) rule (E2E 2026-09-23).
export function formatLakhs2(v: number) {
  return `₹${v.toFixed(2)}L`;
}

// The short line under the brand split when the brands add up to more than the
// customers.
export const brandsOverHint = (excess: number) =>
  `Raise customer amounts by ${formatLakhs2(excess)}, or reduce the brand amounts`;

// Why Submit is blocked when the customer and brand amounts differ.
export function splitMismatchMessage(m: {
  customers: number;
  brands: number;
  planTotal: number;
  // The person's target (for the General Manager, the SBU's), if there is one.
  target: string | null | undefined;
  splitsTeam: boolean;
}) {
  const gap = roundToPrecision(m.customers - m.brands, 2);
  if (gap < 0) {
    return `Your brands add up to ${formatLakhs2(m.brands)}, but your customers add up to ${formatLakhs2(m.customers)}. `
      + `Raise your customer amounts by ${formatLakhs2(-gap)}, or reduce the brand amounts, so that both match.`;
  }
  const brandsName = m.splitsTeam ? `your "Own Plan" brands` : "your brands";
  const aboveTarget = m.target != null && m.planTotal > Number(m.target);
  return `Your customers add up to ${formatLakhs2(m.customers)}, but ${brandsName} add up to ${formatLakhs2(m.brands)}. `
    + `Add ${formatLakhs2(gap)} more under Split by Brand so that both match.`
    + (aboveTarget ? " You can plan above your target." : "");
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

// A saved plan's brand figure, as far as showing it needs.
export interface SavedBrandSplit {
  brand_id: string;
  brand: { name: string };
  split_amount_lakhs: string;
  team_split_amount_lakhs: string | null;
}

// No "My Team" parts at all: sent before Stage 2, or a form without "My Team".
const hasNoTeamParts = (splits: SavedBrandSplit[]) => splits.every((s) => s.team_split_amount_lakhs == null);

// An opened plan's brand figures: a manager's "Own Plan" and "My Team" apart,
// anyone else's as one line.
export function planSplitLines(teamAmount: string | null, splits: SavedBrandSplit[]) {
  if (splits.length === 0) return [];
  const list = (rows: { name: string; amount: number }[]) =>
    rows.map((r) => `${r.name} ${formatLakhs2(r.amount)}`).join(" · ") || "—";
  if (!(Number(teamAmount ?? 0) > 0) || hasNoTeamParts(splits)) {
    const all = splits.map((s) => ({ name: s.brand.name, amount: Number(s.split_amount_lakhs) }));
    return [{ label: "Brand split", brands: list(all) }];
  }
  const parts = splits.map((s) => {
    const team = Number(s.team_split_amount_lakhs ?? 0);
    return { name: s.brand.name, own: roundToPrecision(Number(s.split_amount_lakhs) - team, 2), team };
  });
  return [
    { label: "Own Plan", brands: list(parts.filter((p) => p.own > 0 || p.team === 0).map((p) => ({ name: p.name, amount: p.own }))) },
    { label: "My Team", brands: list(parts.filter((p) => p.team > 0).map((p) => ({ name: p.name, amount: p.team }))) },
  ];
}

// D17: one line for each brand where the reps' plans differ from the manager's
// "My Team" figure. `who` is "your", or the manager's name with "'s".
export function repsBrandLines(who: string, reps: PersonBrandAmount[] | null, splits: SavedBrandSplit[]): string[] {
  if (!reps || hasNoTeamParts(splits)) return [];
  const brands = new Map<string, { name: string; reps: number; team: number }>();
  for (const s of splits) {
    brands.set(s.brand_id, { name: s.brand.name, reps: 0, team: Number(s.team_split_amount_lakhs ?? 0) });
  }
  for (const r of reps) {
    const line = brands.get(r.brand_id) ?? { name: r.brand_name, reps: 0, team: 0 };
    brands.set(r.brand_id, { ...line, reps: Number(r.amount_lakhs) });
  }
  return [...brands.values()]
    .map((b) => ({ ...b, gap: roundToPrecision(b.reps - b.team, 2) }))
    .filter((b) => b.gap !== 0)
    .sort((a, b) => a.name.localeCompare(b.name))
    .map(
      (b) =>
        `${b.name}: reps ${formatLakhs2(b.reps)}, ${formatLakhs2(Math.abs(b.gap))} ${b.gap > 0 ? "above" : "below"} ${who} ${formatLakhs2(b.team)}`,
    );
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

// What the reports were given of each brand, whether or not the person's own
// target is split by brand.
export function passedOnByBrand(reports: { brands: PersonBrandAmount[] }[]) {
  const byBrand = new Map<string, number>();
  for (const r of reports) {
    for (const b of r.brands) byBrand.set(b.brand_id, (byBrand.get(b.brand_id) ?? 0) + Number(b.amount_lakhs));
  }
  return [...byBrand].map(([brand_id, amount]) => ({ brand_id, passedOn: roundToPrecision(amount, 2) }));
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

const sentBeforeStage2 = (plan: SavedPlanSplit) =>
  Number(plan.team_amount_lakhs ?? 0) > 0 && plan.brand_splits.every((s) => s.team_split_amount_lakhs == null);

// D37: money for "My Team" that no brand figure accounts for, because targets
// were set before they were split by brand -- less what has been typed in. An
// older plan expects its saved "My team", otherwise what the reps were given.
export function unsplitTeamAmount(
  plan: SavedPlanSplit | null,
  givenToReps: number,
  reps: { passedOn: number }[],
  entered: number,
): number {
  const expected = plan && sentBeforeStage2(plan) ? Number(plan.team_amount_lakhs) : givenToReps;
  const byBrand = sumAllocation(reps.map((t) => t.passedOn));
  return Math.max(roundToPrecision(Math.min(expected - byBrand, expected - entered), 2), 0);
}

// The two splits a manager's form opens with (D12). "My Team" starts at what
// the reps were given of each brand; "Own Plan" at what is left (D13). A saved
// plan keeps its figures, the saved brand figure being the two together. A plan
// with a "My team" amount but no brand parts was sent before Stage 2: its
// "My Team" opens with what the reps were given (D38).
export function managerSplits(
  plan: SavedPlanSplit | null,
  targets: BrandTarget[],
  reps: { brand_id: string; passedOn: number }[] = targets,
): { own: SplitRow[]; team: SplitRow[] } {
  const passed = reps.filter((t) => t.passedOn > 0);
  if (!plan) {
    return {
      own: startingSplits([], targets),
      team: passed.map((t) => ({ brand_id: t.brand_id, amount: String(t.passedOn) })),
    };
  }
  const sentBefore = sentBeforeStage2(plan);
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

// Rounded as it is saved, so that own plus team is the sum the server checks.
const amountOf = (rows: SplitRow[], brandId: string) =>
  roundToPrecision(Number(rows.find((r) => r.brand_id === brandId)?.amount) || 0, 2);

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

// "Whole plan": both splits together against the person's targets.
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
