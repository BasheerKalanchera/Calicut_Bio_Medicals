import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Alert, Box, Button, Chip, MenuItem, TextField, Typography } from "@mui/material";
import dayjs, { type Dayjs } from "dayjs";
import { useAuth } from "../contexts/AuthContext";
import { shadows } from "../theme/shadows";
import { listAuditLog } from "../services/auditLog";
import type { AuditLogResponse, AuditSaveResponse } from "../types/api-aliases";
import { formatDate, formatDateTime, formatIfStoredDate } from "../utils/dates";
import { formatPlanningPeriod } from "../utils/formatter";
import { DateBox } from "../components/DateBox";
import { DATE_PAIR_BOX_SX } from "../utils/datePicker";
import { HELP_SCREEN_GROUPS } from "../utils/helpScreens";

// Mirrors the backend's own gate (AuditLogService._AUDIT_LOG_ADMIN_ROLES) and
// the DB-level RLS policy on audit_log itself (audit_log_admin_gm_read,
// 0030_add_audit_log.py) -- same set TerritoryAdminScreen already uses. This
// screen is always mounted in the background (DemoApp.tsx) regardless of who's
// logged in, so without this the query below fires for every non-admin user
// and gets a 403 it was never going to get past.
const AUDIT_LOG_ADMIN_ROLES = new Set(["Admin", "General Manager"]);

// Every table the audit trigger watches (migrations 0030, 0041, 0059);
// mirrors the backend's _TABLE_SPECS.
const TABLE_OPTIONS = [
  { value: "account", label: "Account" },
  { value: "user_profile", label: "User" },
  { value: "product", label: "Product" },
  { value: "opportunity", label: "Opportunity" },
  { value: "stakeholder", label: "Stakeholder" },
  { value: "opportunity_item", label: "Opportunity Product" },
  { value: "split", label: "Split" },
  { value: "opportunity_stakeholder", label: "Opportunity Contact" },
  { value: "target_plan", label: "Plan" },
  { value: "target_plan_account", label: "Plan Customer" },
  { value: "target_plan_brand_split", label: "Plan Brand Split" },
  { value: "marketing_lead", label: "Marketing Lead" },
  { value: "project", label: "Project" },
  { value: "work_handover", label: "Work hand-over" },
  { value: "installed_asset", label: "Installed Equipment" },
  { value: "document", label: "Document" },
  { value: "user_zone", label: "User Zone" },
  { value: "zone", label: "Zone" },
  { value: "brand", label: "Brand" },
  { value: "model", label: "Model" },
  { value: "category", label: "Category" },
  { value: "help_page", label: "Help Page" },
  { value: "help_faq", label: "Help Question" },
];

// "What happened" filter and tags (Audit-Trail-Redesign plan, Basheer 2026-09-30).
const ACTION_OPTIONS = [
  { value: "INSERT", label: "Added" },
  { value: "UPDATE", label: "Changed" },
  { value: "DELETE", label: "Removed" },
];
const ACTION_TAG: Record<string, { label: string; color: "success" | "primary" | "error" }> = {
  INSERT: { label: "ADDED", color: "success" },
  UPDATE: { label: "CHANGED", color: "primary" },
  DELETE: { label: "REMOVED", color: "error" },
};

function tableLabel(table: string) {
  return TABLE_OPTIONS.find((t) => t.value === table)?.label ?? table;
}

const NBSP = String.fromCharCode(160);

function formatValue(v: unknown): string {
  if (v === null || v === undefined) return "—";
  if (typeof v === "object") return JSON.stringify(v);
  const text = String(v);
  const date = formatIfStoredDate(text);
  // Non-breaking spaces: a date and its time never split across two lines.
  if (date !== text) return date.replace(/ /g, NBSP);
  // A whole value like "2026-Q4" reads in month names; other text is unchanged.
  return formatPlanningPeriod(text);
}

const HAS_DATE_TIME = new RegExp(`${NBSP}[AP]M`);

// A Plan record is labelled "Name · 2026-Q4" by the backend.
function recordLabel(table: string | null | undefined, label: string) {
  return table === "target_plan" ? label.replace(/\d{4}-Q[1-4]/, formatPlanningPeriod) : label;
}

const HANDOVER_LEVEL_LABEL: Record<string, string> = {
  opportunity: "Opportunity",
  project: "Project",
  customer: "Customer",
};

