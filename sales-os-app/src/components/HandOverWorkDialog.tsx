import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Alert,
  Box,
  Button,
  Checkbox,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  FormControlLabel,
  FormLabel,
  MenuItem,
  Radio,
  RadioGroup,
  TextField,
  Typography,
} from "@mui/material";
import FormModal from "./FormModal";
import { SilentModalError } from "../lib/formErrors";
import { getUserBlastRadius, handOverWork } from "../services/masterData";
import type { HandoverRequest, HandoverResult, UserBlastRadius, UserListResponse } from "../types/api-aliases";

type CustomerChoice = HandoverRequest["customer_next_actions"];

const LEVEL_LABEL: Record<string, string> = {
  opportunity: "Opportunity",
  project: "Project",
  customer: "Customer",
};

function plural(n: number, one: string, many: string) {
  return `${n} ${n === 1 ? one : many}`;
}

// Hand Over Work (docs/Hand-Over-Work-Implementation-Plan.md): moves a person's
// open work to another active person in one all-or-nothing step. Step one is
// the form; once the server has moved the work it shows what moved and the
// places where the receiver already had an open next action (D6).
export default function HandOverWorkDialog({
  isOpen,
  onClose,
  fromUser,
  users,
}: {
  isOpen: boolean;
  onClose: () => void;
  fromUser: UserListResponse | null;
  users: UserListResponse[];
}) {
  // Mounted only while open, so every opening starts with a clean form and
  // fresh counts.
  if (!isOpen || !fromUser) return null;
  return <HandOverWorkForm key={fromUser.id} onClose={onClose} fromUser={fromUser} users={users} />;
}

