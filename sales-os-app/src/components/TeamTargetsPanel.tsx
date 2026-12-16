import { useState } from "react";
import { useQueries, useQuery, useQueryClient } from "@tanstack/react-query";
import { Alert, Box, Button, TextField, Typography } from "@mui/material";
import TableOrCards, { TocCell, TocRow } from "./TableOrCards";
import ConfirmDialog from "./ConfirmDialog";
import { getTeamTargets, removePersonTarget, setPersonTarget } from "../services/targetPlanning";
import { formatLakhs, formatPlanningPeriod } from "../utils/formatter";
import type { PersonBrandAmount } from "../types/targetPlanning";

// "Critical Care: EDAN ₹45.0L · Maquet ₹15.0L" -- a person's brand figures on one line.
function brandsText(brands: PersonBrandAmount[]) {
  return brands.map((b) => `${b.brand_name} ${formatLakhs(Number(b.amount_lakhs))}`).join(" · ");
}

const NOT_SPLIT = "Not split by brand";

// Annual Target Planning D30, D33, D45, D57, D62. The same request feeds the
// Team targets panel and the My Targets tab (same key, fetched once).
function useTeamTargets(sbuId: string, period: string) {
  return useQuery({
    queryKey: ["planning", "team-targets", sbuId, period],
    queryFn: () => getTeamTargets(sbuId, period),
  });
}