// The "Work hand-over" row's `items` field (written by the hand-over service):
// names only, no ids -- one line per group that has anything in it.
function formatHandoverItems(v: unknown): string | null {
  if (!v || typeof v !== "object") return null;
  const items = v as Record<string, unknown>;
  const labels = (key: string) =>
    (Array.isArray(items[key]) ? (items[key] as { label?: string }[]) : []).map((x) => x.label ?? "—").join(", ");
  const lines: string[] = [];
  const groups: [string, string][] = [
    ["opportunities", "Opportunities"],
    ["projects", "Projects"],
    ["marketing_leads", "Marketing leads"],
  ];
  for (const [key, title] of groups) {
    const text = labels(key);
    if (text) lines.push(`${title}: ${text}`);
  }
  const actions = Array.isArray(items.next_actions)
    ? (items.next_actions as { level?: string; target_name?: string; reminder_text?: string; due_date?: string }[])
    : [];
  if (actions.length > 0) {
    lines.push(
      "Next actions: " +
        actions
          .map((a) => {
            const where = `${HANDOVER_LEVEL_LABEL[a.level ?? ""] ?? a.level ?? ""} ${a.target_name ?? "—"}`.trim();
            return `${where} — "${a.reminder_text ?? "—"}"${a.due_date ? `, due ${formatDate(a.due_date)}` : ""}`;
          })
          .join("; "),
    );
  }
  return lines.length > 0 ? lines.join("\n") : "Nothing moved";
}

// A help page's `sections` field: each heading, then its text as typed.
function formatHelpSections(v: unknown): string | null {
  if (!Array.isArray(v)) return null;
  return (v as { heading?: string; body?: string }[])
    .map((s) => `${s.heading ?? ""}\n${s.body ?? ""}`)
    .join("\n\n");
}

// A help question's `screens`: the screens' names, not their ids.
const HELP_SCREEN_NAMES = new Map(HELP_SCREEN_GROUPS.flatMap((g) => g.screens).map((s) => [s.id, s.label]));
function formatHelpScreens(v: unknown): string | null {
  if (!Array.isArray(v)) return null;
  return v.map((id) => HELP_SCREEN_NAMES.get(String(id)) ?? String(id)).join(", ");
}

// Readable text for one field of a logged row; falls back to the raw value.
function formatField(table: string, field: string, v: unknown): string {
  if (table === "work_handover" && field === "items") return formatHandoverItems(v) ?? formatValue(v);
  if (table === "help_page" && field === "sections") return formatHelpSections(v) ?? formatValue(v);
  if (table === "help_faq" && field === "screens") return formatHelpScreens(v) ?? formatValue(v);
  return formatValue(v);
}

interface AuditLogScreenProps {
  // Same click-through pattern NotificationBell/UrgentNotificationDialog
  // already use (DemoApp.tsx) -- lets a card jump straight to the
  // Opportunity/Account it belongs to.
  onSelectOpportunity?: (opp: { id: string; name: string }) => void;
  onSelectAccount?: (account: { id: string; name: string }) => void;
}

// One logged row inside a card. A Changed row lists only the fields that
// changed (the trigger stores just those). Added/Removed rows carry the full
// row, so their fields start collapsed.
function EntryRow({ entry, isOwner }: { entry: AuditLogResponse; isOwner: boolean }) {
  const tag = ACTION_TAG[entry.action] ?? { label: entry.action, color: "primary" as const };
  const isUpdate = entry.action === "UPDATE";
  const data = (entry.action === "INSERT" ? entry.new_data : entry.old_data) ?? {};
  const fields = Object.keys(isUpdate ? (entry.old_data ?? entry.new_data ?? {}) : data);
  const [showAll, setShowAll] = useState(false);
  const displayFields = isUpdate || showAll ? fields : [];

  return (
    <Box sx={{ py: 0.75, borderTop: "1px solid", borderColor: "divider" }}>
      <Box sx={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 1 }}>
        <Chip label={tag.label} size="small" color={tag.color} sx={{ fontWeight: 700, typography: "tiny", height: 20 }} />
        {!isOwner && (
          <Typography variant="body2">
            <Box component="span" sx={{ color: "text.secondary" }}>{tableLabel(entry.table_name)}: </Box>
            <strong>{recordLabel(entry.table_name, entry.record_label ?? "—")}</strong>
          </Typography>
        )}
      </Box>

      <Box sx={{ display: "flex", flexDirection: "column", gap: 0.5, mt: displayFields.length ? 0.5 : 0 }}>
        {displayFields.map((field) => {
          // *_data_display only carry fields the backend could resolve to a
          // name (a known foreign key, e.g. zone_id -> "North Kerala"); anything
          // else falls back to its raw stored value.
          const oldDisplay = entry.old_data_display?.[field] ?? formatField(entry.table_name, field, entry.old_data?.[field]);
          const newDisplay = entry.new_data_display?.[field] ?? formatField(entry.table_name, field, entry.new_data?.[field]);
          // A date with a time that does not fit beside the field name moves under it.
          const wraps = HAS_DATE_TIME.test(`${oldDisplay} ${newDisplay}`);
          return (
            <Box key={field} sx={{ display: "flex", flexWrap: wraps ? "wrap" : "nowrap", columnGap: 1, typography: "caption" }}>
              <Box component="span" sx={{ fontWeight: 700, minWidth: 140 }}>{field}</Box>
              {isUpdate ? (
                <Box component="span" sx={{ whiteSpace: "pre-line" }}>
                  <Box component="span" sx={{ color: "text.secondary" }}>{oldDisplay}</Box>
                  {" → "}
                  <Box component="span" sx={{ fontWeight: 700 }}>{newDisplay}</Box>
                </Box>
              ) : (
                <Box component="span" sx={{ color: "text.secondary", whiteSpace: "pre-line", minWidth: 0, overflowWrap: "anywhere" }}>
                  {entry.action === "INSERT" ? newDisplay : oldDisplay}
                </Box>
              )}
            </Box>
          );
        })}
      </Box>

      {!isUpdate && fields.length > 0 && (
        <Button size="small" onClick={() => setShowAll((v) => !v)} sx={{ mt: 0.25, typography: "caption2", textTransform: "none", p: 0 }}>
          {showAll ? "Hide fields" : `Show all ${fields.length} fields`}
        </Button>
      )}
    </Box>
  );
}

