import { useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Alert,
  Autocomplete,
  Box,
  Button,
  IconButton,
  MenuItem,
  TextField,
  Typography,
} from "@mui/material";
import FormModal from "./FormModal";
import BusinessPotentialChip from "./BusinessPotentialChip";
import useDebouncedValue from "../hooks/useDebouncedValue";
import { useAuth } from "../contexts/AuthContext";
import { listBrands } from "../services/catalogHierarchy";
import {
  listEligibleAccounts,
  checkPlanOverlaps,
  createTargetPlan,
  getTargetRoster,
  getTeamTargets,
  updateTargetPlan,
} from "../services/targetPlanning";
import type {
  BrandSplitEntry,
  EligibleAccount,
  PlanAccountEntry,
  TargetPlan,
  VisitFrequency,
} from "../types/targetPlanning";
import type { BrandResponse } from "../types/api-aliases";
import { sumAllocation, isAllocationBalanced, roundToPrecision } from "../utils/allocationSplit";
import { VISIT_FREQUENCY_LABEL, VISIT_FREQUENCIES } from "../utils/visitFrequency";
import { BUSINESS_POTENTIAL_LABEL, toBusinessPotential } from "../utils/businessPotential";
import { formatPlanningPeriod } from "../utils/formatter";
import { showsTeamAmountBox } from "../utils/teamAmountBox";
import { brandHint, brandTargets, formatLakhs2, planTopLine, startingSplits } from "../utils/brandPlan";
import type { BrandHint, SplitRow } from "../utils/brandPlan";

const DEFAULT_VISIT_FREQUENCY: VisitFrequency = "MONTHLY";

interface PlanRow {
  account: EligibleAccount;
  amount: string;
  visit_frequency: VisitFrequency;
  objective: string;
}

function isValidAmount(value: string) {
  const n = Number(value);
  return value.trim() !== "" && !Number.isNaN(n) && n >= 0;
}

// A brand's name with its target (or what is left) in grey under it, and the
// below-target or left-for-you note when the planned figure differs.
function BrandLabel({ name, hint }: { name: string; hint: BrandHint | null }) {
  return (
    <Box sx={{ flex: 1, minWidth: 0 }}>
      <Typography variant="body2">{name}</Typography>
      {hint && (
        <Typography variant="caption" color="text.secondary" sx={{ display: "block" }}>{hint.under}</Typography>
      )}
      {hint?.note && (
        <Typography variant="caption" color={hint.note.warning ? "warning.main" : "text.secondary"} sx={{ display: "block" }}>
          {hint.note.text}
        </Typography>
      )}
    </Box>
  );
}

interface Props {
  sbuId: string;
  period: string;
  existing: TargetPlan | null;
  onClose: () => void;
  onSaved: () => void;
}

