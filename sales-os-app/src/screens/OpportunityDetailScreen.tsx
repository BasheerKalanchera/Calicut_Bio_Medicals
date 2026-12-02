import { useState, useRef, useCallback, useEffect } from "react";
import { useQuery, useQueryClient, useMutation } from "@tanstack/react-query";
import {
  Alert,
  Box,
  Button,
  Checkbox,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControlLabel,
  IconButton,
  MenuItem,
  TextField,
  Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import CheckIcon from "@mui/icons-material/Check";
import VisibilityIcon from "@mui/icons-material/Visibility";
import {
  getOpportunity,
  listOpportunityItems,
  listOpportunitySplits,
  canEditOpportunitySplits,
  canEditOpportunityItems,
  listOpportunityStakeholders,
  patchOpportunity,
  replaceOpportunityItems,
  replaceOpportunitySplits,
  addOpportunityStakeholder,
  removeOpportunityStakeholder,
  updateOpportunityStakeholder,
} from "../services/opportunities";
import { listStakeholders, listProjects } from "../services/accounts";
import { listActivitiesByOpportunity, listOpportunityReminders } from "../services/activities";
import { listStages, listStatuses, listRepUsers, listHoldReasons, listLossReasons, listLeadSources, listGateOverrideReasons } from "../services/masterData";
import { listProducts } from "../services/products";
import { listOpportunityDocuments, uploadOpportunityDocument, getDocumentDownloadUrl, deleteDocument } from "../services/documents";
import type { PipelineOpportunity, PipelinePage, DocumentResponse, ReminderResponse } from "../types/api-aliases";
import type { DraftOpportunityItem, ProductOption } from "../types/opportunityItems";
import { isReactivationOverdue, HIGH_CHANCE_NEEDS_CLOSURE_DATE_MSG, needsClosureDateForChance, breaksHighChanceRule } from "../utils/opportunityStatus";
import { itemsTotal, roundLakhs } from "../utils/opportunityItems";
import { sumAllocation, isAllocationBalanced } from "../utils/allocationSplit";
import ActivityTimeline from "../components/ActivityTimeline";
import LogActivityModal from "../components/LogActivityModal";
import FormModal from "../components/FormModal";
import NextActionsPanel from "../components/NextActionsPanel";
import CloseReminderModal, { type StageChangeDraft, type StageChangeNote } from "../components/CloseReminderModal";
import { SilentModalError } from "../lib/formErrors";
import OpportunityItemAddRow from "../components/OpportunityItemAddRow";
import OpportunityItemsList from "../components/OpportunityItemsList";
import { useAuth } from "../contexts/AuthContext";
import { shadows } from "../theme/shadows";
import ConfirmDialog from "../components/ConfirmDialog";
import { getTodayIso } from "../utils/formatter";

// Stage display_order thresholds (from Seed-Data.sql) at which each stage-gated
// field first becomes relevant -- mirrors backend/app/domains/opportunity/
// validators.py's BR-OP-00 gates exactly. A field showing purely from an
// already-set value (not from the stage threshold) is never hidden by this --
// see each field's render condition below (Backlog decision, 2026-08-18).
const STAGE_ORDER_QUALIFIED = 20;
const STAGE_ORDER_DEMO = 30;
const STAGE_ORDER_NEGOTIATION = 50;
const STAGE_ORDER_ORDER = 60;
const STAGE_ORDER_DELIVERY = 70;
// BR-OP-17: Won only from this stage, with full payment confirmed.
const STAGE_ORDER_PAYMENT_PENDING = 80;

const GATE_OVERRIDE_ESCALATION_ROLE = "General Manager";

interface Props {
  opportunityId: string;
  // Often just an {id, name} reference (e.g. Reminder click-through) rather
  // than a full PipelineOpportunity (e.g. Pipeline navigation) — same
  // any-typed seed convention as Customer360Screen's initialAccount.
  initialOpportunity?: any;
  onBack: () => void;
  onOpportunityUpdate?: (opp: PipelineOpportunity) => void;
  // Set by entry points that know which tab the user actually wants (e.g.
  // Customer 360's stakeholder bridge list) so navigation doesn't always
  // land on Overview first.
  initialTab?: TabId;
  // Set by a comment/manager-note notification click -- passed straight
  // through to ActivityTimeline so it can scroll to and highlight the exact
  // Activity the notification was about.
  highlightActivityId?: string;
}

const TABS = [
  { id: "overview",      label: "Overview" },
  { id: "activity",      label: "Activity" },
  { id: "next-actions",  label: "Next Actions" },
  { id: "products",      label: "Products" },
  { id: "splits",        label: "Splits" },
  { id: "stakeholders",  label: "Stakeholders" },
  { id: "documents",     label: "Documents" },
] as const;

type TabId = typeof TABS[number]["id"];

// Local stopgap types — these services return Promise<unknown> today.
// TODO(fix-at-service-layer): give these functions real return types; see
// docs/Backlog.md "Type the shared frontend service functions properly". Remove these once fixed.
interface StageOption { id: string; stage_name: string; stage_code: string; display_order: number; default_win_probability: string }
interface StatusOption { id: string; status_code: string; status_name: string; is_terminal?: boolean }
interface UserOption { id: string; display_name: string }
// role_name/manager_id: only the scope="all" user fetches (referralUsers below)
// populate these -- needed to resolve a gate override approver's eligibility
// (owner's manager_id, or role_name === "General Manager") client-side for the
// picker's option set. Same underlying UserListResponse shape as UserOption,
// just not narrowed away.
interface AllUserOption extends UserOption { role_name: string; manager_id: string | null }
interface HoldReasonOption { id: string; reason_name: string }
interface LossReasonOption { id: string; reason_name: string; reason_code: string }
interface LeadSourceOption { id: string; name: string }
interface GateOverrideReasonOption { id: string; reason_name: string }
interface StakeholderOption { id: string; name: string; designation?: string | null }

// ---------------------------------------------------------------------------
// Shared presentational helpers
// ---------------------------------------------------------------------------
function Field({ label, value }: { label: string; value?: string | null }) {
  return (
    <Box>
      <Typography sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em", mb: 0.25 }}>
        {label}
      </Typography>
      <Typography sx={{ typography: "caption", fontWeight: 500, color: "gray.800" }}>
        {value ?? "—"}
      </Typography>
    </Box>
  );
}

function StageBadge({ name }: { name: string }) {
  return (
    <Box
      component="span"
      sx={{ typography: "tiny",
        px: 1, py: 0.5, borderRadius: "0.5rem", bgcolor: "blue.50", color: "blue.700",
        fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em",
      }}
    >
      <Box component="span" sx={{ opacity: 0.65, fontWeight: 700, mr: 0.5 }}>Stage:</Box>
      {name}
    </Box>
  );
}

function StatusBadge({ code, name }: { code: string; name: string }) {
  const colours: Record<string, { bg: string; color: string }> = {
    ACTIVE:  { bg: "emerald.50", color: "emerald.700" },
    ON_HOLD: { bg: "amber.50", color: "amber.700" },
    STALLED: { bg: "gray.100", color: "gray.500" },
    WON:     { bg: "blue.50", color: "blue.700" },
    LOST:    { bg: "red.50", color: "red.600" },
  };
  const c = colours[code] ?? colours.STALLED;
  return (
    <Box
      component="span"
      sx={{ typography: "tiny",
        px: 1, py: 0.5, borderRadius: "0.5rem", bgcolor: c.bg, color: c.color,
        fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em",
      }}
    >
      <Box component="span" sx={{ opacity: 0.65, fontWeight: 700, mr: 0.5 }}>Status:</Box>
      {name}
    </Box>
  );
}

function LoadingPlaceholder() {
  return (
    <Box
      sx={{ typography: "caption",
        py: 6, display: "flex", alignItems: "center", justifyContent: "center",
        color: "gray.300", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.1em",
        animation: "opp-detail-pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "@keyframes opp-detail-pulse": { "0%, 100%": { opacity: 1 }, "50%": { opacity: 0.5 } },
      }}
    >
      Loading…
    </Box>
  );
}

function EmptyPlaceholder({ message }: { message: string }) {
  return (
    <Box sx={{ typography: "caption", py: 6, display: "flex", alignItems: "center", justifyContent: "center", color: "gray.400", textAlign: "center", px: 4 }}>
      {message}
    </Box>
  );
}

// ---------------------------------------------------------------------------
// Overview tab
// ---------------------------------------------------------------------------
function OverviewTab({
  opp, onEdit, holdReasonName, lossReasonName,
}: {
  opp: PipelineOpportunity;
  onEdit: () => void;
  holdReasonName?: string;
  lossReasonName?: string;
}) {
  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
      <Box sx={{ bgcolor: "background.paper", borderRadius: "1rem", boxShadow: shadows.sm, border: "1px solid", borderColor: "gray.100", p: 2.5 }}>
        <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", mb: 2 }}>
          <Typography component="h4" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em" }}>
            Opportunity Details
          </Typography>
          <Button
            onClick={onEdit}
            disableRipple
            sx={{ typography: "caption",
              px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900,
              textTransform: "uppercase", letterSpacing: "0.05em", color: "primary.main", bgcolor: "blue.50",
              "&:hover": { bgcolor: "blue.100" },
            }}
          >
            Edit
          </Button>
        </Box>
        <Box sx={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 2 }}>
          <Field label="Demo Start"          value={opp.demo_start_date ?? null} />
          <Field label="Demo End"            value={opp.demo_end_date ?? null} />
          <Field label="Expected Closure"    value={opp.expected_closure_date ?? null} />
          <Field label="PO Number"           value={opp.po_number ?? null} />
          <Field label="PO Date"             value={opp.po_date ?? null} />
          <Field label="SBU"              value={opp.sbu.name} />
          <Field label="Lead Source"         value={opp.lead_source?.name ?? null} />
          <Field label="Associated Project"  value={opp.project?.name ?? null} />
          <Field label="Referred By"         value={opp.referred_by?.display_name ?? opp.referred_by_note ?? null} />
        </Box>
        {opp.status.status_code === "ON_HOLD" && (
          <Box sx={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 2, mt: 2, p: 1.5, borderRadius: "0.75rem", bgcolor: "amber.50", border: "1px solid", borderColor: "amber.200" }}>
            <Field label="Hold Reason"       value={holdReasonName ?? null} />
            <Field label="Reactivation Date" value={opp.reactivation_date ?? null} />
          </Box>
        )}
        {opp.status.status_code === "LOST" && (
          <Box sx={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 2, mt: 2, p: 1.5, borderRadius: "0.75rem", bgcolor: "red.50", border: "1px solid", borderColor: "red.200" }}>
            <Field label="Loss Reason"      value={lossReasonName ?? null} />
            <Field label="Competitor Name"  value={opp.competitor_name ?? null} />
            <Field label="Competing product" value={opp.competitor_product_name ?? null} />
          </Box>
        )}
        {opp.gate_override_approver_id && (
          <Box sx={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 2, mt: 2, p: 1.5, borderRadius: "0.75rem", bgcolor: "red.50", border: "1px solid", borderColor: "red.200" }}>
            <Field label="Gate Override Approved By" value={opp.gate_override_approver?.display_name ?? null} />
            <Field label="Gate Override Reason"      value={opp.gate_override_reason?.reason_name ?? null} />
            {opp.gate_override_note && <Field label="Gate Override Note" value={opp.gate_override_note} />}
          </Box>
        )}
        {opp.full_payment_confirmed_at && (
          <Box sx={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 2, mt: 2, p: 1.5, borderRadius: "0.75rem", bgcolor: "emerald.50", border: "1px solid", borderColor: "emerald.200" }}>
            <Field label="Full Payment Confirmed By" value={opp.full_payment_confirmed_by_user?.display_name ?? null} />
            <Field
              label="Confirmed On"
              value={new Date(opp.full_payment_confirmed_at).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })}
            />
            {opp.full_payment_note && <Field label="Payment Note" value={opp.full_payment_note} />}
          </Box>
        )}
        <Box sx={{ mt: 2, pt: 2, borderTop: "1px solid", borderColor: "gray.50" }}>
          <Typography sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em", mb: 0.25 }}>
            Created
          </Typography>
          <Typography sx={{ typography: "caption", color: "gray.500" }}>
            {new Date(opp.created_at).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })}
          </Typography>
        </Box>
      </Box>
    </Box>
  );
}

// ---------------------------------------------------------------------------
// Next Actions tab — Close only on the current user's own rows
// (docs/Next-Action-Rules-Implementation-Plan.md, point 3). This list shows
// everyone's next actions on the Opportunity, so others' rows stay
// read-only: closing someone else's follow-up isn't offered here.
// ---------------------------------------------------------------------------
function NextActionsTab({ opportunityId, currentUserId }: { opportunityId: string; currentUserId?: string }) {
  return (
    <NextActionsPanel
      queryKeyPrefix={["opp-reminders", opportunityId]}
      fetchReminders={(includeCompleted) => listOpportunityReminders(opportunityId, includeCompleted)}
      emptyPendingMessage="No pending next actions for this opportunity."
      currentUserId={currentUserId}
      hideOpportunity
    />
  );
}

