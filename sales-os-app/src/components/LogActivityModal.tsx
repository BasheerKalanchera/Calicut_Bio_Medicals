import { useEffect, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Alert, Autocomplete, Box, Button, Checkbox, FormControlLabel, MenuItem, TextField, Typography } from "@mui/material";
import { MobileDateTimePicker } from "@mui/x-date-pickers/MobileDateTimePicker";
import dayjs from "dayjs";
import FormModal from "./FormModal";
import CloseReminderModal from "./CloseReminderModal";
import { logActivity, listAccountOpportunitiesLookup, listAccountReminders, listOpportunityReminders } from "../services/activities";
import { listAccounts, listOpportunities } from "../services/accounts";
import { SilentModalError } from "../lib/formErrors";
import { DATE_TIME_TOOLBAR } from "../utils/datePicker";
import { getActivityTypeStyle } from "../utils/activityTypes";
import useActivityTypes, { ACTIVITY_TYPES_LOAD_ERROR } from "../hooks/useActivityTypes";
import { listRepUsers } from "../services/masterData";
import useDebouncedValue from "../hooks/useDebouncedValue";
import { useAuth } from "../contexts/AuthContext";
import type { ActivityType, ReminderResponse } from "../types/api-aliases";

interface Props {
  isOpen: boolean;
  onClose: () => void;
  accountId?: string;
  opportunityId?: string;
  projectId?: string;
  projectName?: string;
  currentUserId?: string;
  onCreated?: () => void;
}

// BR-ACT-02 (Basheer, 2026-10-25): only these roles can pick Manager Note;
// the server refuses it from anyone else too (activity/service.py).
const MANAGER_NOTE_ROLES = new Set(["Admin", "General Manager", "SBU Manager", "Area Manager"]);

// Local stopgap type — listUsers returns Promise<unknown> today.
// TODO(fix-at-service-layer): give this function a real return type; see
// docs/Backlog.md "Type the shared frontend service functions properly". Remove once fixed.
interface UserOption { id: string; display_name: string }
interface AccountOption { id: string; name: string }
interface OpportunityOption { id: string; name: string }

function nowLocal() {
  const d = new Date();
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 16);
}

function nowPlusDaysLocal(days: number) {
  const d = new Date();
  d.setDate(d.getDate() + days);
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 16);
}