// One card per record touched in a save: the record itself and/or its lines
// (e.g. an Opportunity's value change plus a product swap).
function RecordCard({
  save,
  entries,
  onSelectOpportunity,
  onSelectAccount,
}: { save: AuditSaveResponse; entries: AuditLogResponse[] } & AuditLogScreenProps) {
  const first = entries[0];
  const ownerEntry = entries.find((e) => e.table_name === first.owner_type && e.record_id === first.owner_id);
  const ownerName = recordLabel(first.owner_type, first.owner_label ?? first.owner_id ?? "—");
  const ownerId = first.owner_id;
  const clickable = !!ownerId && (first.owner_type === "opportunity" || first.owner_type === "account");
  const context = ownerEntry && ownerEntry.parent_type && ownerEntry.parent_id && ownerEntry.parent_label ? ownerEntry : null;

  return (
    <Box sx={{ bgcolor: "background.paper", borderRadius: "1rem", boxShadow: shadows.sm, border: "1px solid", borderColor: "divider", p: 2 }}>
      <Box sx={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 1, mb: 0.5 }}>
        <Typography variant="body2" sx={{ fontWeight: 700 }}>{tableLabel(first.owner_type)}</Typography>
        {clickable ? (
          <Chip
            label={ownerName}
            size="small"
            variant="outlined"
            clickable
            onClick={() => {
              if (first.owner_type === "account") onSelectAccount?.({ id: ownerId!, name: ownerName });
              else onSelectOpportunity?.({ id: ownerId!, name: ownerName });
            }}
            sx={{ typography: "caption2", height: 22 }}
          />
        ) : (
          <Typography variant="body2">{ownerName}</Typography>
        )}
        {context && (
          <Chip
            label={`${tableLabel(context.parent_type!)}: ${recordLabel(context.parent_type, context.parent_label!)}`}
            size="small"
            variant="outlined"
            clickable={context.parent_type === "account"}
            onClick={() => {
              if (context.parent_type === "account") onSelectAccount?.({ id: context.parent_id!, name: context.parent_label! });
            }}
            sx={{ typography: "tiny", height: 20 }}
          />
        )}
        <Box sx={{ flex: 1 }} />
        <Typography variant="caption" color="text.secondary">{formatDateTime(save.changed_at)}</Typography>
      </Box>

      <Typography variant="caption" color="text.secondary" sx={{ display: "block", mb: 0.5 }}>
        Changed by: <strong>{save.changed_by_name ?? "Direct database access (no logged-in user)"}</strong>
      </Typography>

      {entries.map((entry) => (
        <EntryRow key={entry.id} entry={entry} isOwner={entry === ownerEntry} />
      ))}
    </Box>
  );
}

// Splits one save into one card per record it touched, owner first-seen order.
function groupByOwner(save: AuditSaveResponse): AuditLogResponse[][] {
  const groups = new Map<string, AuditLogResponse[]>();
  for (const entry of save.entries) {
    const key = `${entry.owner_type}:${entry.owner_id ?? entry.record_id}`;
    const list = groups.get(key);
    if (list) list.push(entry);
    else groups.set(key, [entry]);
  }
  // The record's own change first, then its lines.
  return [...groups.values()].map((list) =>
    [...list].sort((a, b) => Number(b.table_name === b.owner_type) - Number(a.table_name === a.owner_type)),
  );
}