// ---------------------------------------------------------------------------
// Products tab
// ---------------------------------------------------------------------------
function ProductsTab({
  opportunityId,
  sbuId,
  accountId,
  statusCode,
  ownerId,
  onIndicativeValueChange,
}: {
  opportunityId: string;
  sbuId: string;
  accountId: string;
  statusCode: string;
  ownerId: string;
  onIndicativeValueChange: (value: string | null) => void;
}) {
  const queryClient = useQueryClient();
  const { data: items, isLoading } = useQuery({
    queryKey: ["opp-items", opportunityId],
    queryFn:  () => listOpportunityItems(opportunityId),
    staleTime: 5 * 60 * 1000,
  });
  // Margin Report plan D13: the server decides who may change a Won/Lost
  // Opportunity's products (GM/Admin only; open ones are unchanged). Keyed on
  // status and owner so a change on this screen re-asks. Hidden until
  // answered -- a failed check leaves the tab read-only; the server still
  // guards saves.
  const { data: editPermission } = useQuery({
    queryKey: ["opp-items-can-edit", opportunityId, statusCode, ownerId],
    queryFn:  () => canEditOpportunityItems(opportunityId),
  });
  const canEdit = editPermission?.can_edit ?? false;
  const isClosed = statusCode === "WON" || statusCode === "LOST";

  const [showReason, setShowReason] = useState(false);
  const [editing, setEditing]     = useState(false);
  const [editItems, setEditItems] = useState<DraftOpportunityItem[]>([]);
  const [saving, setSaving]       = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);

  const { data: products = [] } = useQuery({
    queryKey: ["products", "picker", sbuId],
    enabled:  editing,
    queryFn:  async () => {
      const d = await listProducts({ page_size: 100, sbu_id: sbuId as any } as any);
      return (d as { items?: ProductOption[] }).items ?? [];
    },
  });

  const openEdit = () => {
    setEditItems(
      (items ?? []).map((i) => ({
        id:                i.id,
        product_id:        i.product_id,
        product_name:      i.product?.name,
        product_type:      i.product?.product_type,
        description:       i.description,
        line_type:         i.line_type as "PRODUCT" | "BUYBACK",
        quantity:          i.quantity,
        unit_price_lakhs:  parseFloat(i.unit_price_lakhs),
        discount_lakhs:    parseFloat(i.discount_lakhs),
      })),
    );
    setSaveError(null);
    setEditing(true);
  };

  // Throws on failure: the open-Opportunity Save shows it in the tab, the
  // reason pop-up shows it in itself.
  const persistItems = async (reason?: string) => {
    const lines = editItems.map((i) => ({
      ...i,
      unit_price_lakhs: roundLakhs(Number(i.unit_price_lakhs)),
      discount_lakhs: roundLakhs(Number(i.discount_lakhs)),
    }));
    await replaceOpportunityItems(
      opportunityId,
      // id round-tripped for existing rows (undefined for a newly-added
      // line) so the backend can UPDATE in place instead of delete+insert
      // -- see Audit-Trail-Extension-Implementation-Plan.md.
      lines.map((i) => ({
        id: i.id,
        product_id: i.product_id, description: i.description, quantity: i.quantity,
        unit_price_lakhs: i.unit_price_lakhs, discount_lakhs: i.discount_lakhs,
        line_type: i.line_type,
      })),
      reason,
    );
    await queryClient.invalidateQueries({ queryKey: ["opp-items", opportunityId] });
    // BR-FIN-03 (dual-mode valuation): once items exist, the calculated
    // total becomes the authoritative value — same auto-sync rule already
    // implemented in QuickLeadModal.tsx's create flow.
    const total = itemsTotal(lines);
    const newValue = lines.length > 0 ? total.toFixed(2) : null;
    // On a Won/Lost Opportunity the server updates the value in the same step as
    // the products and the Note; an open one sends it separately.
    if (!isClosed) {
      await patchOpportunity(opportunityId, { indicative_value: newValue !== null ? Number(newValue) : null });
    }
    queryClient.invalidateQueries({ queryKey: ["pipeline"] });
    // Project Directory stays mounted while this page is open, so its
    // Opportunities list must be told the value changed (code review 2026-10-01).
    queryClient.invalidateQueries({ queryKey: ["opportunities", "byAccount", accountId] });
    // Plan D13a: a Won/Lost change also wrote a Note on the Activity tab.
    if (reason) {
      queryClient.invalidateQueries({ queryKey: ["activities", "opportunity", opportunityId] });
      queryClient.invalidateQueries({ queryKey: ["activities", "account", accountId] });
    }
    onIndicativeValueChange(newValue);
    setEditing(false);
  };

  // Plan D13b: did the GM/Admin change anything? Compared line by line on
  // what is saved (a line with no id is new; a missing one was removed). As on
  // the server, a product removed and added again is the same line (D13g).
  const itemsChanged = () => {
    const before = items ?? [];
    if (before.length !== editItems.length) return true;
    const keptIds = new Set(editItems.map((d) => d.id));
    const matched = new Set<string>();
    return editItems.some((d) => {
      const o = d.id
        ? before.find((b) => b.id === d.id)
        : before.find((b) => !keptIds.has(b.id) && !matched.has(b.id)
            && !!d.product_id && b.product_id === d.product_id && b.line_type === d.line_type);
      if (!o) return true;
      matched.add(o.id);
      return o.product_id !== d.product_id
        || (o.description ?? "") !== (d.description ?? "")
        || o.quantity !== d.quantity
        || o.line_type !== d.line_type
        || parseFloat(o.unit_price_lakhs) !== roundLakhs(Number(d.unit_price_lakhs))
        || parseFloat(o.discount_lakhs) !== roundLakhs(Number(d.discount_lakhs));
    });
  };

  const saveItems = async () => {
    setSaveError(null);
    if (isClosed) {
      // Plan D13b/D13c: nothing changed saves nothing and asks nothing;
      // something changed asks "Why this change?" first.
      if (!itemsChanged()) { setEditing(false); return; }
      setShowReason(true);
      return;
    }
    setSaving(true);
    try {
      await persistItems();
    } catch (e: any) {
      setSaveError(e.message || "Failed to save products");
    } finally {
      setSaving(false);
    }
  };

  if (isLoading) return <LoadingPlaceholder />;

  if (editing) {
    return (
      <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5 }}>
        <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <Typography component="h4" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em" }}>
            Products
          </Typography>
          <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
            <Button
              onClick={() => setEditing(false)}
              disableRipple
              sx={{ typography: "caption", px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "gray.600", bgcolor: "gray.100", "&:hover": { bgcolor: "gray.200" } }}
            >
              Cancel
            </Button>
            <Button
              onClick={saveItems}
              disabled={saving}
              variant="contained"
              disableRipple
              sx={{ typography: "caption", px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em" }}
            >
              {saving ? "Saving…" : "Save"}
            </Button>
          </Box>
        </Box>

        {saveError && <Alert severity="error" sx={{ typography: "caption",  }}>{saveError}</Alert>}

        <OpportunityItemsList
          items={editItems}
          variant="editable"
          emptyMessage="No products — add one below"
          onRemove={(i) => setEditItems(editItems.filter((_, j) => j !== i))}
          onUpdateField={(i, field, value) => setEditItems(editItems.map((it, j) => j === i ? { ...it, [field]: value } : it))}
        />

        <OpportunityItemAddRow products={products} onAdd={(item) => setEditItems([...editItems, item])} />

        {/* Plan D13c: a GM/Admin's change to a Won/Lost Opportunity's products. */}
        <CloseReminderModal
          isOpen={showReason}
          onClose={() => setShowReason(false)}
          reminder={null}
          productChange={{ onSave: (reason) => persistItems(reason) }}
        />
      </Box>
    );
  }

  // View mode
  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
      <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", mb: 0.5 }}>
        <Typography component="h4" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em" }}>
          Products ({items?.length ?? 0})
        </Typography>
        {canEdit && (
          <Button
            onClick={openEdit}
            disableRipple
            sx={{ typography: "caption", px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "primary.main", bgcolor: "blue.50", "&:hover": { bgcolor: "blue.100" } }}
          >
            {items?.length ? "Edit" : "+ Add"}
          </Button>
        )}
      </Box>
      {!items?.length ? (
        <EmptyPlaceholder message="No products added to this opportunity." />
      ) : (
        <>
          {items.map((item) => (
            <Box key={item.id} sx={{ bgcolor: item.line_type === "BUYBACK" ? "red.50" : "background.default", borderRadius: "1rem", p: 1.5, display: "flex", flexDirection: "column", gap: 0.25 }}>
              <Box sx={{ display: "flex", alignItems: "center", gap: 0.75 }}>
                <Typography sx={{ typography: "caption", fontWeight: 700, color: "gray.800", whiteSpace: "pre-wrap" }}>{item.description || item.product?.name}</Typography>
                {item.product?.product_type === "REFURBISHED" && <Chip label="Refurbished" size="small" color="warning" />}
                {item.line_type === "BUYBACK" && <Chip label="Buyback" size="small" color="error" />}
              </Box>
              <Box sx={{ typography: "tiny", display: "flex", alignItems: "center", gap: 1.5, color: "gray.500" }}>
                <Box component="span">Qty: {item.quantity}</Box>
                <Box component="span">₹{parseFloat(item.unit_price_lakhs).toFixed(2)}L each</Box>
                {parseFloat(item.discount_lakhs) > 0 && (
                  <Box component="span" sx={{ color: "red.500" }}>−₹{parseFloat(item.discount_lakhs).toFixed(2)}L disc</Box>
                )}
              </Box>
              <Typography sx={{ typography: "tiny", fontWeight: 900, color: item.line_type === "BUYBACK" ? "red.600" : "emerald.600" }}>
                {item.line_type === "BUYBACK" ? "−" : ""}₹{parseFloat(item.extended_value_lakhs).toFixed(2)}L
              </Typography>
            </Box>
          ))}
          <Typography sx={{ typography: "caption", textAlign: "right", fontWeight: 900, color: "gray.700", pt: 1, borderTop: "1px solid", borderColor: "gray.100" }}>
            Total: ₹{items.reduce((s, i) => s + (i.line_type === "BUYBACK" ? -1 : 1) * parseFloat(i.extended_value_lakhs), 0).toFixed(2)}L
          </Typography>
        </>
      )}
    </Box>
  );
}