function HandOverWorkForm({
  onClose,
  fromUser,
  users,
}: {
  onClose: () => void;
  fromUser: UserListResponse;
  users: UserListResponse[];
}) {
  const queryClient = useQueryClient();
  const { data: radius = null, isError: radiusFailed } = useQuery<UserBlastRadius>({
    queryKey: ["users", "blast-radius", fromUser.id],
    queryFn: () => getUserBlastRadius(fromUser.id),
    staleTime: 0,
    gcTime: 0,
  });
  const radiusError = radiusFailed ? "Couldn't check this person's current work — try again." : null;
  const [toUserId, setToUserId] = useState("");
  const [includeOpportunities, setIncludeOpportunities] = useState(true);
  const [includeProjects, setIncludeProjects] = useState(true);
  const [includeLeads, setIncludeLeads] = useState(true);
  const [customerChoice, setCustomerChoice] = useState<CustomerChoice>("all");
  const [result, setResult] = useState<HandoverResult | null>(null);

  // A Marketing User can never receive work, and an inactive person can't
  // either (the server refuses both; they are left out of the list here).
  const receivers = users.filter(
    (u) => u.id !== fromUser.id && u.is_active !== false && u.role_name !== "Marketing User",
  );

  const customerOverdue = radius?.customer_overdue_next_action_count ?? 0;
  const customerNotYetDue = radius?.customer_not_yet_due_next_action_count ?? 0;
  const customerCount =
    customerChoice === "all"
      ? customerOverdue + customerNotYetDue
      : customerChoice === "overdue"
        ? customerOverdue
        : customerChoice === "not_yet_due"
          ? customerNotYetDue
          : 0;

  const summary: string[] = [];
  if (radius) {
    if (includeOpportunities) {
      summary.push(plural(radius.open_opportunity_count, "open Opportunity", "open Opportunities"));
      summary.push(plural(radius.opportunity_next_action_count, "next action on Opportunities", "next actions on Opportunities"));
    }
    if (includeProjects) {
      summary.push(plural(radius.open_project_count, "open project", "open projects"));
      summary.push(plural(radius.project_next_action_count, "next action on projects", "next actions on projects"));
    }
    if (includeLeads) summary.push(plural(radius.open_marketing_lead_count, "open marketing lead", "open marketing leads"));
    if (customerChoice !== "none") summary.push(plural(customerCount, "customer-level next action", "customer-level next actions"));
  }

  const handleSubmit = async () => {
    if (!toUserId) throw new Error("Choose who the work goes to.");
    const done = await handOverWork(fromUser.id, {
      to_user_id: toUserId,
      include_opportunities: includeOpportunities,
      include_projects: includeProjects,
      include_marketing_leads: includeLeads,
      customer_next_actions: customerChoice,
    });
    // The work now sits with someone else, so any screen showing it is stale.
    queryClient.invalidateQueries();
    setResult(done);
    // Keeps the form from closing; the result view below takes over.
    throw new SilentModalError();
  };

  const toName = users.find((u) => u.id === toUserId)?.display_name ?? "the receiver";

  return (
    <>
      <FormModal
        isOpen={result === null}
        onClose={onClose}
        title={`Hand over work from "${fromUser.display_name}"`}
        onSubmit={handleSubmit}
        submitLabel="Move"
        submitDisabled={radius === null}
      >
        {radiusError ? (
          <Alert severity="error">{radiusError}</Alert>
        ) : radius === null ? (
          <Typography color="text.secondary">Checking current work…</Typography>
        ) : (
          <>
            <TextField
              select
              label="Hand over to *"
              value={toUserId}
              onChange={(e) => setToUserId(e.target.value)}
              fullWidth
              size="small"
              slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
            >
              <MenuItem value="">Select a person</MenuItem>
              {receivers.map((u) => (
                <MenuItem key={u.id} value={u.id}>
                  {u.display_name} · {u.role_name}
                </MenuItem>
              ))}
            </TextField>

            <Box sx={{ display: "flex", flexDirection: "column" }}>
              <FormControlLabel
                control={<Checkbox checked={includeOpportunities} onChange={(e) => setIncludeOpportunities(e.target.checked)} />}
                label={`Open Opportunities (${radius.open_opportunity_count}), with their next actions (${radius.opportunity_next_action_count})`}
              />
              <FormControlLabel
                control={<Checkbox checked={includeProjects} onChange={(e) => setIncludeProjects(e.target.checked)} />}
                label={`Open projects (${radius.open_project_count}), with their next actions (${radius.project_next_action_count})`}
              />
              <FormControlLabel
                control={<Checkbox checked={includeLeads} onChange={(e) => setIncludeLeads(e.target.checked)} />}
                label={`Open marketing leads (${radius.open_marketing_lead_count})`}
              />
            </Box>

            <FormControl>
              <FormLabel>Customer-level next actions</FormLabel>
              <RadioGroup value={customerChoice} onChange={(e) => setCustomerChoice(e.target.value as CustomerChoice)}>
                <FormControlLabel value="all" control={<Radio />} label={`All (${customerOverdue + customerNotYetDue})`} />
                <FormControlLabel value="overdue" control={<Radio />} label={`Only overdue (${customerOverdue})`} />
                <FormControlLabel value="not_yet_due" control={<Radio />} label={`Only not yet due (${customerNotYetDue})`} />
                <FormControlLabel value="none" control={<Radio />} label="None — they stay with this person" />
              </RadioGroup>
            </FormControl>

            <Alert severity="info">
              <Typography variant="body2" sx={{ fontWeight: 700 }}>
                This will move to {toUserId ? toName : "the receiver"}:
              </Typography>
              {summary.length === 0 ? (
                <Typography variant="body2">Nothing is ticked.</Typography>
              ) : (
                <Box component="ul" sx={{ m: 0, pl: 2.5 }}>
                  {summary.map((line) => (
                    <li key={line}>
                      <Typography variant="body2">{line}</Typography>
                    </li>
                  ))}
                </Box>
              )}
              <Typography variant="body2" sx={{ mt: 1 }}>
                Won or Lost Opportunities and completed projects stay where they are. It is all or nothing.
              </Typography>
            </Alert>
          </>
        )}
      </FormModal>

      <Dialog open={result !== null} onClose={onClose} fullWidth maxWidth="sm">
        <DialogTitle component="h3">Work handed over to {toName}</DialogTitle>
        <DialogContent>
          {result && (
            <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5, pt: 0.5 }}>
              <Typography>
                Moved {plural(result.opportunity_count, "Opportunity", "Opportunities")},{" "}
                {plural(result.project_count, "project", "projects")},{" "}
                {plural(result.marketing_lead_count, "marketing lead", "marketing leads")} and{" "}
                {plural(result.next_action_count, "next action", "next actions")}.
              </Typography>
              {result.clashes.length > 0 ? (
                <Alert severity="warning">
                  <Typography variant="body2" sx={{ fontWeight: 700 }}>
                    {toName} already had an open next action at these places, so now has two each:
                  </Typography>
                  <Box component="ul" sx={{ m: 0, pl: 2.5 }}>
                    {result.clashes.map((c) => (
                      <li key={`${c.level}-${c.target_id}`}>
                        <Typography variant="body2">
                          {LEVEL_LABEL[c.level] ?? c.level}: {c.target_name}
                        </Typography>
                      </li>
                    ))}
                  </Box>
                </Alert>
              ) : (
                <Typography color="text.secondary">No clashes with {toName}'s existing next actions.</Typography>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button variant="contained" onClick={onClose}>
            Close
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
}