export default function AuditLogScreen({ onSelectOpportunity, onSelectAccount }: AuditLogScreenProps) {
  const { userProfile } = useAuth();
  const isAdmin = AUDIT_LOG_ADMIN_ROLES.has((userProfile as any)?.role_name);

  const [tableFilter, setTableFilter] = useState<string>("");
  const [actionFilter, setActionFilter] = useState<string>("");
  const [dateFrom, setDateFrom] = useState<Dayjs | null>(null);
  const [dateTo, setDateTo] = useState<Dayjs | null>(null);
  const [page, setPage] = useState(1);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["audit-log", tableFilter, actionFilter, dateFrom?.format("YYYY-MM-DD"), dateTo?.format("YYYY-MM-DD"), page],
    queryFn: () =>
      listAuditLog({
        table_name: tableFilter || undefined,
        action: actionFilter || undefined,
        date_from: dateFrom ? dateFrom.startOf("day").toISOString() : undefined,
        date_to: dateTo ? dateTo.endOf("day").toISOString() : undefined,
        page,
        page_size: 50,
      }),
    enabled: isAdmin,
  });

  const saves = data?.items ?? [];
  const totalPages = data?.total_pages ?? 1;
  const total = data?.total ?? 0;

  if (!isAdmin) return null;

  return (
    <Box sx={{ height: "100%", display: "flex", flexDirection: "column", overflow: "hidden" }}>
      <Box sx={{ p: 3, pb: 2, flexShrink: 0 }}>
        <Typography variant="h6" sx={{ fontWeight: 700, mb: 2 }}>Audit Log</Typography>
        <Box sx={{ display: "flex", flexWrap: "wrap", gap: 1 }}>
          <TextField
            select
            value={tableFilter}
            onChange={(e) => { setTableFilter(e.target.value); setPage(1); }}
            size="small"
            sx={{ minWidth: 160 }}
            slotProps={{ select: { displayEmpty: true } }}
          >
            <MenuItem value="">All Tables</MenuItem>
            {TABLE_OPTIONS.map((t) => (
              <MenuItem key={t.value} value={t.value}>{t.label}</MenuItem>
            ))}
          </TextField>
          <TextField
            select
            label="What happened"
            value={actionFilter}
            onChange={(e) => { setActionFilter(e.target.value); setPage(1); }}
            size="small"
            sx={{ minWidth: 160 }}
            slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
          >
            <MenuItem value="">All</MenuItem>
            {ACTION_OPTIONS.map((a) => (
              <MenuItem key={a.value} value={a.value}>{a.label}</MenuItem>
            ))}
          </TextField>
          <Box sx={{ display: "flex", gap: 1, maxWidth: "100%", minWidth: 0 }}>
            <DateBox
              label="From"
              value={dateFrom?.format("YYYY-MM-DD") ?? ""}
              onChange={(v) => { setDateFrom(v ? dayjs(v) : null); setPage(1); }}
              sx={DATE_PAIR_BOX_SX}
            />
            <DateBox
              label="To"
              value={dateTo?.format("YYYY-MM-DD") ?? ""}
              onChange={(v) => { setDateTo(v ? dayjs(v) : null); setPage(1); }}
              sx={DATE_PAIR_BOX_SX}
            />
          </Box>
        </Box>
      </Box>

      <Box sx={{ flex: 1, overflowY: "auto", px: 3, pb: 3 }}>
        {isLoading && (
          <Box sx={{ display: "flex", alignItems: "center", justifyContent: "center", py: 6 }}>
            <Typography color="text.secondary" sx={{ fontWeight: 700 }}>Loading audit log...</Typography>
          </Box>
        )}

        {isError && (
          <Alert
            severity="error"
            action={<Button color="inherit" size="small" onClick={() => refetch()}>Retry</Button>}
            sx={{ mb: 2 }}
          >
            Couldn't load the audit log.
          </Alert>
        )}

        {!isLoading && !isError && saves.length === 0 && (
          <Box sx={{ textAlign: "center", py: 6, bgcolor: "background.paper", borderRadius: "1.5rem", border: "2px dashed", borderColor: "divider" }}>
            <Typography color="text.secondary" sx={{ fontStyle: "italic" }}>No audit entries match these filters.</Typography>
          </Box>
        )}

        {!isLoading && saves.length > 0 && (
          <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5 }}>
            {saves.flatMap((save) =>
              groupByOwner(save).map((entries) => (
                <RecordCard
                  key={`${save.changed_at}:${entries[0].id}`}
                  save={save}
                  entries={entries}
                  onSelectOpportunity={onSelectOpportunity}
                  onSelectAccount={onSelectAccount}
                />
              )),
            )}
          </Box>
        )}

        {totalPages > 1 && (
          <Box sx={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 1.5, mt: 3 }}>
            <Button size="small" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}>Prev</Button>
            <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 700 }}>
              Page {page} of {totalPages} ({total} saves)
            </Typography>
            <Button size="small" onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page === totalPages}>Next</Button>
          </Box>
        )}
      </Box>
    </Box>
  );
}