// ---------------------------------------------------------------------------
// Splits tab
// ---------------------------------------------------------------------------
function SplitsTab({ opportunityId, statusCode, ownerId }: { opportunityId: string; statusCode: string; ownerId: string }) {
  const queryClient = useQueryClient();
  const { data: splits, isLoading } = useQuery({
    queryKey: ["opp-splits", opportunityId],
    queryFn:  () => listOpportunitySplits(opportunityId),
    staleTime: 5 * 60 * 1000,
  });
  // BR-FIN-08: the server decides who may change a split (owner, their
  // managers, GM/Admin; Won = GM only; Lost = nobody). Keyed on status and
  // owner so a Won/Lost change or a reassignment on this screen re-asks.
  // Hidden until answered -- a failed check just leaves the split read-only;
  // the server still guards saves.
  const { data: editPermission } = useQuery({
    queryKey: ["opp-splits-can-edit", opportunityId, statusCode, ownerId],
    queryFn:  () => canEditOpportunitySplits(opportunityId),
  });
  const canEdit = editPermission?.can_edit ?? false;

  const [editing, setEditing]       = useState(false);
  const [editSplits, setEditSplits] = useState<any[]>([]);
  const [addUserId, setAddUserId]   = useState("");
  const [addPct, setAddPct]         = useState("");
  const [saving, setSaving]         = useState(false);
  const [saveError, setSaveError]   = useState<string | null>(null);

  const { data: users = [] } = useQuery({
    queryKey: ["users", "reps", "sbu"],
    enabled:  editing,
    queryFn:  async () => {
      const d = await listRepUsers("sbu");
      return Array.isArray(d) ? (d as UserOption[]) : [];
    },
  });

  const openEdit = () => {
    setEditSplits(
      (splits ?? []).map((s) => ({
        user_id:          s.user_id,
        display_name:     s.user.display_name,
        split_percentage: parseFloat(s.split_percentage),
      })),
    );
    setSaveError(null);
    setEditing(true);
  };

  const addSplit = () => {
    if (!addUserId || !addPct) return;
    if (editSplits.find((s) => s.user_id === addUserId)) return;
    const user = users.find((u) => u.id === addUserId);
    setEditSplits([...editSplits, { user_id: addUserId, display_name: user?.display_name || "", split_percentage: Number(addPct) }]);
    setAddUserId(""); setAddPct("");
  };

  const saveSplits = async () => {
    const total = sumAllocation(editSplits.map((sp) => sp.split_percentage));
    if (editSplits.length > 0 && !isAllocationBalanced(total, 100, 2)) {
      setSaveError(`Splits must total 100% (currently ${total.toFixed(1)}%)`);
      return;
    }
    setSaving(true); setSaveError(null);
    try {
      await replaceOpportunitySplits(
        opportunityId,
        editSplits.map((s) => ({ user_id: s.user_id, split_percentage: s.split_percentage })),
      );
      await queryClient.invalidateQueries({ queryKey: ["opp-splits", opportunityId] });
      setEditing(false);
    } catch (e: any) {
      setSaveError(e.message || "Failed to save splits");
    } finally {
      setSaving(false);
    }
  };

  if (isLoading) return <LoadingPlaceholder />;

  if (editing) {
    const total = sumAllocation(editSplits.map((sp) => sp.split_percentage));
    return (
      <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5 }}>
        <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
            <Typography component="h4" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em" }}>
              Splits
            </Typography>
            <Box component="span" sx={{ typography: "tiny", fontWeight: 900, color: isAllocationBalanced(total, 100, 2) ? "emerald.600" : "amber.500" }}>
              {total.toFixed(0)}%
            </Box>
          </Box>
          <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
            <Button
              onClick={() => { setEditing(false); setSaveError(null); }}
              disableRipple
              sx={{ typography: "caption", px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "gray.600", bgcolor: "gray.100", "&:hover": { bgcolor: "gray.200" } }}
            >
              Cancel
            </Button>
            <Button
              onClick={saveSplits}
              disabled={saving}
              variant="contained"
              disableRipple
              sx={{ typography: "caption", px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em" }}
            >
              {saving ? "Saving…" : "Save"}
            </Button>
          </Box>
        </Box>

        {saveError && <Alert severity="error" sx={{ typography: "caption",  }}>{saveError}</Alert>}

        {editSplits.map((s, i) => (
          <Box key={s.user_id} sx={{ display: "flex", alignItems: "center", gap: 1.5, bgcolor: "background.paper", px: 1.5, py: 1.25, borderRadius: "1rem", border: "1px solid", borderColor: "gray.100" }}>
            <Typography sx={{ typography: "caption", flex: 1, fontWeight: 700, color: "gray.800" }}>{s.display_name}</Typography>
            <TextField
              type="number"
              size="small"
              value={s.split_percentage}
              onChange={(e) => setEditSplits(editSplits.map((sp, j) => j === i ? { ...sp, split_percentage: Number(e.target.value) } : sp))}
              slotProps={{ htmlInput: { min: 0, max: 100, step: "any", style: { textAlign: "right" } } }}
              sx={{ width: "4rem", "& input": { typography: "caption", color: "primary.main", fontWeight: 900  } }}
            />
            <Typography sx={{ typography: "caption", color: "gray.400" }}>%</Typography>
            <IconButton size="small" onClick={() => setEditSplits(editSplits.filter((_, j) => j !== i))} sx={{ color: "red.400", "&:hover": { color: "red.600" } }}>
              <Box component="span" sx={{ typography: "lead", fontWeight: 900, lineHeight: 1 }}>×</Box>
            </IconButton>
          </Box>
        ))}

        {/* Add contributor row */}
        <Box sx={{ bgcolor: "background.paper", p: 1.5, borderRadius: "1rem", border: "1px solid", borderColor: "gray.100", display: "flex", flexDirection: "column", gap: 1 }}>
          <Typography sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em" }}>
            Add Contributor
          </Typography>
          <TextField
            select
            value={addUserId}
            onChange={(e) => setAddUserId(e.target.value)}
            fullWidth
            size="small"
            slotProps={{ select: { displayEmpty: true } }}
          >
            <MenuItem value="">Select user</MenuItem>
            {users.filter((u) => !editSplits.find((s) => s.user_id === u.id)).map((u) => (
              <MenuItem key={u.id} value={u.id}>{u.display_name}</MenuItem>
            ))}
          </TextField>
          <TextField
            label="Split %"
            type="number"
            size="small"
            value={addPct}
            onChange={(e) => setAddPct(e.target.value)}
            placeholder="e.g. 50"
            fullWidth
            slotProps={{ htmlInput: { min: 0, max: 100, step: "any" }, inputLabel: { shrink: true } }}
          />
          <Button
            onClick={addSplit}
            disabled={!addUserId || !addPct}
            fullWidth
            disableRipple
            sx={{ typography: "caption",
              py: 1, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em",
              color: "primary.main", bgcolor: "blue.50", "&:hover": { bgcolor: "blue.100" },
              "&.Mui-disabled": { opacity: 0.4, color: "primary.main", bgcolor: "blue.50" },
            }}
          >
            + Add Contributor
          </Button>
        </Box>
      </Box>
    );
  }

  // View mode
  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
      <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", mb: 0.5 }}>
        <Typography component="h4" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em" }}>
          Splits ({splits?.length ?? 0})
        </Typography>
        {canEdit && (
          <Button
            onClick={openEdit}
            disableRipple
            sx={{ typography: "caption", px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "primary.main", bgcolor: "blue.50", "&:hover": { bgcolor: "blue.100" } }}
          >
            {splits?.length ? "Edit" : "+ Add"}
          </Button>
        )}
      </Box>
      {!splits?.length ? (
        <EmptyPlaceholder message="No contributor splits defined." />
      ) : (
        splits.map((s) => (
          <Box key={s.user_id} sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", bgcolor: "background.default", borderRadius: "1rem", px: 1.5, py: 1.25 }}>
            <Typography sx={{ typography: "caption", fontWeight: 700, color: "gray.800" }}>{s.user.display_name}</Typography>
            <Typography sx={{ typography: "caption", fontWeight: 900, color: "primary.main" }}>{parseFloat(s.split_percentage).toFixed(0)}%</Typography>
          </Box>
        ))
      )}
    </Box>
  );
}