// Each manager divides their own quarterly target among the people who
// report to them, one figure per person, with a plain note while the figures
// differ from the target (D33; wording changed by Target Plan Fixes D1). Admin/GM divide the SBU target among the people at the
// top of the SBU (D62). Hidden for anyone with no one reporting to them.
// Its own card on the screen (D75).
export default function TeamTargetsPanel({ sbuId, period, isCompanyWide, isAdmin }: { sbuId: string; period: string; isCompanyWide: boolean; isAdmin: boolean }) {
  const queryClient = useQueryClient();
  const { data, isError } = useTeamTargets(sbuId, period);
  // The row being edited and the text of each brand's box (by brand id).
  const [editing, setEditing] = useState<{ userId: string; drafts: Record<string, string> } | null>(null);
  // The person whose Remove is waiting for a yes (D31).
  const [removing, setRemoving] = useState<{ userId: string; name: string } | null>(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (isError) {
    return <Alert severity="error" sx={{ mb: 2 }}>Couldn't load team targets. Refresh to try again.</Alert>;
  }
  if (!data || data.reports.length === 0) return null;

  // One box per brand the setter has to divide (D7), then any brand the person
  // already holds that was taken away above, so it can still be lowered.
  const boxesFor = (userId: string): { brandId: string; name: string }[] => {
    const boxes = data.compare_to_brands.map((b) => ({ brandId: b.brand_id, name: b.brand_name }));
    const held = data.reports.find((r) => r.user_id === userId)?.brands ?? [];
    for (const b of held) {
      if (!boxes.some((x) => x.brandId === b.brand_id)) boxes.push({ brandId: b.brand_id, name: b.brand_name });
    }
    return boxes;
  };
  // Empty box = nothing for that brand. The total is worked out, never typed (D1).
  const draftAmount = (text: string) => (text.trim() === "" ? 0 : Number(text));
  const invalidBox = (text: string) => text.trim() !== "" && (!Number.isFinite(Number(text)) || Number(text) < 0);
  const draftValues = editing ? Object.values(editing.drafts) : [];
  const draftTotal = draftValues.reduce((sum, t) => sum + (invalidBox(t) ? 0 : draftAmount(t)), 0);
  const anyInvalid = draftValues.some(invalidBox);
  const canSave = editing !== null && !anyInvalid && draftTotal > 0;
  // Under each open box: what is being divided for that brand, and what is
  // left after the others' saved figures and the figure being typed.
  const leftLine = (brandId: string) => {
    const target = Number(data.compare_to_brands.find((b) => b.brand_id === brandId)?.amount_lakhs ?? 0);
    const others = data.reports
      .filter((r) => r.user_id !== editing?.userId)
      .reduce((sum, r) => sum + Number(r.brands.find((b) => b.brand_id === brandId)?.amount_lakhs ?? 0), 0);
    const text = editing?.drafts[brandId] ?? "";
    const left = Math.round((target - others - (invalidBox(text) ? 0 : draftAmount(text))) * 100) / 100;
    const rest = left < 0 ? `${formatLakhs(-left)} more than the target` : `${formatLakhs(left)} left to pass on`;
    return `${isCompanyWide ? "SBU target" : "Your target"} ${formatLakhs(target)} · ${rest}`;
  };

  const refresh = () => {
    queryClient.invalidateQueries({ queryKey: ["planning", "team-targets"] });
    queryClient.invalidateQueries({ queryKey: ["planning", "target-vs-actuals"] });
    // The roster says whether the General Manager has anything left to plan
    // (D16), so My Plans and Team Plans follow a target change at once.
    queryClient.invalidateQueries({ queryKey: ["target-plans", "roster"] });
  };

  const handleSave = async () => {
    if (!editing || !canSave) return;
    setSaving(true);
    setError(null);
    try {
      const brand_amounts = Object.entries(editing.drafts)
        .filter(([, text]) => text.trim() !== "")
        .map(([brandId, text]) => ({ brand_id: brandId, amount_lakhs: Number(text) }));
      await setPersonTarget({ user_id: editing.userId, planning_period: period, brand_amounts });
      setEditing(null);
      refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Couldn't save the target.");
    } finally {
      setSaving(false);
    }
  };

  // Asks first (Brand Targets per Person D31); the audit trail keeps the
  // removed figure (D74).
  const handleRemove = async () => {
    if (!removing) return;
    setSaving(true);
    setError(null);
    try {
      await removePersonTarget(removing.userId, period);
      setRemoving(null);
      refresh();
    } catch (err) {
      setRemoving(null);
      setError(err instanceof Error ? err.message : "Couldn't remove the target.");
    } finally {
      setSaving(false);
    }
  };

  const total = Number(data.reports_total_lakhs);
  const compareTo = data.compare_to_lakhs === null ? null : Number(data.compare_to_lakhs);
  const showYourTarget = !isCompanyWide && compareTo !== null;
  const anySet = data.reports.some((r) => r.target_lakhs !== null);
  // Before anyone has a target, say the target hasn't been handed down yet
  // rather than warning that it's short (Basheer, 2026-10-22).
  const notPassedOn = compareTo !== null && !anySet
    ? (isCompanyWide
      ? `The SBU target of ${formatLakhs(compareTo)} hasn't been passed on to the team yet.`
      : `Your target of ${formatLakhs(compareTo)} hasn't been passed on to your team yet.`)
    : null;
  // Nothing to divide: say why, and block Set target / Change (D26). Remove
  // still works.
  const blockedReason = isCompanyWide
    ? (data.compare_to_brands.length === 0
      ? "No brand has a target for the quarter yet. Set the brand targets on Brand Target Tracking first."
      : null)
    : compareTo === null
      ? "Your target isn't set yet. Ask your manager to set it first."
      : data.compare_to_brands.length === 0
        ? "Your target isn't split by brand yet. Ask your manager to set it first."
        : null;
  // One line per brand whose figures don't match (D8; a brand added later is
  // "isn't passed on yet", D27). Only once someone has brand figures.
  const brandLines: string[] = [];
  if (data.reports.some((r) => r.brands.length > 0)) {
    const passed = new Map<string, { name: string; sum: number }>();
    for (const r of data.reports) {
      for (const b of r.brands) {
        const row = passed.get(b.brand_id) ?? { name: b.brand_name, sum: 0 };
        row.sum += Number(b.amount_lakhs);
        passed.set(b.brand_id, row);
      }
    }
    const brandIds = new Map<string, string>();
    data.compare_to_brands.forEach((b) => brandIds.set(b.brand_id, b.brand_name));
    passed.forEach((v, id) => { if (!brandIds.has(id)) brandIds.set(id, v.name); });
    brandIds.forEach((name, id) => {
      const target = Number(data.compare_to_brands.find((b) => b.brand_id === id)?.amount_lakhs ?? 0);
      const given = passed.get(id)?.sum ?? 0;
      if (Math.round(given * 100) === Math.round(target * 100)) return;
      brandLines.push(given < target
        ? `${name}: ${formatLakhs(target - given)} isn't passed on yet.`
        : `${name}: ${formatLakhs(given - target)} more than its target.`);
    });
  }
  let warning: string | null = null;
  // A difference from the target is not a fault: a manager who sells, the GM
  // included, plans the rest themselves. Admin doesn't sell, so isn't asked
  // to (Target Plan Fixes D1, Basheer 2026-12-13).
  let difference: string | null = null;
  if (compareTo === null) {
    if (anySet && !blockedReason) warning = `${isCompanyWide ? "The SBU target" : "Your own target"} isn't set yet, so these can't be checked against it.`;
  } else if (anySet && Math.round(total * 100) !== Math.round(compareTo * 100)) {
    const diff = Math.abs(total - compareTo);
    const targetText = isCompanyWide ? `the SBU target of ${formatLakhs(compareTo)}` : `your ${formatLakhs(compareTo)} target`;
    difference = total < compareTo
      ? `You've passed on ${formatLakhs(total)} of ${targetText}. The other ${formatLakhs(diff)} isn't passed on yet${isAdmin ? "." : ": include it in your target plan."}`
      : `You've passed on ${formatLakhs(total)}, ${formatLakhs(diff)} more than ${targetText}.`;
  }

  return (
    <Box sx={{ bgcolor: "background.paper", borderRadius: 2, p: 2.5 }}>
      <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>Team Targets</Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
        {isCompanyWide
          ? `Divide the SBU target for ${formatPlanningPeriod(period)} among the people at the top of this SBU.`
          : `Divide your target for ${formatPlanningPeriod(period)} among the people who report to you.`}
      </Typography>
      {/* Every message sits above the list, so a long team doesn't bury it. */}
      {blockedReason && <Alert severity="info" sx={{ mb: 1.5 }}>{blockedReason}</Alert>}
      {notPassedOn && <Alert severity="info" sx={{ mb: 1.5 }}>{notPassedOn}</Alert>}
      {difference && <Alert severity="info" sx={{ mb: 1.5 }}>{difference}</Alert>}
      {brandLines.length > 0 && (
        <Alert severity="info" sx={{ mb: 1.5 }}>
          {brandLines.map((line) => <Box key={line}>{line}</Box>)}
        </Alert>
      )}
      {warning && <Alert severity="warning" sx={{ mb: 1.5 }}>{warning}</Alert>}
      {error && <Alert severity="error" sx={{ mb: 1.5 }}>{error}</Alert>}
      {/* On a phone each person is a card: name, target, buttons. */}
      <TableOrCards columns={[{ label: "Person" }, { label: "Target" }, { label: "Actions", align: "right" }]}>
          {data.reports.map((r) => {
            const isEditing = editing?.userId === r.user_id;
            return (
              <TocRow key={r.user_id}>
                <TocCell title>
                  {r.display_name}
                  {r.role_name && (
                    <Typography variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>{r.role_name}</Typography>
                  )}
                </TocCell>
                <TocCell label="Target" field={isEditing}>
                  {isEditing ? (
                    // One box per brand, one under the other, then the worked-out total.
                    <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5, py: 0.5 }}>
                      {boxesFor(r.user_id).map((box, i) => {
                        const text = editing.drafts[box.brandId] ?? "";
                        const bad = invalidBox(text);
                        return (
                          <Box key={box.brandId}>
                            <TextField
                              size="small"
                              type="number"
                              label={`${box.name} (₹ Lakhs)`}
                              value={text}
                              onChange={(e) => setEditing({ userId: r.user_id, drafts: { ...editing.drafts, [box.brandId]: e.target.value } })}
                              error={bad}
                              helperText={bad ? "Enter 0 or more" : undefined}
                              slotProps={{ htmlInput: { min: 0, step: "0.01" } }}
                              sx={{ width: "12rem" }}
                              autoFocus={i === 0}
                            />
                            <Typography variant="caption" color="text.secondary" sx={{ display: "block" }}>
                              {leftLine(box.brandId)}
                            </Typography>
                          </Box>
                        );
                      })}
                      {r.target_lakhs !== null && r.brands.length === 0 && (
                        <Typography variant="caption" color="text.secondary">
                          {formatLakhs(Number(r.target_lakhs))} isn't split by brand yet.
                        </Typography>
                      )}
                      <Typography variant="body2" sx={{ fontWeight: 600 }}>Total: {formatLakhs(draftTotal)}</Typography>
                    </Box>
                  ) : r.target_lakhs !== null ? (
                    <>
                      {formatLakhs(Number(r.target_lakhs))}
                      <Typography variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>
                        {r.brands.length > 0 ? brandsText(r.brands) : NOT_SPLIT}
                      </Typography>
                    </>
                  ) : (
                    <Typography component="span" variant="body2" color="text.secondary">Not set</Typography>
                  )}
                </TocCell>
                <TocCell action align="right">
                  {isEditing ? (
                    <>
                      <Button size="small" variant="contained" onClick={handleSave} disabled={!canSave || saving}>
                        {saving ? "Saving…" : "Save"}
                      </Button>
                      <Button size="small" onClick={() => { setEditing(null); setError(null); }} disabled={saving}>
                        Cancel
                      </Button>
                    </>
                  ) : (
                    <>
                      <Button
                        size="small"
                        onClick={() => {
                          setError(null);
                          const drafts: Record<string, string> = {};
                          for (const box of boxesFor(r.user_id)) drafts[box.brandId] = "";
                          for (const b of r.brands) drafts[b.brand_id] = String(Number(b.amount_lakhs));
                          setEditing({ userId: r.user_id, drafts });
                        }}
                        disabled={editing !== null || saving || blockedReason !== null}
                      >
                        {r.target_lakhs !== null ? "Change" : "Set target"}
                      </Button>
                      {r.target_lakhs !== null && (
                        <Button size="small" color="error" onClick={() => setRemoving({ userId: r.user_id, name: r.display_name })} disabled={editing !== null || saving}>
                          Remove
                        </Button>
                      )}
                    </>
                  )}
                </TocCell>
              </TocRow>
            );
          })}
          <TocRow total>
            <TocCell title>Total</TocCell>
            <TocCell label="Total">{formatLakhs(total)}</TocCell>
            {/* Admin/GM: the SBU Target card above already shows it (D75). */}
            <TocCell align="right" phone={showYourTarget} sx={{ color: "text.secondary" }}>
              {showYourTarget && (
                <Box component="span" sx={{ fontWeight: 400 }}>Your target: {formatLakhs(compareTo!)}</Box>
              )}
            </TocCell>
          </TocRow>
      </TableOrCards>
      <ConfirmDialog
        open={removing !== null}
        title={`Remove ${removing?.name.split(" ")[0] ?? ""}'s target for ${formatPlanningPeriod(period)}?`}
        message={`${removing?.name ?? "They"} will get a notification that it was removed.`}
        confirmLabel="Remove"
        busy={saving}
        onConfirm={handleRemove}
        onCancel={() => setRemoving(null)}
      />
    </Box>
  );
}