export default function LogActivityModal({
  isOpen,
  onClose,
  accountId,
  opportunityId,
  projectId,
  projectName,
  currentUserId,
  onCreated,
}: Props) {
  const queryClient = useQueryClient();
  const { userProfile } = useAuth();
  const canLogManagerNote = MANAGER_NOTE_ROLES.has((userProfile as { role_name?: string } | null)?.role_name ?? "");
  // The types and what each asks for come from activity_type_ref; only the
  // rules belonging to one type alone go by its code here.
  const { types, loaded: typesLoaded, failed: typesFailed } = useActivityTypes(isOpen);
  const activityTypes = types.filter((t) => t.code !== "MANAGER_NOTE" || canLogManagerNote);
  const [selectedAccount, setSelectedAccount] = useState<AccountOption | null>(null);
  const [accountSearchInput, setAccountSearchInput] = useState("");
  const debouncedAccountSearch = useDebouncedValue(accountSearchInput);
  const [activityType, setActivityType] = useState<ActivityType>("CALL");
  const [activityDate, setActivityDate] = useState(nowLocal());
  const [notes, setNotes]               = useState("");
  const [outcomeNotes, setOutcomeNotes] = useState("");
  const [userId, setUserId]             = useState(currentUserId ?? "");
  const [nextActionText, setNextActionText]       = useState("");
  const [nextActionDueDate, setNextActionDueDate] = useState(nowPlusDaysLocal(1));
  const [nextActionOwnerId, setNextActionOwnerId] = useState(currentUserId ?? "");
  const [selectedOpportunityId, setSelectedOpportunityId] = useState("");
  const [activeTab, setActiveTab] = useState<"details" | "nextAction">("details");
  const [isUrgent, setIsUrgent] = useState(false);
  // BR-ACT-11: the open next actions to close instead of logging afresh
  // (plan D22: with several, the close form asks which).
  const [closingReminders, setClosingReminders] = useState<ReminderResponse[] | null>(null);

  const selectedType = activityTypes.find((t) => t.code === activityType);
  const needsAccount = selectedType?.needs_account ?? true;
  const needsOutcome = selectedType?.needs_outcome_notes ?? false;
  const opportunityRule = selectedType?.opportunity_rule ?? "OPTIONAL";
  // BR-ACT-04: a type that needs no next action has no Next Action tab.
  const hidesNextAction = !(selectedType?.needs_next_action ?? true);
  const isManagerNote = activityType === "MANAGER_NOTE";
  const isRelationshipSupport = activityType === "RELATIONSHIP_SUPPORT";

  const { data: users = [] } = useQuery({
    queryKey: ["users", "reps", "all"],
    enabled: isOpen,
    queryFn: async () => {
      const d = await listRepUsers("all");
      return Array.isArray(d) ? (d as UserOption[]) : [];
    },
  });

  // Searches server-side instead of preloading every account -- a plain
  // page_size bump still silently truncates once accounts exceed the
  // backend's page_size cap (le=100, account/router.py), which is exactly
  // what happened in UAT once real hospital count passed 100 (2026-09-08).
  // Same debounced-Autocomplete pattern as Customer360Screen's parent-
  // account picker.
  const { data: accounts = [], isFetching: accountsLoading } = useQuery({
    queryKey: ["accounts", "picker", debouncedAccountSearch],
    enabled: isOpen && !accountId,
    queryFn: async () => {
      const d = await listAccounts({ search: debouncedAccountSearch || undefined, page_size: 20 });
      return d.items ?? [];
    },
  });

  const resolvedAccountId = accountId ?? (selectedAccount?.id ?? "");

  // BR-ACT-10: only fetched when Relationship Support is selected -- the
  // lookup itself is unscoped by the caller's own SBU/zone (that's the
  // whole point), but there's no reason to fetch it for any other type.
  const { data: opportunityOptions = [] } = useQuery({
    queryKey: ["opportunities", "lookup", resolvedAccountId],
    enabled: isOpen && !!resolvedAccountId && !opportunityId && isRelationshipSupport,
    queryFn: () => listAccountOpportunitiesLookup(resolvedAccountId),
  });

  // Plan D11: Customer 360 and the top bar can tie the activity to one of
  // the hospital's Opportunities -- only those the person can see
  // (RLS-scoped), unlike the BR-ACT-10 lookup above.
  const showsOpportunityPicker =
    !opportunityId && !!resolvedAccountId && !isRelationshipSupport && opportunityRule !== "NOT_OFFERED";
  const { data: ownOpportunityOptions = [] } = useQuery({
    queryKey: ["opportunities", "byAccount", resolvedAccountId],
    enabled: isOpen && showsOpportunityPicker,
    queryFn: async () => {
      const d = await listOpportunities(resolvedAccountId as any);
      return Array.isArray(d) ? (d as OpportunityOption[]) : [];
    },
  });

  // BR-ACT-11: while the "logged for" person (plan D2) has an open next
  // action of their own on this Opportunity, a customer-facing activity
  // there can only close it. The server refuses otherwise.
  const effectiveOpportunityId = opportunityId ?? (selectedOpportunityId || undefined);
  const loggedForUserId = userId || currentUserId || "";
  const isCustomerFacing = !hidesNextAction;
  const { data: openOpportunityReminders = [] } = useQuery({
    queryKey: ["opp-reminders", effectiveOpportunityId, false],
    enabled: isOpen && !!effectiveOpportunityId && isCustomerFacing,
    queryFn: () => listOpportunityReminders(effectiveOpportunityId!, false),
  });
  // Hospital-next-action plan D1/D2: the same rule one level up. Each level
  // blocks only itself, and the server picks the level the same way:
  // Opportunity, else Project, else the hospital.
  const level = !isCustomerFacing ? null
    : effectiveOpportunityId ? "Opportunity"
    : projectId ? "Project"
    : resolvedAccountId ? "customer"
    : null;
  // Plan D14: the server returns only this person's, at this level, so the
  // pop-up downloads a handful of rows, not the whole hospital's. Same key
  // as the Close pop-up's "Also close" fetch, so they share the cache.
  const { data: ownAccountReminders = [] } = useQuery({
    queryKey: ["account-reminders", resolvedAccountId, "level", level === "customer" ? "customer" : projectId, loggedForUserId],
    enabled: isOpen && !!resolvedAccountId && !!loggedForUserId && (level === "customer" || level === "Project"),
    queryFn: () => listAccountReminders(resolvedAccountId, {
      assignedToUserId: loggedForUserId,
      ...(level === "customer" ? { customerLevelOnly: true } : { projectId }),
    }),
  });
  const ownOpen = (rs: ReminderResponse[]) =>
    rs.filter((r) => !r.is_completed && r.assigned_to_user_id === loggedForUserId);
  const blockingReminders =
    level === "Opportunity" ? ownOpen(openOpportunityReminders)
    : level === "Project" || level === "customer" ? ownAccountReminders
    : [];
  const mustClose = blockingReminders.length > 0;
  const loggedForName = loggedForUserId === currentUserId
    ? null
    : users.find((u) => u.id === loggedForUserId)?.display_name ?? "This person";

  useEffect(() => {
    if (!isOpen) return;
    // Resets this form's fields on open; React 18 batches these into one
    // re-render, not worth restructuring this actively-used modal for.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setActivityType("CALL");
    setActivityDate(nowLocal());
    setNotes("");
    setOutcomeNotes("");
    setUserId(currentUserId ?? "");
    setSelectedAccount(null);
    setAccountSearchInput("");
    setNextActionText("");
    setNextActionDueDate(nowPlusDaysLocal(1));
    setNextActionOwnerId(currentUserId ?? "");
    setSelectedOpportunityId("");
    setActiveTab("details");
    setIsUrgent(false);
    setClosingReminders(null);
  }, [isOpen]); // eslint-disable-line react-hooks/exhaustive-deps

  async function handleSubmit() {
    if (mustClose) {
      // Plan D22: with several, the close form asks which to tick.
      setClosingReminders(blockingReminders);
      throw new SilentModalError();
    }
    // BR-ACT-01/BR-ACT-09: only some types can be logged without an Account.
    if (needsAccount && !resolvedAccountId) {
      setActiveTab("details"); throw new Error("Account is required");
    }
    if (!selectedType) { setActiveTab("details"); throw new Error("Activity type is required"); }
    if (!activityDate) { setActiveTab("details"); throw new Error("Date is required"); }
    // BR-ACT-09: Outcome/Learning is the one required field for these
    // otherwise-lightweight entries.
    if (needsOutcome && !outcomeNotes.trim()) {
      setActiveTab("details"); throw new Error("Outcome/Learning is required");
    }
    // BR-ACT-09, decision #4a: OTHER_DEVELOPMENT's label carries no
    // information on its own, unlike the other five Sales Development types.
    if (activityType === "OTHER_DEVELOPMENT" && !notes.trim()) {
      setActiveTab("details"); throw new Error(`Description is required for ${selectedType.label}`);
    }
    // BR-ACT-10: the whole point of Relationship Support is tying help to a
    // specific Opportunity, and without notes the entry says nothing about
    // what was actually done.
    if (opportunityRule === "REQUIRED" && !opportunityId && !selectedOpportunityId) {
      setActiveTab("details"); throw new Error(`Related Opportunity is required for ${selectedType.label}`);
    }
    if (isRelationshipSupport && !notes.trim()) {
      setActiveTab("details"); throw new Error(`Notes describing what was done are required for ${selectedType.label}`);
    }
    // BR-ACT-04: Next Action is mandatory for the types that need one.
    if (!hidesNextAction) {
      if (!nextActionText.trim()) { setActiveTab("nextAction"); throw new Error("Next Action is required"); }
      if (!nextActionDueDate) { setActiveTab("nextAction"); throw new Error("Next Action Due Date is required"); }
    }
    await logActivity({
      account_id: resolvedAccountId || undefined,
      opportunity_id: opportunityId ?? (selectedOpportunityId || undefined),
      project_id: projectId,
      user_id: userId || undefined,
      activity_type: activityType,
      activity_date: new Date(activityDate).toISOString(),
      notes: notes.trim() || undefined,
      ...(isManagerNote && { is_urgent: isUrgent }),
      ...(needsOutcome && { outcome_notes: outcomeNotes.trim() }),
      ...(!hidesNextAction && {
        next_action_text: nextActionText.trim(),
        next_action_due_date: new Date(nextActionDueDate).toISOString(),
        next_action_owner_id: nextActionOwnerId || undefined,
      }),
    });
    const loggedOpportunityId = opportunityId ?? (selectedOpportunityId || undefined);
    if (resolvedAccountId) {
      queryClient.invalidateQueries({ queryKey: ["activities", "account", resolvedAccountId] });
      // Customer 360's "ACTIVITY (N)" reads activity_count from the account
      // record, not from the list above, so the record must reload too.
      queryClient.invalidateQueries({ queryKey: ["account", resolvedAccountId] });
      queryClient.invalidateQueries({ queryKey: ["account-counts", resolvedAccountId] });
    }
    if (loggedOpportunityId) {
      queryClient.invalidateQueries({ queryKey: ["activities", "opportunity", loggedOpportunityId] });
    }
    if (projectId) {
      queryClient.invalidateQueries({ queryKey: ["activities", "project", projectId] });
    }
    queryClient.invalidateQueries({ queryKey: ["reminders"] });
    queryClient.invalidateQueries({ queryKey: ["account-reminders"] });
    queryClient.invalidateQueries({ queryKey: ["project-reminders"] });
    if (loggedOpportunityId) {
      queryClient.invalidateQueries({ queryKey: ["opp-reminders", loggedOpportunityId] });
    }
    // Partial key match -- invalidates every ["activityReport", date, userFilter]
    // variant, not just today's, so the Daily Activity Report picks this up
    // immediately regardless of which date/filter it's currently showing.
    queryClient.invalidateQueries({ queryKey: ["activityReport"] });
    onCreated?.();
  }

  return (
    <>
    <FormModal
      isOpen={isOpen && !closingReminders}
      onClose={onClose}
      title="Log Activity"
      onSubmit={handleSubmit}
      submitLabel={mustClose ? "Close next action" : "Log"}
      submitDisabled={!typesLoaded}
    >
      {typesFailed && <Alert severity="error">{ACTIVITY_TYPES_LOAD_ERROR}</Alert>}
      <Box sx={{ display: "flex", gap: 1 }}>
        <Button
          type="button"
          onClick={() => setActiveTab("details")}
          disableRipple
          sx={{
            typography: "caption", px: 2, py: 1, fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em",
            borderTopLeftRadius: "0.5rem", borderTopRightRadius: "0.5rem",
            borderBottomLeftRadius: "0.5rem", borderBottomRightRadius: "0.5rem",
            bgcolor: activeTab === "details" ? "primary.main" : "transparent",
            color: activeTab === "details" ? "common.white" : "gray.400",
            "&:hover": { bgcolor: activeTab === "details" ? "primary.main" : "gray.100", color: activeTab === "details" ? "common.white" : "gray.600" },
          }}
        >
          Details
        </Button>
        {!hidesNextAction && !mustClose && (
          <Button
            type="button"
            onClick={() => setActiveTab("nextAction")}
            disableRipple
            sx={{
              typography: "caption", px: 2, py: 1, fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em",
              borderTopLeftRadius: "0.5rem", borderTopRightRadius: "0.5rem",
              borderBottomLeftRadius: "0.5rem", borderBottomRightRadius: "0.5rem",
              bgcolor: activeTab === "nextAction" ? "primary.main" : "transparent",
              color: activeTab === "nextAction" ? "common.white" : "gray.400",
              "&:hover": { bgcolor: activeTab === "nextAction" ? "primary.main" : "gray.100", color: activeTab === "nextAction" ? "common.white" : "gray.600" },
            }}
          >
            Next Action *
          </Button>
        )}
      </Box>

      <Box sx={{ minHeight: "23rem" }}>
        {activeTab === "details" && (
          <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
            {!accountId && (
              <Autocomplete
                options={accounts}
                getOptionLabel={(a) => a.name}
                isOptionEqualToValue={(a, v) => a.id === v.id}
                value={selectedAccount}
                loading={accountsLoading}
                onChange={(_e, newValue) => { setSelectedAccount(newValue); setSelectedOpportunityId(""); }}
                onInputChange={(_e, newInputValue) => setAccountSearchInput(newInputValue)}
                renderInput={(params) => (
                  <TextField
                    {...params}
                    label={needsAccount ? "Select account" : "Select account (optional)"}
                    size="small"
                  />
                )}
                fullWidth
                size="small"
              />
            )}
            <TextField
              select
              label="Type *"
              value={selectedType ? activityType : ""}
              onChange={(e) => {
                const value = e.target.value;
                const next = activityTypes.find((t) => t.code === value);
                setActivityType(value);
                if (!next?.needs_next_action) {
                  setActiveTab("details");
                }
                // BR-ACT-10 / plan D11: Relationship Support picks from a
                // different list than every other type, so a picked
                // Opportunity is cleared on switching into or out of it --
                // and on switching to a type that offers none.
                if (
                  (value === "RELATIONSHIP_SUPPORT") !== isRelationshipSupport
                  || next?.opportunity_rule === "NOT_OFFERED"
                ) {
                  setSelectedOpportunityId("");
                }
                // Same reasoning -- a stale "Urgent" tick shouldn't silently
                // ride along onto a different (non-Manager-Note) activity type.
                if (value !== "MANAGER_NOTE") {
                  setIsUrgent(false);
                }
              }}
              fullWidth
              size="small"
            >
              {activityTypes.map((t) => (
                <MenuItem key={t.code} value={t.code}>
                  {getActivityTypeStyle(t.code).icon} {t.label}
                </MenuItem>
              ))}
            </TextField>
            {!mustClose && (
              <MobileDateTimePicker
                label="Date & Time *"
                value={activityDate ? dayjs(activityDate) : null}
                onChange={(newValue) => setActivityDate(newValue ? newValue.toISOString() : "")}
                slotProps={{ textField: { fullWidth: true, size: "small" }, toolbar: DATE_TIME_TOOLBAR }}
              />
            )}
            <TextField
              select
              // "Logged For" for every other activity type (named 1 Nov 2026,
              // MUI round 1; it was unlabeled) -- but
              // Manager Note is the one type where this field ("logged
              // against," BR-ACT-04) genuinely differs from who's writing
              // it, and silently defaulting to yourself here means "no one
              // to notify." A real label makes it unmissable specifically
              // for that type (2026-09-08 live testing: two managers each
              // left this on themselves, expecting the rep to be notified).
              label={isManagerNote ? "This Note Is For *" : "Logged For"}
              value={userId}
              onChange={(e) => setUserId(e.target.value)}
              fullWidth
              size="small"
              slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
            >
              <MenuItem value="">Me (default)</MenuItem>
              {users.map((u) => (
                <MenuItem key={u.id} value={u.id}>{u.display_name}</MenuItem>
              ))}
            </TextField>
            {opportunityId && (
              <Box
                sx={{
                  typography: "tiny", px: 1.5, py: 1, borderRadius: "0.75rem", fontWeight: 900,
                  textTransform: "uppercase", letterSpacing: "0.05em",
                  bgcolor: "blue.50", color: "primary.main",
                }}
              >
                Linked to this opportunity
              </Box>
            )}
            {showsOpportunityPicker && (
              <TextField
                select
                label={opportunityRule === "REQUIRED" ? "Related Opportunity *" : "Opportunity (optional)"}
                value={selectedOpportunityId}
                onChange={(e) => setSelectedOpportunityId(e.target.value)}
                fullWidth
                size="small"
                slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
              >
                <MenuItem value="">
                  {opportunityRule === "REQUIRED" ? "Select opportunity" : "None — customer-level"}
                </MenuItem>
                {ownOpportunityOptions.map((o) => (
                  <MenuItem key={o.id} value={o.id}>{o.name}</MenuItem>
                ))}
              </TextField>
            )}
            {mustClose && (
              <Alert severity="warning">
                <Typography sx={{ typography: "body3", mb: 1 }}>
                  {loggedForName
                    ? `${loggedForName} has ${blockingReminders.length > 1 ? "open next actions" : "an open next action"} on this ${level}. Close ${blockingReminders.length > 1 ? "them" : "it"}, saying what happened, instead of logging a new activity.`
                    : `You have ${blockingReminders.length > 1 ? "open next actions" : "an open next action"} on this ${level}. Close ${blockingReminders.length > 1 ? "them" : "it"}, saying what happened, instead of logging a new activity.`}
                </Typography>
                {blockingReminders.map((r) => (
                  <Typography key={r.id} sx={{ typography: "caption", mt: 0.5, whiteSpace: "pre-line" }}>
                    {r.reminder_text} — due {new Date(r.due_date).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })}
                  </Typography>
                ))}
              </Alert>
            )}
            {isManagerNote && (
              <FormControlLabel
                control={
                  <Checkbox
                    checked={isUrgent}
                    onChange={(e) => setIsUrgent(e.target.checked)}
                  />
                }
                label="Urgent — notify immediately"
              />
            )}
            {/* BR-ACT-10: only shown when Relationship Support is selected
                and there's no fixed opportunityId prop -- the two never
                appear together. cabio_app_account_opportunities() (the
                lookup behind this) is unscoped by the caller's own
                SBU/zone, deliberately, since that's the entire point of
                the feature. */}
            {!opportunityId && isRelationshipSupport && (
              <TextField
                select
                label="Related Opportunity *"
                value={selectedOpportunityId}
                onChange={(e) => setSelectedOpportunityId(e.target.value)}
                fullWidth
                size="small"
                slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
              >
                <MenuItem value="">Select opportunity</MenuItem>
                {opportunityOptions.map((o) => (
                  <MenuItem key={o.id} value={o.id}>{o.name}</MenuItem>
                ))}
              </TextField>
            )}
            {projectId && (
              <Box
                sx={{
                  typography: "tiny", px: 1.5, py: 1, borderRadius: "0.75rem", fontWeight: 900,
                  textTransform: "uppercase", letterSpacing: "0.05em",
                  bgcolor: "blue.50", color: "primary.main",
                }}
              >
                {projectName ? `Project: ${projectName}` : "Linked to this project"}
              </Box>
            )}
            {/* BR-ACT-11: what happened is written in the close form instead. */}
            {!mustClose && (
              <TextField
                label={activityType === "OTHER_DEVELOPMENT" || isRelationshipSupport ? "Description *" : "Notes"}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                multiline
                rows={3}
                fullWidth
                size="small"
                placeholder="What happened? Key discussion points, next steps…"
              />
            )}
            {needsOutcome && (
              <TextField
                label="Outcome/Learning *"
                value={outcomeNotes}
                onChange={(e) => setOutcomeNotes(e.target.value)}
                multiline
                rows={2}
                fullWidth
                size="small"
                placeholder="What did you get out of it?"
              />
            )}
          </Box>
        )}

        {activeTab === "nextAction" && !hidesNextAction && (
          <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
            <TextField
              label="Next Action *"
              value={nextActionText}
              onChange={(e) => setNextActionText(e.target.value)}
              fullWidth
              size="small"
              placeholder="e.g. Call to confirm demo date"
            />
            <MobileDateTimePicker
              label="Next Action Due Date *"
              value={nextActionDueDate ? dayjs(nextActionDueDate) : null}
              onChange={(newValue) => setNextActionDueDate(newValue ? newValue.toISOString() : "")}
              slotProps={{ textField: { fullWidth: true, size: "small" }, toolbar: DATE_TIME_TOOLBAR }}
            />
            <TextField
              select
              label="Assign Next Action To"
              value={nextActionOwnerId}
              onChange={(e) => setNextActionOwnerId(e.target.value)}
              fullWidth
              size="small"
              slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
            >
              <MenuItem value="">Me (default)</MenuItem>
              {users.map((u) => (
                <MenuItem key={u.id} value={u.id}>{u.display_name}</MenuItem>
              ))}
            </TextField>
          </Box>
        )}
      </Box>
    </FormModal>

    {/* BR-ACT-11: shown in place of Log Activity. Cancel goes back to it;
        once closed, both are done. */}
    <CloseReminderModal
      isOpen={isOpen && !!closingReminders}
      onClose={() => setClosingReminders(null)}
      reminder={closingReminders?.length === 1 ? closingReminders[0] : null}
      closeChoices={closingReminders && closingReminders.length > 1 ? closingReminders : undefined}
      loggedForUserId={loggedForUserId !== currentUserId ? loggedForUserId : undefined}
      initial={{ activity_type: activityType, activity_date: activityDate, notes: notes.trim() }}
      onCompleted={() => {
        setClosingReminders(null);
        onCreated?.();
        onClose();
      }}
    />
    </>
  );
}