// ---------------------------------------------------------------------------
// Stakeholders tab
// ---------------------------------------------------------------------------
function StakeholdersTab({ opportunityId, accountId }: { opportunityId: string; accountId: string }) {
  const queryClient = useQueryClient();
  const { data: links, isLoading } = useQuery({
    queryKey: ["opp-stakeholders", opportunityId],
    queryFn:  () => listOpportunityStakeholders(opportunityId),
    staleTime: 5 * 60 * 1000,
  });

  const [showAdd, setShowAdd]                         = useState(false);
  const [addStakeholderId, setAddStakeholderId]       = useState("");
  const [addInfluence, setAddInfluence]               = useState("");
  const [addRole, setAddRole]                         = useState("");
  const [addNotes, setAddNotes]                       = useState("");
  const [linking, setLinking]                         = useState(false);
  const [linkError, setLinkError]                     = useState<string | null>(null);

  const [editingId, setEditingId]                     = useState<string | null>(null);
  const [editInfluence, setEditInfluence]             = useState("");
  const [editRole, setEditRole]                       = useState("");
  const [editNotes, setEditNotes]                     = useState("");
  const [editSaving, setEditSaving]                   = useState(false);
  const [editError, setEditError]                     = useState<string | null>(null);

  const { data: accountStakeholders = [] } = useQuery({
    queryKey: ["stakeholders", "byAccount", accountId],
    enabled:  showAdd,
    queryFn:  async () => {
      const d = await listStakeholders(accountId as any);
      return Array.isArray(d) ? (d as StakeholderOption[]) : [];
    },
  });

  const openAdd = () => {
    setAddStakeholderId(""); setAddInfluence(""); setAddRole(""); setAddNotes("");
    setLinkError(null);
    setShowAdd(true);
  };

  const handleLink = async () => {
    if (!addStakeholderId) { setLinkError("Select a stakeholder"); return; }
    setLinking(true); setLinkError(null);
    try {
      await addOpportunityStakeholder(opportunityId, {
        stakeholder_id: addStakeholderId,
        influence_level: addInfluence || null,
        decision_role:   addRole.trim() || null,
        notes:           addNotes.trim() || null,
      });
      await queryClient.invalidateQueries({ queryKey: ["opp-stakeholders", opportunityId] });
      setShowAdd(false);
    } catch (e: any) {
      setLinkError(e.message || "Failed to link stakeholder");
    } finally {
      setLinking(false);
    }
  };

  const handleUnlink = async (stakeholderId: string) => {
    setLinkError(null);
    try {
      await removeOpportunityStakeholder(opportunityId, stakeholderId);
      await queryClient.invalidateQueries({ queryKey: ["opp-stakeholders", opportunityId] });
    } catch (e: any) {
      setLinkError(e.message || "Failed to remove stakeholder");
    }
  };

  const openEditLink = (lnk: { stakeholder_id: string; influence_level: string | null; decision_role: string | null; notes: string | null }) => {
    setEditingId(lnk.stakeholder_id);
    setEditInfluence(lnk.influence_level ?? "");
    setEditRole(lnk.decision_role ?? "");
    setEditNotes(lnk.notes ?? "");
    setEditError(null);
  };

  const handleUpdateLink = async () => {
    if (!editingId) return;
    setEditSaving(true); setEditError(null);
    try {
      await updateOpportunityStakeholder(opportunityId, editingId, {
        influence_level: editInfluence || null,
        decision_role:   editRole.trim() || null,
        notes:           editNotes.trim() || null,
      });
      await queryClient.invalidateQueries({ queryKey: ["opp-stakeholders", opportunityId] });
      setEditingId(null);
    } catch (e: any) {
      setEditError(e.message || "Failed to update stakeholder");
    } finally {
      setEditSaving(false);
    }
  };

  if (isLoading) return <LoadingPlaceholder />;

  const linkedIds  = new Set((links ?? []).map((l) => l.stakeholder_id));
  const available  = accountStakeholders.filter((s) => !linkedIds.has(s.id));

  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5 }}>
      <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", mb: 0.5 }}>
        <Typography component="h4" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em" }}>
          Stakeholders ({(links ?? []).length})
        </Typography>
        <Button
          onClick={openAdd}
          disableRipple
          sx={{ typography: "caption", px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "violet.600", bgcolor: "violet.50", "&:hover": { bgcolor: "violet.100" } }}
        >
          + Link
        </Button>
      </Box>

      {!links?.length && !showAdd && <EmptyPlaceholder message="No stakeholders linked to this opportunity." />}

      {links?.map((lnk) => (
        <Box key={lnk.stakeholder_id} sx={{ bgcolor: "background.paper", borderRadius: "1rem", px: 1.5, py: 1.25, border: "1px solid", borderColor: "gray.100" }}>
          {editingId === lnk.stakeholder_id ? (
            <Box sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
              <Typography sx={{ typography: "caption", fontWeight: 700, color: "gray.800" }}>{lnk.stakeholder.name}</Typography>
              {editError && <Alert severity="error" sx={{ typography: "caption",  }}>{editError}</Alert>}
              <TextField
                select
                label="Influence Level"
                value={editInfluence}
                onChange={(e) => setEditInfluence(e.target.value)}
                fullWidth
                size="small"
                slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
              >
                <MenuItem value="">None</MenuItem>
                <MenuItem value="HIGH">High</MenuItem>
                <MenuItem value="MEDIUM">Medium</MenuItem>
                <MenuItem value="LOW">Low</MenuItem>
              </TextField>
              <TextField
                label="Decision Role"
                value={editRole}
                onChange={(e) => setEditRole(e.target.value)}
                placeholder="e.g. Approver"
                fullWidth
                size="small"
                slotProps={{ inputLabel: { shrink: true } }}
              />
              <TextField
                label="Notes"
                value={editNotes}
                onChange={(e) => setEditNotes(e.target.value)}
                placeholder="Optional"
                fullWidth
                size="small"
                slotProps={{ inputLabel: { shrink: true } }}
              />
              <Box sx={{ display: "flex", gap: 1, pt: 0.5 }}>
                <Button
                  onClick={() => setEditingId(null)}
                  fullWidth
                  disableRipple
                  sx={{ typography: "caption", py: 1, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "gray.600", bgcolor: "gray.100", "&:hover": { bgcolor: "gray.200" } }}
                >
                  Cancel
                </Button>
                <Button
                  onClick={handleUpdateLink}
                  disabled={editSaving}
                  variant="contained"
                  fullWidth
                  disableRipple
                  sx={{ typography: "caption", py: 1, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em" }}
                >
                  {editSaving ? "Saving…" : "Save"}
                </Button>
              </Box>
            </Box>
          ) : (
            <Box sx={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", gap: 1 }}>
              <Box sx={{ minWidth: 0 }}>
                <Typography sx={{ typography: "caption", fontWeight: 700, color: "gray.800" }}>{lnk.stakeholder.name}</Typography>
                <Box sx={{ typography: "tiny", display: "flex", alignItems: "center", gap: 1, mt: 0.25, color: "gray.500" }}>
                  {lnk.influence_level && (
                    <Box
                      component="span"
                      sx={{
                        fontWeight: 900, textTransform: "uppercase",
                        color: lnk.influence_level === "HIGH" ? "red.500" : lnk.influence_level === "MEDIUM" ? "amber.500" : "gray.400",
                      }}
                    >
                      {lnk.influence_level}
                    </Box>
                  )}
                  {lnk.decision_role && <Box component="span">{lnk.decision_role}</Box>}
                </Box>
                {lnk.notes && <Typography sx={{ typography: "tiny", color: "gray.400", fontStyle: "italic", mt: 0.25 }}>{lnk.notes}</Typography>}
              </Box>
              <Box sx={{ display: "flex", alignItems: "center", gap: 0.5, flexShrink: 0 }}>
                <Button
                  onClick={() => openEditLink(lnk)}
                  disableRipple
                  sx={{ typography: "caption", px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "primary.main", bgcolor: "blue.50", "&:hover": { bgcolor: "blue.100" } }}
                >
                  Edit
                </Button>
                <IconButton
                  size="small"
                  onClick={() => handleUnlink(lnk.stakeholder_id)}
                  sx={{ color: "red.400", "&:hover": { color: "red.600" } }}
                >
                  <Box component="span" sx={{ typography: "lead", fontWeight: 900, lineHeight: 1 }}>×</Box>
                </IconButton>
              </Box>
            </Box>
          )}
        </Box>
      ))}

      {showAdd && (
        <Box sx={{ bgcolor: "background.paper", p: 1.5, borderRadius: "1rem", border: "1px solid", borderColor: "gray.100", display: "flex", flexDirection: "column", gap: 1 }}>
          <Typography sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em" }}>
            Link Stakeholder
          </Typography>
          {linkError && <Alert severity="error" sx={{ typography: "caption",  }}>{linkError}</Alert>}
          <TextField
            select
            value={addStakeholderId}
            onChange={(e) => setAddStakeholderId(e.target.value)}
            fullWidth
            size="small"
            slotProps={{ select: { displayEmpty: true } }}
          >
            <MenuItem value="">Select stakeholder</MenuItem>
            {available.map((s) => (
              <MenuItem key={s.id} value={s.id}>{s.name}{s.designation ? ` — ${s.designation}` : ""}</MenuItem>
            ))}
          </TextField>
          <TextField
            select
            label="Influence Level"
            value={addInfluence}
            onChange={(e) => setAddInfluence(e.target.value)}
            fullWidth
            size="small"
            slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
          >
            <MenuItem value="">None</MenuItem>
            <MenuItem value="HIGH">High</MenuItem>
            <MenuItem value="MEDIUM">Medium</MenuItem>
            <MenuItem value="LOW">Low</MenuItem>
          </TextField>
          <TextField
            label="Decision Role"
            value={addRole}
            onChange={(e) => setAddRole(e.target.value)}
            placeholder="e.g. Approver"
            fullWidth
            size="small"
            slotProps={{ inputLabel: { shrink: true } }}
          />
          <TextField
            label="Notes"
            value={addNotes}
            onChange={(e) => setAddNotes(e.target.value)}
            placeholder="Optional"
            fullWidth
            size="small"
            slotProps={{ inputLabel: { shrink: true } }}
          />
          <Box sx={{ display: "flex", gap: 1, pt: 0.5 }}>
            <Button
              onClick={() => { setShowAdd(false); setLinkError(null); }}
              fullWidth
              disableRipple
              sx={{ typography: "caption", py: 1, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "gray.600", bgcolor: "gray.100", "&:hover": { bgcolor: "gray.200" } }}
            >
              Cancel
            </Button>
            <Button
              onClick={handleLink}
              disabled={!addStakeholderId || linking}
              fullWidth
              disableRipple
              sx={{ typography: "caption",
                py: 1, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em",
                color: "violet.600", bgcolor: "violet.50", "&:hover": { bgcolor: "violet.100" },
                "&.Mui-disabled": { opacity: 0.4, color: "violet.600", bgcolor: "violet.50" },
              }}
            >
              {linking ? "Linking…" : "Link"}
            </Button>
          </Box>
        </Box>
      )}
    </Box>
  );
}

// ---------------------------------------------------------------------------
// Documents tab (BR-ACT-08 -- real upload to a private Supabase Storage
// bucket; distinct from Product Catalog's URL-only collateral links)
// ---------------------------------------------------------------------------
const DOCUMENT_ALLOWED_TYPES = ["image/png", "image/jpeg", "application/pdf"];
const DOCUMENT_ALLOWED_ACCEPT = DOCUMENT_ALLOWED_TYPES.join(",");
const DOCUMENT_MAX_SIZE_BYTES = 4 * 1024 * 1024;

// Not yet in the generated OpenAPI types until the backend's regenerated --
// mirrors DocumentDownloadUrl's shape from document/schemas.py. Same stopgap
// convention as the interfaces near the top of this file.
interface DocumentDownloadUrlResponse {
  url: string;
  expires_at: string;
}

function documentIcon(fileType: string): string {
  if (fileType === "application/pdf") return "📄";
  if (fileType.startsWith("image/")) return "🖼️";
  return "📎";
}

function DocumentsTab({ opportunityId }: { opportunityId: string }) {
  const queryClient = useQueryClient();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [previewDoc, setPreviewDoc] = useState<{ url: string; fileName: string; fileType: string } | null>(null);
  // The file the user clicked × on; the "Are you sure?" pop-up is open while set.
  const [docToDelete, setDocToDelete] = useState<DocumentResponse | null>(null);

  const { data: documents = [], isLoading } = useQuery({
    queryKey: ["opp-documents", opportunityId],
    queryFn: () => listOpportunityDocuments(opportunityId) as Promise<DocumentResponse[]>,
  });

  const uploadMutation = useMutation({
    mutationFn: (file: File) => uploadOpportunityDocument(opportunityId, file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["opp-documents", opportunityId] });
      setUploadError(null);
    },
    onError: (err: any) => setUploadError(err.message || "Failed to upload document"),
  });

  const deleteMutation = useMutation({
    mutationFn: (documentId: string) => deleteDocument(documentId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["opp-documents", opportunityId] }),
    onSettled: () => setDocToDelete(null),
  });

  // Opens an in-app preview modal (iframe/img on the signed URL) rather than
  // window.open()-ing a new tab -- a new-tab navigation to a signed URL was
  // triggering a browser download prompt instead of rendering inline for
  // Basheer (2026-08-11), regardless of Supabase not setting
  // Content-Disposition: attachment on the response.
  const previewMutation = useMutation({
    mutationFn: (doc: DocumentResponse) =>
      (getDocumentDownloadUrl(doc.id) as Promise<DocumentDownloadUrlResponse>).then((data) => ({
        url: data.url,
        fileName: doc.file_name,
        fileType: doc.file_type,
      })),
    onSuccess: (data) => setPreviewDoc(data),
  });

  function handleFileSelected(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    e.target.value = ""; // allow re-selecting the same file after an error
    if (!file) return;
    if (!DOCUMENT_ALLOWED_TYPES.includes(file.type)) {
      setUploadError("Only PNG, JPEG, or PDF files are allowed.");
      return;
    }
    if (file.size > DOCUMENT_MAX_SIZE_BYTES) {
      setUploadError("File exceeds the 4MB size limit.");
      return;
    }
    setUploadError(null);
    uploadMutation.mutate(file);
  }

  if (isLoading) return <LoadingPlaceholder />;

  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
      <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", mb: 0.5 }}>
        <Typography component="h4" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em" }}>
          Documents ({documents.length})
        </Typography>
        <Button
          onClick={() => fileInputRef.current?.click()}
          disabled={uploadMutation.isPending}
          disableRipple
          sx={{ typography: "caption", px: 1.5, py: 0.75, borderRadius: "0.75rem", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "primary.main", bgcolor: "blue.50", "&:hover": { bgcolor: "blue.100" } }}
        >
          {uploadMutation.isPending ? "Uploading…" : "+ Add"}
        </Button>
        <Box
          component="input"
          type="file"
          ref={fileInputRef}
          accept={DOCUMENT_ALLOWED_ACCEPT}
          capture="environment"
          onChange={handleFileSelected}
          sx={{ display: "none" }}
        />
      </Box>

      {uploadError && <Alert severity="error" sx={{ typography: "caption",  }}>{uploadError}</Alert>}

      {!documents.length ? (
        <EmptyPlaceholder message="No documents uploaded yet." />
      ) : (
        documents.map((doc) => (
          <Box key={doc.id} sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 1.5, bgcolor: "background.default", borderRadius: "1rem", px: 1.5, py: 1.25 }}>
            <Box sx={{ display: "flex", alignItems: "center", gap: 1.25, minWidth: 0, flex: 1 }}>
              <span>{documentIcon(doc.file_type)}</span>
              <Typography sx={{ typography: "caption", fontWeight: 700, color: "gray.800", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                {doc.file_name}
              </Typography>
            </Box>
            <Box sx={{ display: "flex", alignItems: "center", gap: 0.5, flexShrink: 0 }}>
              <IconButton
                size="small"
                onClick={() => previewMutation.mutate(doc)}
                disabled={previewMutation.isPending && previewMutation.variables?.id === doc.id}
                aria-label="View"
                sx={{ color: "primary.main" }}
              >
                <VisibilityIcon fontSize="small" />
              </IconButton>
              <IconButton
                size="small"
                onClick={() => setDocToDelete(doc)}
                disabled={deleteMutation.isPending && deleteMutation.variables === doc.id}
                aria-label="Delete"
                sx={{ color: "red.400", "&:hover": { color: "red.600" } }}
              >
                <Box component="span" sx={{ typography: "lead", fontWeight: 900, lineHeight: 1 }}>×</Box>
              </IconButton>
            </Box>
          </Box>
        ))
      )}

      <DocumentPreviewModal doc={previewDoc} onClose={() => setPreviewDoc(null)} />

      <ConfirmDialog
        open={docToDelete !== null}
        title="Delete this file?"
        message="This can't be undone."
        busy={deleteMutation.isPending}
        onConfirm={() => { if (docToDelete) deleteMutation.mutate(docToDelete.id); }}
        onCancel={() => setDocToDelete(null)}
      />
    </Box>
  );
}