// Set / revise one person's hospital-wise plan for one SBU and quarter
// (docs/Hospital-Wise-Target-Planning-Implementation-Plan.md). The target is
// the sum of the hospitals' amounts plus, for someone with reports, a "My team"
// amount -- the server computes it the same way.
// Mounted only while open, so every opening starts from `existing` afresh.
export default function TargetPlanDialog({ sbuId, period, existing, onClose, onSaved }: Props) {
  const { userProfile } = useAuth();
  const roleName: string | undefined = userProfile?.role_name;
  // The same request and cache entry as the Team Targets card. It decides who
  // is offered "My team" (someone with people reporting to them in this SBU,
  // never Admin or General Manager) and gives the brand targets the split opens
  // with. Admin has no target, so asks for nothing.
  const { data: teamTargets } = useQuery({
    queryKey: ["planning", "team-targets", sbuId, period],
    queryFn: () => getTeamTargets(sbuId, period),
    enabled: !!roleName && roleName !== "Admin",
  });
  const hasReports = (teamTargets?.reports.length ?? 0) > 0;
  // D16: a General Manager who has passed the whole SBU target on can still send
  // a draft or rejected plan he already has; the pop-up warns him first, and the
  // approver can reject it. Same request, same cache entry as My Plans.
  const isGeneralManager = roleName === "General Manager";
  const { data: roster } = useQuery({
    queryKey: ["target-plans", "roster", sbuId, period],
    queryFn: () => getTargetRoster(sbuId, period),
    enabled: isGeneralManager && !!existing && (existing.status === "DRAFT" || existing.status === "REJECTED"),
  });
  const nothingLeftToPlan = roster?.people.some((p) => p.user_id === userProfile?.id && p.nothing_to_plan) ?? false;
  // A new plan starts "My team" at the total of the targets the manager has
  // given their reps (Target Plan Fixes D15); until they type, it follows that
  // total. A saved plan keeps its own figure, and a box the manager has
  // cleared stays cleared.
  const givenToReps = Number(teamTargets?.reports_total_lakhs ?? 0);
  const [typedTeamAmount, setTeamAmount] = useState<string | null>(existing ? (existing.team_amount_lakhs ?? "") : null);
  const teamAmount = typedTeamAmount ?? (givenToReps > 0 ? String(givenToReps) : "");
  const teamAmountRef = useRef<HTMLInputElement>(null);
  // Each customer's amount box, by account id.
  const amountRefs = useRef(new Map<string, HTMLInputElement>());
  // A plan that already carries an amount keeps showing it, so it can be seen
  // and changed even if the reports list is still loading. Never for Admin or
  // General Manager: the team list may already be loaded by the screen behind
  // this pop-up (same cache entry), so the role decides first (D2).
  const showTeamAmount = showsTeamAmountBox(roleName, hasReports, existing?.team_amount_lakhs);
  const [rows, setRows] = useState<PlanRow[]>(() =>
    (existing?.accounts ?? []).map((a) => ({
      account: a.account,
      amount: a.planned_amount_lakhs,
      visit_frequency: a.visit_frequency,
      objective: a.strategic_objective ?? "",
    })),
  );
  // Null until the person touches the split: until then it follows the brand
  // targets, as "My team" above follows its total.
  const [typedSplits, setEditSplits] = useState<SplitRow[] | null>(null);
  const [addBrandId, setAddBrandId] = useState("");
  const [addBrandAmount, setAddBrandAmount] = useState("");
  const [changeNote, setChangeNote] = useState("");
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebouncedValue(search);

  const isDraft = existing?.status === "DRAFT";
  // Once a plan has been submitted, every revision needs a reason, and it
  // can't go back to being a draft (server-enforced too).
  const needsChangeNote = !!existing && !isDraft;
  const canSaveDraft = !existing || isDraft;

  const { data: brands = [] } = useQuery({
    queryKey: ["brands", sbuId],
    queryFn: () => listBrands(sbuId) as Promise<BrandResponse[]>,
  });

  const { data: eligible = [], isFetching: eligibleLoading } = useQuery({
    queryKey: ["planning", "eligible-accounts", debouncedSearch],
    queryFn: () => listEligibleAccounts(debouncedSearch),
  });
  const addedIds = new Set(rows.map((r) => r.account.id));
  const pickerOptions = eligible.filter((a) => !addedIds.has(a.id));

  // Debounced as a string -- a fresh array every render would restart the
  // debounce timer (and re-render) forever.
  const debouncedIdsKey = useDebouncedValue(rows.map((r) => r.account.id).sort().join(","), 500);
  const debouncedAccountIds = debouncedIdsKey ? debouncedIdsKey.split(",") : [];
  const { data: overlaps = [] } = useQuery({
    queryKey: ["planning", "overlaps", sbuId, period, debouncedIdsKey],
    queryFn: () => checkPlanOverlaps(sbuId, period, debouncedAccountIds),
    enabled: debouncedAccountIds.length > 0,
  });
  // A hospital removed since the last check shouldn't keep its warning.
  const liveOverlaps = overlaps.filter((w) => addedIds.has(w.account_id));
  // BR-PL-06: a rated hospital at ₹0 -- High in red, Medium/Low in yellow,
  // Not rated no warning. Neither blocks Save draft or Submit.
  const atZero = rows.filter((r) => isValidAmount(r.amount) && Number(r.amount) === 0);
  const highAtZero = atZero.filter((r) => r.account.business_potential === "HIGH");
  const mediumLowAtZero = atZero.filter((r) => ["MEDIUM", "LOW"].includes(r.account.business_potential));

  // Brand targets beside the split, for a form with no "My Team": a rep's (or a
  // manager's with no reports) and the General Manager's (D13, D24, D25).
  const usesBrandTargets = !showTeamAmount && roleName !== "Admin";
  const passesOn = isGeneralManager || hasReports;
  const targets = usesBrandTargets
    ? brandTargets(teamTargets?.compare_to_brands ?? [], teamTargets?.reports ?? [])
        .filter((t) => brands.some((b) => b.id === t.brand_id))
    : [];
  const savedSplits: SplitRow[] = (existing?.brand_splits ?? []).map((s) => ({
    brand_id: s.brand_id,
    amount: s.split_amount_lakhs,
  }));
  const editSplits = typedSplits ?? startingSplits(savedSplits, targets);
  const topLine = usesBrandTargets
    ? planTopLine(isGeneralManager, teamTargets?.compare_to_lakhs, givenToReps, passesOn)
    : [];
  const hintFor = (brandId: string, planned: number) => {
    const target = targets.find((t) => t.brand_id === brandId);
    return target ? brandHint(target, planned, passesOn, isGeneralManager) : null;
  };
  // A brand with a target whose row was removed counts as ₹0 planned.
  const leftOut = targets
    .filter((t) => !editSplits.some((s) => s.brand_id === t.brand_id))
    .map((t) => ({ name: t.brand_name, note: brandHint(t, 0, passesOn, isGeneralManager).note }))
    .filter((t) => t.note !== null);

  const teamAmountText = showTeamAmount ? String(teamAmount).trim() : "";
  const teamAmountValue = teamAmountText === "" ? 0 : Number(teamAmountText);
  const hospitalsTotal = roundToPrecision(sumAllocation(rows.map((r) => Number(r.amount))), 2);
  // The plan total is the hospitals plus "My team" -- the one figure the
  // brand split covers (Target Plan Fixes D4).
  const total = roundToPrecision(hospitalsTotal + (Number.isNaN(teamAmountValue) ? 0 : teamAmountValue), 2);
  // BR-PL-05: an approved plan is its own benchmark; a revision still in
  // flight carries the last approved total. Drafts have none.
  const approvedBenchmark =
    existing?.status === "APPROVED"
      ? Number(existing.target_amount_lakhs)
      : existing?.previous_approved_total_lakhs != null
        ? Number(existing.previous_approved_total_lakhs)
        : null;
  const splitTotal = sumAllocation(editSplits.map((s) => Number(s.amount)));
  const splitBalanced = isAllocationBalanced(splitTotal, total, 2);
  // Positive = brands still short of the plan total; negative = over it
  // (e.g. hospital amounts were lowered after the brands were split).
  const splitGap = total - splitTotal;

  const updateRow = (i: number, patch: Partial<PlanRow>) =>
    setRows(rows.map((r, j) => (j === i ? { ...r, ...patch } : r)));

  const addCustomer = (account: EligibleAccount | null) => {
    if (!account || addedIds.has(account.id)) return;
    setRows([...rows, { account, amount: "", visit_frequency: DEFAULT_VISIT_FREQUENCY, objective: "" }]);
    setSearch("");
  };

  const addBrandSplitRow = () => {
    if (!addBrandId || !addBrandAmount) return;
    if (editSplits.find((s) => s.brand_id === addBrandId)) return;
    setEditSplits([...editSplits, { brand_id: addBrandId, amount: addBrandAmount }]);
    setAddBrandId("");
    setAddBrandAmount("");
  };

  // Save draft (submit=false) is deliberately lenient -- blank amounts go
  // as ₹0, the total may be ₹0 and the brand split needn't balance yet. All
  // of that is enforced on Submit, here and server-side (Basheer, 2026-09-28).
  const save = async (submit: boolean) => {
    if (rows.length === 0) throw new Error("Add at least one customer to the plan.");
    // A number box holding something unreadable ("40-") reports itself as
    // blank, which would save without a word: as ₹0 for a customer, as no
    // amount for "My team".
    const invalidRow = rows.find(
      (r) => amountRefs.current.get(r.account.id)?.validity.badInput || (r.amount.trim() !== "" && !isValidAmount(r.amount)),
    );
    if (invalidRow) throw new Error(`The amount for ${invalidRow.account.name} isn't a valid number.`);
    const blankRow = rows.find((r) => r.amount.trim() === "");
    if (submit && blankRow) throw new Error(`Enter an amount for ${blankRow.account.name} (₹0 is allowed).`);
    const teamAmountUnreadable = teamAmountRef.current?.validity.badInput ?? false;
    if (teamAmountUnreadable || (teamAmountText !== "" && !isValidAmount(teamAmountText))) {
      throw new Error("The \"My team\" amount must be a number of ₹0 or more.");
    }
    if (submit && total <= 0) throw new Error("The plan's total must be more than ₹0 — enter an amount for at least one customer.");
    const badSplit = editSplits.find((s) => !isValidAmount(s.amount));
    if (badSplit) throw new Error("Each brand split amount must be a number of ₹0 or more.");

    let brand_splits: BrandSplitEntry[] | undefined;
    if (brands.length > 0) {
      if (submit && (editSplits.length === 0 || !splitBalanced)) {
        throw new Error(
          splitGap < 0
            ? `Add customers for ${formatLakhs2(-splitGap)} more, or reduce the brand amounts`
            : `Your brand amounts add up to ${formatLakhs2(splitTotal)}, but the plan total is now ${formatLakhs2(total)}. `
              + `Add ${formatLakhs2(splitGap)} more before submitting.`,
        );
      }
      brand_splits = editSplits.map((s) => ({
        brand_id: s.brand_id,
        split_amount_lakhs: roundToPrecision(Number(s.amount), 2),
      }));
    }

    const trimmedNote = changeNote.trim();
    if (needsChangeNote && !trimmedNote) throw new Error("Please add a short note saying why the plan changed.");

    const accounts: PlanAccountEntry[] = rows.map((r) => ({
      account_id: r.account.id,
      planned_amount_lakhs: roundToPrecision(Number(r.amount) || 0, 2),
      visit_frequency: r.visit_frequency,
      strategic_objective: r.objective.trim() || null,
    }));

    const team_amount_lakhs = teamAmountText === "" ? null : roundToPrecision(teamAmountValue, 2);

    if (existing) {
      await updateTargetPlan(existing.id, {
        accounts,
        team_amount_lakhs,
        brand_splits,
        change_note: trimmedNote || null,
        submit,
      });
    } else {
      await createTargetPlan({
        sbu_id: sbuId,
        planning_period: period,
        accounts,
        team_amount_lakhs,
        brand_splits,
        submit,
      });
    }
    onSaved();
  };

  const title = `${existing && !isDraft ? "Revise " : ""}Plan & Coverage — ${formatPlanningPeriod(period)}`;

  return (
    <FormModal
      isOpen
      onClose={onClose}
      title={title}
      onSubmit={() => save(true)}
      submitLabel="Submit for approval"
      secondaryAction={canSaveDraft ? { label: "Save draft", onClick: () => save(false) } : undefined}
      maxWidth="64rem"
    >
      {existing?.status === "APPROVED" && (
        <Alert severity="info">Revising an approved plan sends it back for a fresh approval.</Alert>
      )}
      {existing?.status === "REJECTED" && (
        <Alert severity="info">Revising a rejected plan sends it back for a fresh approval.</Alert>
      )}
      {existing?.status === "REJECTED" && existing.decision_note && (
        <Alert severity="warning">Manager's note: {existing.decision_note}</Alert>
      )}
      {isDraft && (
        <Alert severity="info">This is a draft — only you can see it until you submit it.</Alert>
      )}
      {nothingLeftToPlan && (
        <Alert severity="warning">
          You have passed the whole target on. Submitting this plan takes the total above the SBU target; the approver can reject it.
        </Alert>
      )}

      {topLine.length > 0 && (
        <Box sx={{ display: "flex", flexWrap: "wrap", columnGap: 0.75 }}>
          {topLine.map((part, i) => (
            <Typography key={part} variant="body2" sx={{ fontWeight: 700, whiteSpace: "nowrap" }}>
              {i > 0 && "· "}{part}
            </Typography>
          ))}
        </Box>
      )}

      {/* My team: the manager's figure for their people, beside the hospital list (D2) */}
      {showTeamAmount && (
        <Box sx={{ display: "flex", flexDirection: "column", gap: 0.75 }}>
          <Typography variant="subtitle2" sx={{ fontWeight: 700 }}>My team</Typography>
          <Box sx={{ display: "flex", gap: 1.5, alignItems: "center", flexWrap: "wrap" }}>
            <TextField
              size="small"
              type="number"
              label="Amount (₹ Lakhs)"
              inputRef={teamAmountRef}
              value={teamAmount}
              onChange={(e) => setTeamAmount(e.target.value)}
              slotProps={{ htmlInput: { min: 0, step: "any", style: { textAlign: "right" } } }}
              sx={{ width: "11rem" }}
            />
            <Typography variant="caption" color="text.secondary" sx={{ flex: 1, minWidth: "14rem" }}>
              What your people are expected to bring in, on top of the customers below. Optional.
            </Typography>
          </Box>
        </Box>
      )}

      {/* Hospitals */}
      <Box sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
        <Typography variant="subtitle2" sx={{ fontWeight: 700 }}>Customers *</Typography>
        <Autocomplete
          options={pickerOptions}
          getOptionLabel={(a) => a.name}
          isOptionEqualToValue={(a, v) => a.id === v.id}
          filterOptions={(x) => x}
          value={null}
          inputValue={search}
          loading={eligibleLoading}
          onChange={(_e, account) => addCustomer(account)}
          onInputChange={(_e, value, reason) => { if (reason !== "reset") setSearch(value); }}
          renderOption={(props, a) => {
            const { key, ...optionProps } = props;
            return (
              <Box component="li" key={key} {...optionProps} sx={{ display: "flex", gap: 1, alignItems: "center" }}>
                <Box sx={{ flex: 1 }}>
                  {a.name}
                  <Typography component="span" variant="caption" color="text.secondary" sx={{ ml: 1 }}>{a.zone.name}</Typography>
                </Box>
                <BusinessPotentialChip value={a.business_potential} />
              </Box>
            );
          }}
          noOptionsText={search ? "No customers in your area match" : "No more customers in your area"}
          renderInput={(params) => (
            <TextField {...params} size="small" placeholder="Search to add a customer from your area" />
          )}
          size="small"
          fullWidth
        />

        {rows.length === 0 && (
          <Typography color="text.secondary" variant="body2">No customers added yet.</Typography>
        )}

        {rows.map((r, i) => (
          <Box
            key={r.account.id}
            sx={{ border: "1px solid", borderColor: "divider", borderRadius: 1.5, p: 1.25, display: "flex", flexDirection: "column", gap: 1 }}
          >
            <Box sx={{ display: "flex", alignItems: "center", gap: 1, flexWrap: "wrap" }}>
              <Typography variant="body2" sx={{ fontWeight: 700 }}>{r.account.name}</Typography>
              <Typography variant="caption" color="text.secondary">{r.account.zone.name}</Typography>
              <BusinessPotentialChip value={r.account.business_potential} />
              <Box sx={{ flex: 1 }} />
              <IconButton size="small" aria-label={`Remove ${r.account.name}`} onClick={() => setRows(rows.filter((_, j) => j !== i))}>
                <Box component="span" sx={{ fontWeight: 900, lineHeight: 1 }}>×</Box>
              </IconButton>
            </Box>
            <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap" }}>
              <TextField
                select
                size="small"
                label="Visits"
                value={r.visit_frequency}
                onChange={(e) => updateRow(i, { visit_frequency: e.target.value as VisitFrequency })}
                sx={{ width: "9rem" }}
              >
                {VISIT_FREQUENCIES.map((f) => (
                  <MenuItem key={f} value={f}>{VISIT_FREQUENCY_LABEL[f]}</MenuItem>
                ))}
              </TextField>
              <TextField
                size="small"
                type="number"
                label="Amount (₹ Lakhs)"
                inputRef={(el: HTMLInputElement | null) => {
                  if (el) amountRefs.current.set(r.account.id, el);
                  else amountRefs.current.delete(r.account.id);
                }}
                value={r.amount}
                onChange={(e) => updateRow(i, { amount: e.target.value })}
                slotProps={{ htmlInput: { min: 0, step: "any", style: { textAlign: "right" } } }}
                sx={{ width: "9rem" }}
              />
              <TextField
                size="small"
                label="Objective (optional)"
                value={r.objective}
                onChange={(e) => updateRow(i, { objective: e.target.value })}
                slotProps={{ htmlInput: { maxLength: 1000 } }}
                sx={{ flex: 1, minWidth: "12rem" }}
              />
            </Box>
          </Box>
        ))}

        <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderTop: "2px solid", borderColor: "divider", pt: 1 }}>
          <Typography variant="body2" color="text.secondary">
            {rows.length} customer{rows.length === 1 ? "" : "s"}
          </Typography>
          <Typography sx={{ fontWeight: 800 }}>
            Plan total: {formatLakhs2(total)}
            {showTeamAmount && teamAmountValue > 0 && (
              <Typography component="span" variant="caption" color="text.secondary" sx={{ fontWeight: 400, ml: 1 }}>
                (customers {formatLakhs2(hospitalsTotal)} + My team {formatLakhs2(teamAmountValue)})
              </Typography>
            )}
          </Typography>
        </Box>
      </Box>

      {approvedBenchmark !== null && total < approvedBenchmark && (
        <Alert severity="warning">
          {formatLakhs2(total)} is {formatLakhs2(approvedBenchmark - total)} below your approved plan of{" "}
          {formatLakhs2(approvedBenchmark)} — add customers or raise amounts to close the gap. You can still submit;
          your manager will see both figures.
        </Alert>
      )}

      {highAtZero.length > 0 && (
        <Alert severity="error">
          <Box component="ul" sx={{ m: 0, pl: 2 }}>
            {highAtZero.map((r) => (
              <li key={`hz-${r.account.id}`}>{r.account.name} is rated High potential but planned at ₹0.</li>
            ))}
          </Box>
          <Typography variant="caption" sx={{ display: "block", mt: 0.5 }}>A reminder only — you can still save.</Typography>
        </Alert>
      )}

      {(mediumLowAtZero.length > 0 || liveOverlaps.length > 0) && (
        <Alert severity="warning">
          <Box component="ul" sx={{ m: 0, pl: 2 }}>
            {mediumLowAtZero.map((r) => (
              <li key={`rz-${r.account.id}`}>
                {r.account.name} is rated {BUSINESS_POTENTIAL_LABEL[toBusinessPotential(r.account.business_potential)]} potential but planned at ₹0.
              </li>
            ))}
            {liveOverlaps.map((w) => (
              <li key={`ov-${w.account_id}-${w.colleague_name}`}>
                {w.colleague_name ?? "A colleague"} in your SBU has also planned {w.account_name} this quarter.
              </li>
            ))}
          </Box>
          <Typography variant="caption" sx={{ display: "block", mt: 0.5 }}>These are reminders only — you can still save.</Typography>
        </Alert>
      )}

      {/* Brand split -- mandatory whenever the SBU has an active brand
          (Brand-Level Target Planning decision #1), now against the live
          hospital total instead of a typed-in amount. */}
      {brands.length > 0 && (
        <Box sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
          <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
            <Typography variant="subtitle2" sx={{ fontWeight: 700 }}>
              {isGeneralManager ? "Own Plan" : "Split by Brand"} *
            </Typography>
            <Typography variant="caption" sx={{ fontWeight: 700, color: splitBalanced ? "success.main" : "warning.main" }}>
              {splitBalanced
                ? "Fully allocated"
                : splitGap < 0
                  ? `Add customers for ${formatLakhs2(-splitGap)} more, or reduce the brand amounts`
                  : `${formatLakhs2(splitGap)} still to allocate`}
            </Typography>
          </Box>

          {editSplits.map((s, i) => {
            const brand = brands.find((b) => b.id === s.brand_id);
            return (
              <Box key={s.brand_id} sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                <BrandLabel name={brand?.name ?? s.brand_id} hint={hintFor(s.brand_id, Number(s.amount) || 0)} />
                <TextField
                  type="number"
                  size="small"
                  value={s.amount}
                  onChange={(e) => setEditSplits(editSplits.map((sp, j) => (j === i ? { ...sp, amount: e.target.value } : sp)))}
                  slotProps={{ htmlInput: { min: 0, step: "any", style: { textAlign: "right" } } }}
                  sx={{ width: "7rem" }}
                />
                <IconButton size="small" onClick={() => setEditSplits(editSplits.filter((_, j) => j !== i))}>
                  <Box component="span" sx={{ fontWeight: 900, lineHeight: 1 }}>×</Box>
                </IconButton>
              </Box>
            );
          })}

          {leftOut.map((t) => (
            <Typography key={t.name} variant="caption" color={t.note?.warning ? "warning.main" : "text.secondary"}>
              {t.name}: {t.note?.text}
            </Typography>
          ))}

          {brands.filter((b) => !editSplits.find((s) => s.brand_id === b.id)).length > 0 && (
            <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
              <TextField
                select
                size="small"
                value={addBrandId}
                onChange={(e) => setAddBrandId(e.target.value)}
                sx={{ flex: 1 }}
                slotProps={{ select: { displayEmpty: true } }}
              >
                <MenuItem value="">Select brand</MenuItem>
                {brands
                  .filter((b) => !editSplits.find((s) => s.brand_id === b.id))
                  .map((b) => (
                    <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>
                  ))}
              </TextField>
              <TextField
                type="number"
                size="small"
                placeholder="Amount"
                value={addBrandAmount}
                onChange={(e) => setAddBrandAmount(e.target.value)}
                sx={{ width: "7rem" }}
              />
              <Button size="small" onClick={addBrandSplitRow} disabled={!addBrandId || !addBrandAmount}>
                Add
              </Button>
            </Box>
          )}
        </Box>
      )}

      {needsChangeNote && (
        <TextField
          label="Why did the plan change? *"
          value={changeNote}
          onChange={(e) => setChangeNote(e.target.value)}
          fullWidth
          size="small"
          multiline
          minRows={2}
          slotProps={{ htmlInput: { maxLength: 2000 } }}
          helperText="Your manager sees this when approving the revised plan."
        />
      )}
    </FormModal>
  );
}