// Annual view of the same card (D75): each person's four quarterly targets
// and their year, view-only -- targets are set a quarter at a time, and the
// "short of" warnings stay quarterly (D33). The team's year is shown beside
// the viewer's own year, without a warning; Admin/GM's is the SBU's, already
// on the SBU Target card above, so not repeated.
export function AnnualTeamTargetsCard({ sbuId, quarters, yearLabel, isCompanyWide }: {
  sbuId: string;
  quarters: string[];
  yearLabel: string;
  isCompanyWide: boolean;
}) {
  const results = useQueries({
    queries: quarters.map((q) => ({
      queryKey: ["planning", "team-targets", sbuId, q],
      queryFn: () => getTeamTargets(sbuId, q),
    })),
  });

  if (results.some((r) => r.isError)) {
    return <Alert severity="error">Couldn't load team targets. Refresh to try again.</Alert>;
  }
  if (results.some((r) => !r.data)) return null;

  // One block per person who reported to the viewer in any quarter, in the
  // server's order; a quarter they weren't in shows "Not set".
  const people = new Map<string, { name: string; role: string | null; byQuarter: Record<string, number | null>; brandsByQuarter: Record<string, PersonBrandAmount[]> }>();
  results.forEach((r, i) => {
    for (const p of r.data!.reports) {
      if (!people.has(p.user_id)) people.set(p.user_id, { name: p.display_name, role: p.role_name, byQuarter: {}, brandsByQuarter: {} });
      people.get(p.user_id)!.byQuarter[quarters[i]] = p.target_lakhs === null ? null : Number(p.target_lakhs);
      people.get(p.user_id)!.brandsByQuarter[quarters[i]] = p.brands;
    }
  });
  if (people.size === 0) return null;

  const yearOf = (byQuarter: Record<string, number | null>) => {
    const set = quarters.map((q) => byQuarter[q]).filter((v): v is number => v != null);
    return set.length > 0 ? set.reduce((a, b) => a + b, 0) : null;
  };
  const teamYear = Array.from(people.values()).reduce((sum, p) => sum + (yearOf(p.byQuarter) ?? 0), 0);
  const compareSet = results.map((r) => r.data!.compare_to_lakhs).filter((v): v is string => v !== null);
  const compareYear = compareSet.length > 0 ? compareSet.reduce((a, b) => a + Number(b), 0) : null;
  const notSet = <Typography component="span" variant="body2" color="text.secondary">Not set</Typography>;

  return (
    <Box sx={{ bgcolor: "background.paper", borderRadius: 2, p: 2.5 }}>
      <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>Team Targets</Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
        Each person's quarterly targets for {yearLabel}. Switch to Quarterly to change a target.
      </Typography>
      {/* On a phone each person is one card with their quarters inside. */}
      <TableOrCards columns={[{ label: "Person / Quarter" }, { label: "Target" }]}>
          {Array.from(people.entries()).map(([userId, p]) => {
            const year = yearOf(p.byQuarter);
            return (
              <TocRow
                key={userId}
                total
                subRows={quarters.map((q) => {
                  const v = p.byQuarter[q];
                  return (
                    <TocRow key={`${userId}-${q}`}>
                      <TocCell title sx={{ pl: { sm: 3 }, color: "text.secondary", fontWeight: 400 }}>{formatPlanningPeriod(q)}</TocCell>
                      <TocCell label="Target">
                        {v != null ? (
                          <>
                            {formatLakhs(v)}
                            <Typography variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>
                              {(p.brandsByQuarter[q] ?? []).length > 0 ? brandsText(p.brandsByQuarter[q]) : NOT_SPLIT}
                            </Typography>
                          </>
                        ) : notSet}
                      </TocCell>
                    </TocRow>
                  );
                })}
              >
                <TocCell title>
                  {p.name} — Annual Total
                  {p.role && (
                    <Typography variant="caption" color="text.secondary" sx={{ display: "block", fontWeight: 400 }}>{p.role}</Typography>
                  )}
                </TocCell>
                <TocCell label="Year">{year !== null ? formatLakhs(year) : notSet}</TocCell>
              </TocRow>
            );
          })}
          <TocRow total>
            <TocCell title>Team total for {yearLabel}</TocCell>
            <TocCell label="Total">
              {formatLakhs(teamYear)}
              {/* Admin/GM: the SBU Target card above already shows the year (D75). */}
              {!isCompanyWide && (
                <Typography component="span" variant="body2" color="text.secondary" sx={{ fontWeight: 400 }}>
                  {" · "}Your target for the year:{" "}
                  {compareYear !== null ? formatLakhs(compareYear) : "not set yet"}
                </Typography>
              )}
            </TocCell>
          </TocRow>
      </TableOrCards>
    </Box>
  );
}