function DocumentPreviewModal({
  doc,
  onClose,
}: {
  doc: { url: string; fileName: string; fileType: string } | null;
  onClose: () => void;
}) {
  return (
    <Dialog open={doc !== null} onClose={onClose} fullWidth maxWidth="md">
      <DialogTitle component="h3" sx={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
        {doc?.fileName}
      </DialogTitle>
      <DialogContent sx={{ display: "flex", alignItems: "center", justifyContent: "center", bgcolor: "gray.100", p: 0 }}>
        {doc && doc.fileType === "application/pdf" ? (
          <Box component="iframe" src={doc.url} title={doc.fileName} sx={{ width: "100%", height: "70vh", border: "none" }} />
        ) : doc ? (
          <Box component="img" src={doc.url} alt={doc.fileName} sx={{ maxWidth: "100%", maxHeight: "70vh", objectFit: "contain" }} />
        ) : null}
      </DialogContent>
      <DialogActions>
        {doc && (
          <Button component="a" href={doc.url} download={doc.fileName} target="_blank" rel="noopener noreferrer">
            Download
          </Button>
        )}
        <Button onClick={onClose} color="inherit">Close</Button>
      </DialogActions>
    </Dialog>
  );
}

// ---------------------------------------------------------------------------
// Screen
// ---------------------------------------------------------------------------
export default function OpportunityDetailScreen({ opportunityId, initialOpportunity, onBack, onOpportunityUpdate, initialTab, highlightActivityId }: Props) {
  const { userProfile }                           = useAuth();
  const queryClient                               = useQueryClient();

  const { data: opp } = useQuery({
    queryKey: ["opportunity", opportunityId],
    queryFn: () => getOpportunity(opportunityId),
    initialData: initialOpportunity ?? undefined,
    // initialOpportunity is often just an {id, name} reference (Reminder
    // click-through), missing stage/status/owner/account/sbu. Without this,
    // React Query treats that seed as freshly-fetched "now" and, under
    // main.tsx's global 30s staleTime, never kicks off the correcting
    // background fetch — same reasoning as Customer360Screen's account query.
    initialDataUpdatedAt: initialOpportunity ? 0 : undefined,
  });

  useEffect(() => {
    if (opp) onOpportunityUpdate?.(opp);
  }, [opp]); // eslint-disable-line react-hooks/exhaustive-deps

  const [activeTab, setActiveTab]                 = useState<TabId>(initialTab ?? "overview");
  const [showLogActivity, setShowLogActivity]     = useState(false);
  const chipBarRef = useRef<HTMLDivElement>(null);

  // Landing directly on a non-Overview tab (e.g. via the Customer 360
  // stakeholder bridge list) sets activeTab through the useState initializer
  // above, which skips handleTabChange's scroll-into-view — so on a narrow/
  // mobile viewport the highlighted chip can sit off-screen in the
  // horizontally-scrolling tab bar. The bridge list only hands over a bare
  // {id, name} stub as initialOpportunity, so `opp` is already truthy (via
  // useQuery's initialData) on the very first render, well before the real
  // fetch resolves stage/status/owner/account/sbu — matching the early-return
  // loading gate's condition here (not just `!opp`) is required, otherwise
  // this effect fires on that stub while the chip bar is still behind
  // <LoadingPlaceholder /> (chipBarRef null), burns its one-shot guard, and
  // never gets to retry once the chip bar actually mounts.
  const hasAppliedInitialTabScrollRef = useRef(false);
  useEffect(() => {
    if (!initialTab || !opp || !opp.stage || !opp.status || !opp.owner || !opp.account || !opp.sbu || hasAppliedInitialTabScrollRef.current) return;
    hasAppliedInitialTabScrollRef.current = true;
    const timer = setTimeout(() => {
      const container = chipBarRef.current;
      if (container) {
        const chip = container.querySelector(`[data-tab="${initialTab}"]`) as HTMLElement | null;
        if (chip) {
          const scrollLeft = chip.offsetLeft - container.offsetWidth / 2 + chip.offsetWidth / 2;
          container.scrollTo({ left: scrollLeft });
        }
      }
    }, 50);
    return () => clearTimeout(timer);
  }, [initialTab, opp]);

  // Overview edit state
  const [showEditOpp, setShowEditOpp]             = useState(false);
  // BR-OP-22 / plan D14: the "Why this change?" pop-up, open while it holds
  // the changer's own open next actions on this Opportunity (fetched fresh
  // on Save). Its note rides in changeNoteRef while the edit save re-runs.
  const [changeNoteReminders, setChangeNoteReminders] = useState<ReminderResponse[] | null>(null);
  const changeNoteRef = useRef<StageChangeNote | null>(null);
  // What the pop-up held on its last Save press; given back if that save
  // failed. Cleared when the Edit form closes or opens afresh.
  const [changeNoteDraft, setChangeNoteDraft] = useState<StageChangeDraft | null>(null);
  const closeEdit = () => {
    setChangeNoteDraft(null);
    setShowEditOpp(false);
  };
  const [editName, setEditName]                   = useState("");
  // The only place an Opportunity's project is changed ("" = No project) -- Customer
  // 360 and Project Directory open this page instead of their own edit forms
  // (hotfix 2026-10-01).
  const [editProjectId, setEditProjectId]         = useState("");
  const [editStageId, setEditStageId]             = useState("");
  const [editStatusId, setEditStatusId]           = useState("");
  const [editOwnerId, setEditOwnerId]             = useState("");
  const [editWinProb, setEditWinProb]             = useState("");
  const [editValue, setEditValue]                 = useState("");
  const [editClosureDate, setEditClosureDate]     = useState("");
  const [editDemoStart, setEditDemoStart]         = useState("");
  const [editDemoEnd, setEditDemoEnd]             = useState("");
  const [editLeadSourceId, setEditLeadSourceId]   = useState("");
  const [editPoNumber, setEditPoNumber]           = useState("");
  const [editPoDate, setEditPoDate]               = useState("");
  // Status-gated fields (BR-OP-02/03/05) — same pattern as Customer360Screen.tsx.
  // Hold/Loss fields are only sent when the effective status is ON_HOLD/LOST (see
  // handleUpdateOpp), so editing an opportunity without touching its status never
  // overwrites a previously-set hold/loss reason with an unrelated blank field.
  const [editHoldReasonId, setEditHoldReasonId]   = useState("");
  const [editReactivationDate, setEditReactivationDate] = useState("");
  const [editLossReasonId, setEditLossReasonId]   = useState("");
  const [editCompetitorName, setEditCompetitorName] = useState("");
  const [editCompetitorProduct, setEditCompetitorProduct] = useState("");
  // BR-FIN-07: referral credit, only relevant when Lead Source = Referral.
  const [editIsExternalReferrer, setEditIsExternalReferrer] = useState(false);
  const [editReferredByUserId, setEditReferredByUserId]     = useState("");
  const [editReferredByNote, setEditReferredByNote]         = useState("");
  // BR-OP-14: gate override. gateOverrideChecked is the sole trigger -- an
  // explicit rep action, not inferred from Stage + a blank date (2026-08-26
  // correction; see Manager-Attested-Gate-Override-Implementation-Plan.md).
  const [gateOverrideChecked, setGateOverrideChecked] = useState(false);
  const [editGateOverrideApproverId, setEditGateOverrideApproverId] = useState("");
  const [editGateOverrideReasonId, setEditGateOverrideReasonId]     = useState("");
  const [editGateOverrideNote, setEditGateOverrideNote]             = useState("");
  // BR-OP-17: the "full payment received" tick and optional note, sent only
  // with the move to Won.
  const [editConfirmFullPayment, setEditConfirmFullPayment]         = useState(false);
  const [editFullPaymentNote, setEditFullPaymentNote]               = useState("");
  // BR-OP-15: manual High Priority flag, only meaningful at/below Demo stage --
  // past Demo, the deal is already automatically High Priority (see editStageOrder below).
  const [editHighPriorityManual, setEditHighPriorityManual]         = useState(false);

  const handleTabChange = useCallback((tabId: TabId) => {
    setActiveTab(tabId);
    setTimeout(() => {
      const container = chipBarRef.current;
      if (container) {
        const chip = container.querySelector(`[data-tab="${tabId}"]`) as HTMLElement | null;
        if (chip) {
          const scrollLeft = chip.offsetLeft - container.offsetWidth / 2 + chip.offsetWidth / 2;
          container.scrollTo({ left: scrollLeft, behavior: "smooth" });
        }
      }
    }, 50);
  }, []);

  const { data: stages = [] } = useQuery({
    queryKey: ["stages"],
    enabled:  showEditOpp,
    queryFn:  async () => (await listStages()) as StageOption[],
    staleTime: Infinity,
  });

  const { data: oppStatuses = [] } = useQuery({
    queryKey: ["statuses"],
    enabled:  showEditOpp,
    queryFn:  async () => (await listStatuses()) as StatusOption[],
    staleTime: Infinity,
  });

  const { data: users = [] } = useQuery({
    queryKey: ["users", "reps", "scoped"],
    enabled:  showEditOpp,
    queryFn:  async () => {
      const d = await listRepUsers();
      return Array.isArray(d) ? (d as UserOption[]) : [];
    },
    staleTime: Infinity,
  });

  // Distinct query key -- must not reuse ["users","reps","scoped"] above (that one
  // calls listRepUsers() with no scope arg, defaulting to "scoped") or
  // ["users","reps","sbu"] (Splits tab) -- this needs a genuine scope="all" list.
  // Rep lists throughout: a Marketing User is never an owner, split partner,
  // referrer or approver.
  // Also doubles as the gate override approver picker's source (role_name/
  // manager_id, via AllUserOption) -- the approver can be outside the current
  // viewer's own scoped visibility (any Area Manager tier or GM company-wide),
  // same reason the referral picker already needed scope="all".
  const { data: referralUsers = [] } = useQuery({
    queryKey: ["users", "reps", "all"],
    enabled:  showEditOpp,
    queryFn:  async () => {
      const d = await listRepUsers("all");
      return Array.isArray(d) ? (d as AllUserOption[]) : [];
    },
    staleTime: Infinity,
  });

  // Needed on the Edit Opportunity modal (BR-OP-03/05 status gates) AND on the
  // Overview tab's read-only display whenever the opportunity is currently in
  // that status (to resolve hold_reason_id/loss_reason_id to a display name).
  const { data: holdReasons = [] } = useQuery({
    queryKey: ["holdReasons"],
    enabled:  showEditOpp || opp?.status?.status_code === "ON_HOLD",
    queryFn:  async () => (await listHoldReasons()) as HoldReasonOption[],
    staleTime: Infinity,
  });

  const { data: lossReasons = [] } = useQuery({
    queryKey: ["lossReasons"],
    enabled:  showEditOpp || opp?.status?.status_code === "LOST",
    queryFn:  async () => (await listLossReasons()) as LossReasonOption[],
    staleTime: Infinity,
  });

  const { data: leadSources = [] } = useQuery({
    queryKey: ["leadSources"],
    enabled:  showEditOpp,
    queryFn:  async () => (await listLeadSources()) as LeadSourceOption[],
    staleTime: Infinity,
  });

  // Same key as Customer360Screen's Projects tab, so the two share a cache.
  const { data: accountProjects = [] } = useQuery({
    queryKey: ["projects", "byAccount", opp?.account?.id],
    enabled:  showEditOpp && !!opp?.account?.id,
    queryFn:  async () => (await listProjects(opp!.account.id as any)) as { id: string; name: string }[],
  });

  // BR-OP-14: needed on the Edit modal (approver picker) AND on the read-only
  // Overview display whenever an override is already set (same pattern as
  // holdReasons/lossReasons above).
  const { data: gateOverrideReasons = [] } = useQuery({
    queryKey: ["gateOverrideReasons"],
    enabled:  showEditOpp || !!opp?.gate_override_approver_id,
    queryFn:  async () => (await listGateOverrideReasons()) as GateOverrideReasonOption[],
    staleTime: Infinity,
  });

  // Always-mounted prefetch queries for Products/Splits/Stakeholders/Activity — same
  // query keys each tab component already owns internally (ProductsTab/SplitsTab/
  // StakeholdersTab/ActivityTimeline), so by the time the user clicks a tab, its data
  // is already in cache instead of only starting to fetch on that click. staleTime
  // matches each tab's own query so a click shortly after mount doesn't trigger a
  // silent background refetch. This is the same pattern already used for the four
  // list tabs on Customer360Screen.tsx (ADR-032, Commit B).
  //
  // BR-FIN-03: this query doubles as the Indicative-Value-is-calculated-once-items-
  // exist source (hasItems below) — was previously gated to showEditOpp only for that
  // purpose; now always-mounted, which only makes hasItems more consistently correct.
  const { data: oppItems } = useQuery({
    queryKey: ["opp-items", opportunityId],
    queryFn:  () => listOpportunityItems(opportunityId),
    staleTime: 5 * 60 * 1000,
  });
  const hasItems = (oppItems?.length ?? 0) > 0;

  useQuery({
    queryKey: ["opp-splits", opportunityId],
    queryFn:  () => listOpportunitySplits(opportunityId),
    staleTime: 5 * 60 * 1000,
  });

  useQuery({
    queryKey: ["opp-stakeholders", opportunityId],
    queryFn:  () => listOpportunityStakeholders(opportunityId),
    staleTime: 5 * 60 * 1000,
  });

  useQuery({
    queryKey: ["activities", "opportunity", opportunityId],
    queryFn:  () => listActivitiesByOpportunity(opportunityId),
    staleTime: 5 * 60 * 1000,
  });

  useQuery({
    queryKey: ["opp-reminders", opportunityId, false],
    queryFn:  () => listOpportunityReminders(opportunityId, false),
    staleTime: 5 * 60 * 1000,
  });

  // Patches the opportunity query's cache and the always-mounted Pipeline
  // screen's cache directly — we already have the new values in hand, so
  // there's no need to invalidate and wait on a redundant refetch just to
  // keep the two in sync.
  const applyOppPatch = (patch: Partial<PipelineOpportunity>) => {
    queryClient.setQueryData<PipelineOpportunity>(["opportunity", opportunityId], (prev) => prev ? { ...prev, ...patch } : prev);
    queryClient.setQueriesData<PipelinePage>({ queryKey: ["pipeline"] }, (page) => {
      if (!page) return page;
      return { ...page, items: page.items.map((item) => item.id === opportunityId ? { ...item, ...patch } : item) };
    });
  };

  const openEditOpp = () => {
    if (!opp) return; // only reachable once the detail body (gated below) has rendered
    setEditName(opp.name);
    setEditProjectId(opp.project?.id ?? "");
    setEditStageId(opp.stage.id);
    setEditStatusId(opp.status.id);
    setEditOwnerId(opp.owner.id);
    setEditWinProb(String(parseFloat(opp.win_probability)));
    setEditValue(opp.indicative_value ? String(parseFloat(opp.indicative_value)) : "");
    setEditClosureDate(opp.expected_closure_date ?? "");
    setEditDemoStart(opp.demo_start_date ?? "");
    setEditDemoEnd(opp.demo_end_date ?? "");
    setEditLeadSourceId(opp.lead_source?.id ?? "");
    setEditPoNumber(opp.po_number ?? "");
    setEditPoDate(opp.po_date ?? "");
    setEditHoldReasonId(opp.hold_reason_id ?? "");
    setEditReactivationDate(opp.reactivation_date ?? "");
    setEditLossReasonId(opp.loss_reason_id ?? "");
    setEditCompetitorName(opp.competitor_name ?? "");
    setEditCompetitorProduct(opp.competitor_product_name ?? "");
    setEditIsExternalReferrer(!!opp.referred_by_note);
    setEditReferredByUserId(opp.referred_by?.id ?? "");
    setEditReferredByNote(opp.referred_by_note ?? "");
    setGateOverrideChecked(!!opp.gate_override_approver_id);
    setEditGateOverrideApproverId(opp.gate_override_approver_id ?? "");
    setEditGateOverrideReasonId(opp.gate_override_reason_id ?? "");
    setEditGateOverrideNote(opp.gate_override_note ?? "");
    setEditHighPriorityManual(opp.high_priority_manual);
    setEditConfirmFullPayment(false);
    setEditFullPaymentNote(opp.full_payment_note ?? "");
    setChangeNoteDraft(null);
    setShowEditOpp(true);
  };

  const handleUpdateOpp = async () => {
    if (!opp) return; // only reachable once the detail body (gated below) has rendered
    if (!editName.trim()) throw new Error("Name is required");
    // BR-OP-02/03/05: status-gated required fields. Re-checked/re-sent on every save
    // while the selected status is On Hold/Lost, since the form has no way to know
    // whether they were already satisfied by a previous save (see field declarations).
    const newStatus = oppStatuses.find((s) => s.id === editStatusId);
    const selectedLossReason = lossReasons.find((r) => r.id === editLossReasonId);
    if (newStatus?.status_code === "ON_HOLD") {
      if (!editHoldReasonId) throw new Error("Hold Reason is required to put an opportunity On-Hold");
      if (!editReactivationDate) throw new Error("Reactivation Date is required to put an opportunity On-Hold");
      if (editReactivationDate <= new Date().toISOString().slice(0, 10)) throw new Error("Reactivation Date must be a future date");
    }
    if (newStatus?.status_code === "LOST") {
      if (!editLossReasonId) throw new Error("Loss Reason is required to mark an opportunity as Lost");
      if (selectedLossReason?.reason_code === "COMPETITOR_WON" && !editCompetitorName.trim()) {
        throw new Error("Competitor Name is required when Loss Reason is 'Competitor Won'");
      }
    }
    if (newStatus?.status_code === "WON" && !editPoNumber.trim()) {
      throw new Error("PO Number is required to mark an opportunity as Won");
    }
    // PO Date gates mirror the server (validators.py): needed on the move past
    // Order into Delivery & Installation, and at Won; never in the future.
    if (opp.stage.display_order < STAGE_ORDER_DELIVERY && editStageOrder >= STAGE_ORDER_DELIVERY && !editPoDate) {
      throw new Error("PO Date is required to advance to Delivery & Installation stage");
    }
    if (newStatus?.status_code === "WON" && !editPoDate) {
      throw new Error("PO Date is required to mark an opportunity as Won");
    }
    if (editPoDate && editPoDate > getTodayIso()) {
      throw new Error("PO Date can't be in the future");
    }
    // BR-OP-17: mirrors the server's check so it fails before the PATCH.
    const isMarkingWon = newStatus?.status_code === "WON" && opp.status.status_code !== "WON";
    // Option B (Basheer, 2026-10-03): already saved at Payment Pending, and staying there.
    if (isMarkingWon && (opp.stage.display_order < STAGE_ORDER_PAYMENT_PENDING || editStageOrder < STAGE_ORDER_PAYMENT_PENDING)) {
      throw new Error("Save the Opportunity at the Payment Pending stage first, then mark it as Won");
    }
    if (isMarkingWon && !editConfirmFullPayment) {
      throw new Error("Confirm that full payment has been received to mark this Opportunity as Won");
    }
    // BR-OP-19: mirrors the server's check (same message) so it fails before the PATCH.
    if (breaksHighChanceRule(
      newStatus?.status_code ?? opp.status.status_code,
      editStageOrder,
      editWinProb !== "" ? editWinProb : opp.win_probability,
      editClosureDate,
    )) {
      throw new Error(HIGH_CHANCE_NEEDS_CLOSURE_DATE_MSG);
    }
    // BR-OP-14: mirrors the schema-level model_validator's rule client-side so
    // the failure surfaces before the PATCH round-trip, not just as a 422.
    if (gateOverrideChecked && editGateOverrideApproverId && !editGateOverrideReasonId) {
      throw new Error("Gate override reason is required whenever an approver is set");
    }
    // LeadSource has no separate code column -- `name` already holds the pseudo-code.
    // Computed inline (not the render-time `editLeadSourceCode` below, out of scope here).
    const referralLeadSourceCode = leadSources.find((ls) => ls.id === editLeadSourceId)?.name;
    const payload: Record<string, unknown> = {
      name:                  editName.trim(),
      // Always sent: "" (No project) must actively detach, not be skipped.
      project_id:            editProjectId || null,
      stage_id:              editStageId  || undefined,
      status_id:             editStatusId || undefined,
      owner_id:              editOwnerId  || undefined,
      win_probability:       editWinProb !== "" ? Number(editWinProb) : undefined,
      indicative_value:      editValue   !== "" ? Number(editValue)   : null,
      expected_closure_date: (gateOverrideChecked && editStageOrder >= STAGE_ORDER_ORDER) ? null : (editClosureDate || null),
      demo_start_date:       gateOverrideChecked ? null : (editDemoStart || null),
      demo_end_date:         gateOverrideChecked ? null : (editDemoEnd || null),
      lead_source_id:        editLeadSourceId || null,
      po_number:             editPoNumber.trim() || null,
      po_date:               editPoDate || null,
    };
    if (newStatus?.status_code === "ON_HOLD") {
      payload.hold_reason_id = editHoldReasonId;
      payload.reactivation_date = editReactivationDate;
    }
    // BR-OP-03: the competitor fields belong only to "Competitor Won"; the
    // server clears them for any other reason.
    const isCompetitorWon = selectedLossReason?.reason_code === "COMPETITOR_WON";
    if (newStatus?.status_code === "LOST") {
      payload.loss_reason_id = editLossReasonId;
      if (isCompetitorWon) {
        payload.competitor_name = editCompetitorName.trim();
        payload.competitor_product_name = editCompetitorProduct.trim() || null;
      }
    }
    if (referralLeadSourceCode === "REFERRAL") {
      if (editIsExternalReferrer) {
        payload.referred_by_note = editReferredByNote.trim() || null;
        payload.referred_by_user_id = null;
      } else {
        payload.referred_by_user_id = editReferredByUserId || null;
        payload.referred_by_note = null;
      }
    } else {
      // Lead Source no longer Referral -- clear any previously-set referral credit
      // rather than leaving it stranded and invisible (BR-FIN-07).
      payload.referred_by_user_id = null;
      payload.referred_by_note = null;
    }
    // BR-OP-14: always sent explicitly (not conditionally omitted), same style as
    // demo_start_date etc above -- unchecking Gate Override must actively clear a
    // previously-set override, not just hide it client-side (TC-17).
    payload.gate_override_approver_id = gateOverrideChecked ? (editGateOverrideApproverId || null) : null;
    payload.gate_override_reason_id   = (gateOverrideChecked && editGateOverrideApproverId) ? (editGateOverrideReasonId || null) : null;
    payload.gate_override_note        = (gateOverrideChecked && editGateOverrideApproverId) ? (editGateOverrideNote.trim() || null) : null;
    // BR-OP-15: always sent explicitly -- unchecking the manual flag must
    // actively clear it, not just hide the checkbox client-side.
    payload.high_priority_manual = editHighPriorityManual;
    if (isMarkingWon) {
      payload.confirm_full_payment = true;
      payload.full_payment_note = editFullPaymentNote.trim() || null;
    }
    // BR-OP-22: a stage or status change is saved only with its note, from
    // the "Why this change?" pop-up, which re-runs this save with it.
    if (editStageId !== opp.stage.id || editStatusId !== opp.status.id) {
      if (!changeNoteRef.current) {
        const openReminders = await queryClient.fetchQuery({
          queryKey: ["opp-reminders", opportunityId, false],
          queryFn:  () => listOpportunityReminders(opportunityId, false),
          staleTime: 0,
        });
        setChangeNoteReminders(openReminders.filter((r) => !r.is_completed && r.assigned_to_user_id === userProfile?.id));
        throw new SilentModalError();
      }
      payload.change_note = changeNoteRef.current;
    }
    await patchOpportunity(opportunityId, payload);
    queryClient.invalidateQueries({ queryKey: ["pipeline"] });
    // Customer 360's and Project Directory's Opportunities lists (Back lands there).
    queryClient.invalidateQueries({ queryKey: ["opportunities", "byAccount", opp.account.id] });
    const newProject = accountProjects.find((p) => p.id === editProjectId);
    // Reconstruct nested objects from loaded master data so header + strip +
    // pipeline card re-render immediately (local state and cache both, via applyOppPatch)
    const newStage       = stages.find((s) => s.id === editStageId);
    const newOwner       = users.find((u) => u.id === editOwnerId);
    const newLeadSource  = leadSources.find((ls) => ls.id === editLeadSourceId);
    const newReferredBy  = referralLeadSourceCode === "REFERRAL" && !editIsExternalReferrer
      ? referralUsers.find((u) => u.id === editReferredByUserId)
      : undefined;
    const newGateOverrideApprover = gateOverrideChecked && editGateOverrideApproverId
      ? gateOverrideApproverOptions.find((u) => u.id === editGateOverrideApproverId)
      : undefined;
    const newGateOverrideReason = gateOverrideChecked && editGateOverrideReasonId
      ? gateOverrideReasons.find((r) => r.id === editGateOverrideReasonId)
      : undefined;
    applyOppPatch({
      name:                  editName.trim(),
      project:               editProjectId ? (newProject ? { id: newProject.id, name: newProject.name } : opp.project) : null,
      win_probability:       editWinProb !== "" ? editWinProb : opp.win_probability,
      indicative_value:      editValue   !== "" ? editValue   : null,
      expected_closure_date: (gateOverrideChecked && editStageOrder >= STAGE_ORDER_ORDER) ? null : (editClosureDate || null),
      demo_start_date:       gateOverrideChecked ? null : (editDemoStart || null),
      demo_end_date:         gateOverrideChecked ? null : (editDemoEnd || null),
      lead_source:           editLeadSourceId ? (newLeadSource ?? opp.lead_source) : null,
      po_number:             editPoNumber.trim() || null,
      po_date:               editPoDate || null,
      hold_reason_id:       newStatus?.status_code === "ON_HOLD" ? editHoldReasonId : opp.hold_reason_id,
      reactivation_date:     newStatus?.status_code === "ON_HOLD" ? editReactivationDate : opp.reactivation_date,
      loss_reason_id:        newStatus?.status_code === "LOST" ? editLossReasonId : opp.loss_reason_id,
      competitor_name:       newStatus?.status_code === "LOST" ? (isCompetitorWon ? editCompetitorName.trim() : null) : opp.competitor_name,
      competitor_product_name: newStatus?.status_code === "LOST" ? (isCompetitorWon ? (editCompetitorProduct.trim() || null) : null) : opp.competitor_product_name,
      referred_by_note:      referralLeadSourceCode === "REFERRAL" ? (editIsExternalReferrer ? (editReferredByNote.trim() || null) : null) : null,
      referred_by:           referralLeadSourceCode === "REFERRAL" ? (newReferredBy ?? null) : null,
      gate_override_approver_id: gateOverrideChecked ? (editGateOverrideApproverId || null) : null,
      gate_override_reason_id:   (gateOverrideChecked && editGateOverrideApproverId) ? (editGateOverrideReasonId || null) : null,
      gate_override_note:        (gateOverrideChecked && editGateOverrideApproverId) ? (editGateOverrideNote.trim() || null) : null,
      gate_override_approver:    (gateOverrideChecked && editGateOverrideApproverId) ? (newGateOverrideApprover ? { id: newGateOverrideApprover.id, display_name: newGateOverrideApprover.display_name } : opp.gate_override_approver) : null,
      gate_override_reason:      (gateOverrideChecked && editGateOverrideApproverId) ? (newGateOverrideReason ? { id: newGateOverrideReason.id, reason_name: newGateOverrideReason.reason_name } : opp.gate_override_reason) : null,
      high_priority_manual:      editHighPriorityManual,
      // BR-OP-17: the server stamps the real time and confirmer; shown here
      // straight away from what was just sent (the next fetch replaces it).
      ...(isMarkingWon && {
        full_payment_confirmed_at: new Date().toISOString(),
        full_payment_note: editFullPaymentNote.trim() || null,
        // userProfile is already typed `any` by AuthContext.
        full_payment_confirmed_by_user: userProfile
          ? { id: userProfile.id, display_name: userProfile.display_name }
          : null,
      }),
      is_high_priority:          (newStage ? newStage.display_order : opp.stage.display_order) > STAGE_ORDER_DEMO || editHighPriorityManual,
      ...(newStage  && { stage:  { id: newStage.id,  stage_code: newStage.stage_code,   stage_name: newStage.stage_name,   display_order: newStage.display_order,   default_win_probability: newStage.default_win_probability } }),
      ...(newStatus && { status: { id: newStatus.id, status_code: newStatus.status_code, status_name: newStatus.status_name, is_terminal: newStatus.is_terminal ?? opp.status.is_terminal } }),
      ...(newOwner  && { owner:  { id: newOwner.id,  display_name: newOwner.display_name } }),
    });
    // BR-OP-17: after the instant update above, refetch this record so the
    // payment panel ends on the server's stored confirmer and time, not the
    // browser's clock and login.
    if (isMarkingWon) queryClient.invalidateQueries({ queryKey: ["opportunity", opportunityId] });
  };

  const editStatusCode = oppStatuses.find((s) => s.id === editStatusId)?.status_code;
  const editLossReasonCode = lossReasons.find((r) => r.id === editLossReasonId)?.reason_code;
  // LeadSource has no separate code column -- `name` already holds the pseudo-code
  // (REFERRAL, TENDER, REPEAT_ORDER, ...), same value the picker below renders as the label.
  const editLeadSourceCode = leadSources.find((ls) => ls.id === editLeadSourceId)?.name;
  const editStageOrder = stages.find((s) => s.id === editStageId)?.display_order ?? 0;

  // Approver picker option set: the current owner's own immediate manager
  // (via manager_id) plus every active General Manager, not a free user
  // picker -- mirrors the backend's own approver eligibility check
  // (OpportunityService._validate_gate_override) so the picker never offers
  // a choice the PATCH would then reject.
  const editOwnerRecord = referralUsers.find((u) => u.id === editOwnerId);
  const gateOverrideManager = editOwnerRecord?.manager_id
    ? referralUsers.find((u) => u.id === editOwnerRecord.manager_id)
    : undefined;
  const gateOverrideApproverOptions = (() => {
    const byId = new Map<string, AllUserOption>();
    if (gateOverrideManager) byId.set(gateOverrideManager.id, gateOverrideManager);
    for (const u of referralUsers) {
      if (u.role_name === GATE_OVERRIDE_ESCALATION_ROLE) byId.set(u.id, u);
    }
    return Array.from(byId.values());
  })();

  // initialOpportunity can be just an {id, name} reference (Reminder
  // click-through) — every render below assumes the full PipelineOpportunity
  // shape, so gate on the required nested fields until the real fetch
  // resolves. Pipeline navigation already hands over a complete object, so
  // this never shows for that entry point.
  if (!opp || !opp.stage || !opp.status || !opp.owner || !opp.account || !opp.sbu) {
    return (
      <Box sx={{ flex: 1, overflow: "hidden", display: "flex", flexDirection: "column", bgcolor: "background.default" }}>
        <LoadingPlaceholder />
      </Box>
    );
  }

  return (
    <Box sx={{ flex: 1, overflow: "hidden", display: "flex", flexDirection: "column", bgcolor: "background.default" }}>
      {/* Header */}
      <Box sx={{ px: 2, pt: 2, bgcolor: "background.default", flexShrink: 0 }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1.5, mb: 1.5 }}>
          <IconButton onClick={onBack} aria-label="Back" sx={{ width: 40, height: 40, color: "gray.600", flexShrink: 0, "&:hover": { bgcolor: "gray.200" } }}>
            <ArrowBackIcon fontSize="small" />
          </IconButton>
          <Box sx={{ flex: 1, minWidth: 0 }}>
            <Typography component="h2" sx={{ typography: "h6", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em", lineHeight: 1.2, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
              {opp.name}
            </Typography>
            <Typography sx={{ typography: "caption", fontWeight: 500, color: "gray.500", mt: 0.25, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
              {opp.account.name}
            </Typography>
            <Box sx={{ display: "flex", alignItems: "center", gap: 1, mt: 0.75, flexWrap: "wrap" }}>
              <StageBadge name={opp.stage.stage_name} />
              <StatusBadge code={opp.status.status_code} name={opp.status.status_name} />
              {isReactivationOverdue(opp.status.status_code, opp.reactivation_date) && (
                <Box component="span" sx={{ typography: "tiny", px: 1.25, py: 0.5, borderRadius: "0.5rem", fontWeight: 900, border: "1px solid", borderColor: "red.200", bgcolor: "red.50", color: "red.600" }}>
                  Reactivation Overdue
                </Box>
              )}
              {opp.is_high_priority && (
                <Box component="span" sx={{ typography: "tiny", px: 1.25, py: 0.5, borderRadius: "0.5rem", fontWeight: 900, border: "1px solid", borderColor: "orange.200", bgcolor: "orange.50", color: "orange.700" }}>
                  High Priority
                </Box>
              )}
            </Box>
          </Box>
        </Box>

        {/* Stats strip */}
        <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-around", bgcolor: "background.paper", borderRadius: "1rem", boxShadow: shadows.sm, border: "1px solid", borderColor: "gray.100", px: 2, py: 1.5, mb: 2 }}>
          <Box sx={{ textAlign: "center" }}>
            <Typography sx={{ typography: "h6",
              fontWeight: 900,
              color: parseFloat(opp.win_probability) >= 70 ? "emerald.600" : parseFloat(opp.win_probability) >= 40 ? "amber.500" : "red.500",
            }}>
              {parseFloat(opp.win_probability).toFixed(0)}%
            </Typography>
            <Typography sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em", mt: 0.25 }}>Win Prob</Typography>
          </Box>
          <Box sx={{ width: "1px", height: 32, bgcolor: "gray.100" }} />
          <Box sx={{ textAlign: "center" }}>
            <Typography sx={{ typography: "h6", fontWeight: 900, color: "emerald.600" }}>
              {opp.indicative_value ? `₹${parseFloat(opp.indicative_value).toFixed(1)}L` : "—"}
            </Typography>
            <Typography sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em", mt: 0.25 }}>Value</Typography>
          </Box>
          <Box sx={{ width: "1px", height: 32, bgcolor: "gray.100" }} />
          <Box sx={{ textAlign: "center" }}>
            <Typography sx={{ typography: "body2", fontWeight: 900, color: "gray.700", lineHeight: 1.2, wordBreak: "break-word", maxWidth: "90px" }}>
              {opp.owner.display_name}
            </Typography>
            <Typography sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em", mt: 0.25 }}>Owner</Typography>
          </Box>
        </Box>

        {/* BR-OP-19 notice (plan D14): never blocks anything; covers Opportunities nobody re-saves. */}
        {breaksHighChanceRule(opp.status.status_code, opp.stage.display_order, opp.win_probability, opp.expected_closure_date) && (
          <Alert severity="warning" sx={{ typography: "caption", mb: 2 }}>{HIGH_CHANCE_NEEDS_CLOSURE_DATE_MSG}</Alert>
        )}

        {/* Tab chip bar */}
        <Box sx={{ position: "relative", mb: 2 }}>
          <Box
            ref={chipBarRef}
            sx={{
              display: "flex", gap: 1, overflowX: "auto", pb: 0.5, pr: "50vw",
              "&::-webkit-scrollbar": { display: "none" }, scrollbarWidth: "none",
            }}
          >
            {TABS.map((tab) => {
              const isActive = activeTab === tab.id;
              return (
                <Button
                  key={tab.id}
                  data-tab={tab.id}
                  onClick={() => handleTabChange(tab.id)}
                  disableRipple
                  sx={{ typography: "body2",
                    flexShrink: 0, display: "flex", alignItems: "center", gap: 0.75, px: 2, py: 1,
                    borderRadius: "9999px", fontWeight: 700, whiteSpace: "nowrap",
                    bgcolor: isActive ? "primary.main" : "background.paper",
                    color: isActive ? "common.white" : "gray.600",
                    border: isActive ? "none" : "1px solid",
                    borderColor: "gray.200",
                    boxShadow: isActive ? shadows.sm : "none",
                    "&:hover": {
                      borderColor: isActive ? "transparent" : "blue.300",
                      color: isActive ? "common.white" : "primary.main",
                      bgcolor: isActive ? "primary.main" : "background.paper",
                    },
                  }}
                >
                  {isActive && <CheckIcon fontSize="inherit" sx={{ flexShrink: 0 }} />}
                  {tab.label}
                </Button>
              );
            })}
          </Box>
          <Box sx={{ position: "absolute", right: 0, top: 0, height: "100%", width: 40, pointerEvents: "none", background: (theme) => `linear-gradient(to left, ${theme.palette.background.default}, transparent)` }} />
        </Box>
      </Box>

      {/* Tab content */}
      <Box sx={{ flex: 1, overflowY: "auto", px: 2, pb: 2 }}>
        {activeTab === "overview"     && (
          <OverviewTab
            opp={opp}
            onEdit={openEditOpp}
            holdReasonName={holdReasons.find((r) => r.id === opp.hold_reason_id)?.reason_name}
            lossReasonName={lossReasons.find((r) => r.id === opp.loss_reason_id)?.reason_name}
          />
        )}
        {activeTab === "products"     && (
          <ProductsTab
            opportunityId={opp.id}
            sbuId={opp.sbu.id}
            accountId={opp.account.id}
            statusCode={opp.status.status_code}
            ownerId={opp.owner.id}
            onIndicativeValueChange={(v) => applyOppPatch({ indicative_value: v })}
          />
        )}
        {activeTab === "splits"       && <SplitsTab opportunityId={opp.id} statusCode={opp.status.status_code} ownerId={opp.owner.id} />}
        {activeTab === "stakeholders" && <StakeholdersTab opportunityId={opp.id} accountId={opp.account.id} />}
        {activeTab === "documents"    && <DocumentsTab opportunityId={opp.id} />}
        {activeTab === "activity"     && (
          <ActivityTimeline opportunityId={opp.id} accountId={opp.account.id} onLogActivity={() => setShowLogActivity(true)} selfFetch={false} highlightActivityId={highlightActivityId} />
        )}
        {activeTab === "next-actions" && <NextActionsTab opportunityId={opp.id} currentUserId={(userProfile as any)?.id} />}
      </Box>

      {/* Edit Opportunity modal */}
      <FormModal isOpen={showEditOpp} onClose={closeEdit} title="Edit Opportunity" onSubmit={handleUpdateOpp} disableEnforceFocus={!!changeNoteReminders}>
        <TextField label="Name *" value={editName} onChange={(e) => setEditName(e.target.value)} autoFocus fullWidth size="small" sx={{ mt: 1.5 }} />
        <TextField select label="Project" value={editProjectId} onChange={(e) => setEditProjectId(e.target.value)} fullWidth size="small" slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}>
          <MenuItem value="">No project</MenuItem>
          {accountProjects.map((p) => <MenuItem key={p.id} value={p.id}>{p.name}</MenuItem>)}
        </TextField>
        <Box sx={{ display: "flex", gap: 1.5 }}>
          <TextField
            select
            label="Stage"
            value={editStageId}
            onChange={(e) => {
              // BR-OP-08 (plan D1): a chance still at the outgoing stage's
              // default follows the new stage's default; one the rep typed in is kept.
              const s = stages.find((x) => x.id === e.target.value);
              const outgoing = stages.find((x) => x.id === editStageId);
              const untouched = !outgoing || editWinProb === "" || parseFloat(editWinProb) === parseFloat(outgoing.default_win_probability);
              setEditStageId(e.target.value);
              if (s && untouched) setEditWinProb(String(parseFloat(s.default_win_probability)));
            }}
            fullWidth
            size="small"
            sx={{ flex: 1 }}
            slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
          >
            <MenuItem value="">Select stage</MenuItem>
            {stages.map((s) => <MenuItem key={s.id} value={s.id}>{s.stage_name}</MenuItem>)}
          </TextField>
          <TextField
            select
            label="Status"
            value={editStatusId}
            onChange={(e) => setEditStatusId(e.target.value)}
            fullWidth
            size="small"
            sx={{ flex: 1 }}
            slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
          >
            <MenuItem value="">Select status</MenuItem>
            {oppStatuses.map((s) => {
              // BR-OP-17, option B: Won only once the Opportunity is *saved* at
              // Payment Pending (unless it's already Won).
              const wonLocked = s.status_code === "WON" && opp.status.status_code !== "WON" && opp.stage.display_order < STAGE_ORDER_PAYMENT_PENDING;
              return (
                <MenuItem key={s.id} value={s.id} disabled={wonLocked}>
                  {s.status_name}{wonLocked ? " — save at Payment Pending first" : ""}
                </MenuItem>
              );
            })}
          </TextField>
        </Box>
        {editStatusCode === "WON" && opp.status.status_code !== "WON" && (
          <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5, p: 1.5, borderRadius: "0.75rem", bgcolor: "emerald.50", border: "1px solid", borderColor: "emerald.200" }}>
            <FormControlLabel
              control={<Checkbox color="primary" checked={editConfirmFullPayment} onChange={(e) => setEditConfirmFullPayment(e.target.checked)} />}
              label={<Typography sx={{ typography: "body2", fontWeight: 700, color: "gray.700" }}>I confirm full payment has been received *</Typography>}
            />
            <TextField
              label="Payment Note" value={editFullPaymentNote} onChange={(e) => setEditFullPaymentNote(e.target.value)}
              placeholder="Optional — e.g. Final payment by cheque no. 1234" fullWidth size="small" multiline minRows={2}
            />
          </Box>
        )}
        <TextField
          select
          label="Lead Source"
          value={editLeadSourceId}
          onChange={(e) => setEditLeadSourceId(e.target.value)}
          fullWidth
          size="small"
          slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
        >
          <MenuItem value="">Select source</MenuItem>
          {leadSources.map((ls) => <MenuItem key={ls.id} value={ls.id}>{ls.name}</MenuItem>)}
        </TextField>
        {editLeadSourceCode === "REFERRAL" && (
          <Box>
            <FormControlLabel
              control={<Checkbox color="primary" checked={editIsExternalReferrer} onChange={(e) => { setEditIsExternalReferrer(e.target.checked); setEditReferredByUserId(""); setEditReferredByNote(""); }} />}
              label={<Typography sx={{ typography: "body2", fontWeight: 700, color: "gray.700" }}>External referrer (not Cabio staff)</Typography>}
            />
            {editIsExternalReferrer ? (
              <TextField label="Referred By" value={editReferredByNote} onChange={(e) => setEditReferredByNote(e.target.value)} placeholder="e.g. Dr. Menon, referring physician" fullWidth size="small" />
            ) : (
              <TextField select label="Referred By" value={editReferredByUserId} onChange={(e) => setEditReferredByUserId(e.target.value)} fullWidth size="small" slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}>
                <MenuItem value="">Select colleague</MenuItem>
                {referralUsers.map((u) => <MenuItem key={u.id} value={u.id}>{u.display_name}</MenuItem>)}
                {/* A stored referrer who is a Marketing User is not in the rep list;
                    keep their name showing so the field isn't blank (it is resent
                    unchanged on save). Marketing User access plan, step 3 review. */}
                {opp.referred_by && opp.referred_by.id === editReferredByUserId && !referralUsers.some((u) => u.id === opp.referred_by?.id) && (
                  <MenuItem key={opp.referred_by.id} value={opp.referred_by.id}>{opp.referred_by.display_name}</MenuItem>
                )}
              </TextField>
            )}
          </Box>
        )}
        <TextField
          select
          label="Owner"
          value={editOwnerId}
          onChange={(e) => setEditOwnerId(e.target.value)}
          fullWidth
          size="small"
          slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
        >
          <MenuItem value="">Select owner</MenuItem>
          {users.map((u) => <MenuItem key={u.id} value={u.id}>{u.display_name}</MenuItem>)}
          {/* A stored owner who is a Marketing User is not in the rep list; keep
              their name showing so the field isn't blank (resent unchanged on save). */}
          {opp.owner.id === editOwnerId && !users.some((u) => u.id === opp.owner.id) && (
            <MenuItem key={opp.owner.id} value={opp.owner.id}>{opp.owner.display_name}</MenuItem>
          )}
        </TextField>
        <TextField label="Win Probability %" type="number" value={editWinProb} onChange={(e) => setEditWinProb(e.target.value)} placeholder="0–100" fullWidth size="small" slotProps={{ htmlInput: { min: 0, max: 100 } }} />
        {(editStageOrder >= STAGE_ORDER_QUALIFIED || hasItems || editValue !== "") && (
          <TextField
            label={`Indicative Value (₹ Lakhs)${hasItems ? " (auto)" : ""}`}
            type="number"
            value={editValue}
            onChange={(e) => setEditValue(e.target.value)}
            disabled={hasItems}
            placeholder="e.g. 25.50"
            fullWidth
            size="small"
            slotProps={{ htmlInput: { min: 0, step: "any" } }}
          />
        )}
        {editStageOrder <= STAGE_ORDER_DEMO ? (
          <FormControlLabel
            control={<Checkbox color="primary" checked={editHighPriorityManual} onChange={(e) => setEditHighPriorityManual(e.target.checked)} />}
            label={<Typography sx={{ typography: "body2", fontWeight: 700, color: "gray.700" }}>High Priority</Typography>}
          />
        ) : (
          <Typography sx={{ typography: "caption", fontWeight: 600, color: "orange.700" }}>
            Automatically High Priority — this Opportunity is past Demo stage
          </Typography>
        )}
        <FormControlLabel
          control={<Checkbox color="primary" checked={gateOverrideChecked} onChange={(e) => setGateOverrideChecked(e.target.checked)} />}
          label={<Typography sx={{ typography: "body2", fontWeight: 700, color: "gray.700" }}>Fast-Track this Opportunity</Typography>}
        />
        {((editStageOrder >= STAGE_ORDER_DEMO && editLeadSourceCode !== "REPEAT_ORDER") || editDemoStart !== "") && !gateOverrideChecked && (
          <TextField label="Demo Start Date" type="date" value={editDemoStart} onChange={(e) => setEditDemoStart(e.target.value)} fullWidth size="small" slotProps={{ inputLabel: { shrink: true } }} />
        )}
        {((editStageOrder >= STAGE_ORDER_DEMO && editLeadSourceCode !== "REPEAT_ORDER") || editDemoEnd !== "") && !gateOverrideChecked && (
          <TextField label="Demo End Date" type="date" value={editDemoEnd} onChange={(e) => setEditDemoEnd(e.target.value)} fullWidth size="small" slotProps={{ inputLabel: { shrink: true } }} />
        )}
        {/* BR-OP-19 (plan D7): also shown before Negotiation once the chance is 50 % or more. */}
        {((editStageOrder >= STAGE_ORDER_NEGOTIATION && editLeadSourceCode !== "REPEAT_ORDER") || editClosureDate !== "" || needsClosureDateForChance(editStageOrder, editWinProb)) &&
          !(gateOverrideChecked && editStageOrder >= STAGE_ORDER_ORDER) && (
          <TextField label="Expected Closure Date" type="date" value={editClosureDate} onChange={(e) => setEditClosureDate(e.target.value)} fullWidth size="small" slotProps={{ inputLabel: { shrink: true } }} />
        )}
        {gateOverrideChecked && (
          <Box sx={{ display: "flex", flexDirection: "column", gap: 2, p: 1.5, borderRadius: "0.75rem", bgcolor: "red.50", border: "1px solid", borderColor: "red.200" }}>
            <TextField
              select
              label={editGateOverrideApproverId ? "Approved By *" : "Approved By"}
              value={editGateOverrideApproverId}
              onChange={(e) => setEditGateOverrideApproverId(e.target.value)}
              fullWidth
              size="small"
              slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
              helperText="The owner's immediate manager, or a General Manager"
            >
              <MenuItem value="">No override</MenuItem>
              {gateOverrideApproverOptions.map((u) => (
                <MenuItem key={u.id} value={u.id}>
                  {u.display_name}{u.role_name === GATE_OVERRIDE_ESCALATION_ROLE ? " (General Manager)" : " (Manager)"}
                </MenuItem>
              ))}
            </TextField>
            {editGateOverrideApproverId && (
              <>
                <TextField
                  select label="Reason *" value={editGateOverrideReasonId} onChange={(e) => setEditGateOverrideReasonId(e.target.value)}
                  fullWidth size="small" slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
                >
                  <MenuItem value="">Select reason</MenuItem>
                  {gateOverrideReasons.map((r) => <MenuItem key={r.id} value={r.id}>{r.reason_name}</MenuItem>)}
                </TextField>
                <TextField
                  label="Note" value={editGateOverrideNote} onChange={(e) => setEditGateOverrideNote(e.target.value)}
                  placeholder="Optional" fullWidth size="small" multiline minRows={2}
                />
              </>
            )}
          </Box>
        )}
        {(editStageOrder >= STAGE_ORDER_ORDER || editPoNumber.trim() !== "" || editPoDate !== "" || editStatusCode === "WON") && (
          <>
            <TextField label="PO Number" value={editPoNumber} onChange={(e) => setEditPoNumber(e.target.value)} placeholder="e.g. PO-2024-001" fullWidth size="small" />
            <TextField
              label="PO Date" type="date" value={editPoDate} onChange={(e) => setEditPoDate(e.target.value)}
              fullWidth size="small"
              helperText="Date on the customer's purchase order. Needed to move to Delivery and to mark Won."
              slotProps={{ inputLabel: { shrink: true }, htmlInput: { max: getTodayIso() } }}
            />
          </>
        )}
        {editStatusCode === "ON_HOLD" && (
          <Box sx={{ display: "flex", flexDirection: "column", gap: 2, p: 1.5, borderRadius: "0.75rem", bgcolor: "amber.50", border: "1px solid", borderColor: "amber.200" }}>
            <TextField
              select label="Hold Reason *" value={editHoldReasonId} onChange={(e) => setEditHoldReasonId(e.target.value)}
              fullWidth size="small" slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
            >
              <MenuItem value="">Select reason</MenuItem>
              {holdReasons.map((r) => <MenuItem key={r.id} value={r.id}>{r.reason_name}</MenuItem>)}
            </TextField>
            <TextField
              label="Reactivation Date *" type="date" value={editReactivationDate} onChange={(e) => setEditReactivationDate(e.target.value)}
              fullWidth size="small" slotProps={{ inputLabel: { shrink: true } }}
            />
          </Box>
        )}
        {editStatusCode === "LOST" && (
          <Box sx={{ display: "flex", flexDirection: "column", gap: 2, p: 1.5, borderRadius: "0.75rem", bgcolor: "red.50", border: "1px solid", borderColor: "red.200" }}>
            <TextField
              select label="Loss Reason *" value={editLossReasonId} onChange={(e) => setEditLossReasonId(e.target.value)}
              fullWidth size="small" slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
            >
              <MenuItem value="">Select reason</MenuItem>
              {lossReasons.map((r) => <MenuItem key={r.id} value={r.id}>{r.reason_name}</MenuItem>)}
            </TextField>
            {editLossReasonCode === "COMPETITOR_WON" && (
              <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", sm: "1fr 1fr" }, gap: 2 }}>
                <TextField label="Competitor Name *" value={editCompetitorName} onChange={(e) => setEditCompetitorName(e.target.value)} placeholder="e.g. Siemens" fullWidth size="small" />
                <TextField label="Competing product" value={editCompetitorProduct} onChange={(e) => setEditCompetitorProduct(e.target.value)} fullWidth size="small" />
              </Box>
            )}
          </Box>
        )}
      </FormModal>

      {/* Plan D14: Cancel returns to the Edit form with nothing saved. */}
      <CloseReminderModal
        isOpen={!!changeNoteReminders}
        onClose={() => setChangeNoteReminders(null)}
        reminder={null}
        stageChange={changeNoteReminders ? {
          ownReminders: changeNoteReminders,
          newStatus: { code: editStatusCode ?? opp.status.status_code, name: oppStatuses.find((s) => s.id === editStatusId)?.status_name ?? opp.status.status_name },
          reactivationDate: editStatusCode === "ON_HOLD" ? editReactivationDate : undefined,
          draft: changeNoteDraft,
          onKeep: setChangeNoteDraft,
          onSave: async (note) => {
            changeNoteRef.current = note;
            try {
              await handleUpdateOpp();
            } finally {
              changeNoteRef.current = null;
            }
            closeEdit();
            // The closing activity or Note, and any follow-up, land here.
            queryClient.invalidateQueries({ queryKey: ["activities", "opportunity", opp.id] });
            queryClient.invalidateQueries({ queryKey: ["activities", "account", opp.account.id] });
            queryClient.invalidateQueries({ queryKey: ["opp-reminders", opp.id] });
            queryClient.invalidateQueries({ queryKey: ["reminders"] });
            queryClient.invalidateQueries({ queryKey: ["activityReport"] });
          },
        } : undefined}
      />

      <LogActivityModal
        isOpen={showLogActivity}
        onClose={() => setShowLogActivity(false)}
        accountId={opp.account.id}
        opportunityId={opp.id}
        currentUserId={(userProfile as any)?.id}
      />
    </Box>
  );
}
