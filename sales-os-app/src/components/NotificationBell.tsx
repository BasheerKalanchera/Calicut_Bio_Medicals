import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Badge, Box, IconButton, List, ListItemButton, ListItemText, Popover, Typography } from "@mui/material";
import { getUnreadCount, listNotifications, markNotificationRead } from "../services/notifications";
import type { NotificationResponse } from "../types/api-aliases";
import type { TargetPlanFocus } from "../types/targetPlanning";
import { describeNotification } from "../utils/notificationDescribe";
import { shadows } from "../theme/shadows";
import ReceivedHandoverDialog from "./ReceivedHandoverDialog";
import { formatDateTime } from "../utils/dates";

export default function NotificationBell({
  onSelectOpportunity,
  onSelectAccount,
  onSelectMarketingLead,
  onSelectTargetPlan,
}: {
  // detailTab lets MANAGER_NOTE_ADDED land straight on the Opportunity's
  // Activity tab (DemoApp's handleSelectOpportunity already supports this
  // second param -- OPPORTUNITY_ASSIGNED/GATE_OVERRIDE_NAMED just never
  // needed it before).
  onSelectOpportunity: (
    opportunity: { id: string; name: string },
    detailTab?: string,
    customer360Tab?: string,
    highlightActivityId?: string,
  ) => void;
  // Only used by MANAGER_NOTE_ADDED when the note is Account-only (no
  // opportunity_id) -- every other notification type navigates via
  // onSelectOpportunity instead.
  onSelectAccount: (account: { id: string; name: string }, initialTab?: string, highlightActivityId?: string) => void;
  // Marketing leads have no per-item detail screen (unlike Opportunity) --
  // there's nothing to select, just the queue itself to open.
  onSelectMarketingLead: () => void;
  // Plan submitted / approved / rejected: opens Target & Coverage Planning
  // on that plan's quarter and SBU, its row open (Annual Target Planning D21).
  // Also a person's target set / changed / removed: opens My Targets (D28).
  onSelectTargetPlan: (focus: TargetPlanFocus) => void;
}) {
  const [anchorEl, setAnchorEl] = useState<HTMLElement | null>(null);
  const [handoverListOpen, setHandoverListOpen] = useState(false);
  const queryClient = useQueryClient();
  const open = Boolean(anchorEl);

  // Polled independently of window focus refetch (already on by default,
  // see main.tsx's QueryClient) so an assignment made mid-session lights up
  // the badge without requiring a fresh login -- this is the reason it can't
  // live inside LoginRemindersDialog (justLoggedIn-gated, one-shot).
  const { data: countData } = useQuery({
    queryKey: ["notifications", "unread-count"],
    queryFn: getUnreadCount,
    refetchInterval: 60_000,
  });
  const unreadCount = countData?.unread_count ?? 0;

  const { data: notifications = [] } = useQuery({
    queryKey: ["notifications", "list"],
    queryFn: () => listNotifications(20),
    enabled: open,
  });

  function handleSelect(n: NotificationResponse) {
    setAnchorEl(null);
    if (n.entity_type === "marketing_lead") {
      // Covers both MARKETING_LEAD_ASSIGNED and MARKETING_LEAD_COMMENT_ADDED
      // (docs/Lead-Followup-Comments-Implementation-Plan.md) -- no per-lead
      // detail screen to open either way. GET /marketing-leads (fired by
      // the queue screen) bulk-marks every unread notification with this
      // entity_type read on view (mark_read_for_type), same read-receipt
      // idea as opening an Opportunity below.
      onSelectMarketingLead();
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ["notifications", "unread-count"] });
        queryClient.invalidateQueries({ queryKey: ["notifications", "list"] });
      }, 500);
      return;
    }
    if (n.entity_type === "user_profile") {
      // WORK_HANDED_OVER (Hand Over Work D7/D14): entity_id is the giver. No
      // detail screen to piggyback a read receipt on, so mark it explicitly,
      // then open the read-only list of what was handed over.
      markNotificationRead("user_profile", n.entity_id);
      setHandoverListOpen(true);
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ["notifications", "unread-count"] });
        queryClient.invalidateQueries({ queryKey: ["notifications", "list"] });
      }, 500);
      return;
    }
    if (n.entity_type === "target_plan") {
      // No GET-by-id route opens a plan, so mark it read explicitly, as for
      // activity below. A plan deleted since has no quarter: just mark it.
      markNotificationRead("target_plan", n.entity_id);
      if (n.plan_period && n.plan_sbu_id) {
        // Submitted goes to the manager, approved/rejected to the plan's owner:
        // the screen opens the tab that holds the plan (Tabs plan D5, D7).
        onSelectTargetPlan({
          period: n.plan_period,
          sbuId: n.plan_sbu_id,
          planId: n.entity_id,
          kind: n.type === "TARGET_PLAN_SUBMITTED" ? "submitted" : "decided",
        });
      }
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ["notifications", "unread-count"] });
        queryClient.invalidateQueries({ queryKey: ["notifications", "list"] });
      }, 500);
      return;
    }
    if (n.entity_type === "person_quarter_target") {
      // Brand Targets per Person D28: set / changed / removed. Opens My Targets
      // on that quarter; a removed target is gone, so it has no quarter or SBU
      // and the screen opens on the current quarter. No GET-by-id route to
      // piggyback a read receipt on, so mark it explicitly.
      markNotificationRead("person_quarter_target", n.entity_id);
      onSelectTargetPlan({
        period: n.plan_period ?? null,
        sbuId: n.plan_sbu_id ?? null,
        planId: n.entity_id,
        kind: "target",
      });
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ["notifications", "unread-count"] });
        queryClient.invalidateQueries({ queryKey: ["notifications", "list"] });
      }, 500);
      return;
    }
    if (n.entity_type === "activity") {
      // Both MANAGER_NOTE_ADDED and ACTIVITY_COMMENT_ADDED (docs/Activity-
      // Comment-Implementation-Plan.md) share this branch -- entity_id here
      // is the Activity id, not an Opportunity id, so unlike every type
      // below it has no detail screen of its own. Navigate via
      // opportunity_id when the note is tied to a deal, else account_id. No
      // GET-by-id route to piggyback a read receipt on, so mark it
      // explicitly.
      markNotificationRead("activity", n.entity_id);
      if (n.opportunity_id) {
        onSelectOpportunity(
          { id: n.opportunity_id, name: n.opportunity_name ?? "Opportunity" },
          "activity",
          undefined,
          n.entity_id,
        );
      } else if (n.account_id) {
        onSelectAccount({ id: n.account_id, name: n.account_name ?? "Account" }, "activity", n.entity_id);
      }
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ["notifications", "unread-count"] });
        queryClient.invalidateQueries({ queryKey: ["notifications", "list"] });
      }, 500);
      return;
    }
    // GET /opportunities/{id} (fired by whatever screen this opens) marks the
    // notification read server-side -- refetch shortly after so the badge
    // and dropdown catch up instead of waiting for the next 60s poll.
    onSelectOpportunity({ id: n.entity_id, name: n.opportunity_name ?? "Opportunity" });
    // Not ["notifications"] -- that would also sweep up urgent-unread by
    // prefix match, which can pop UrgentNotificationDialog back up over
    // this navigation if 2+ urgent items were outstanding (see that
    // component's matching comment). urgent-unread refreshes on its own
    // 60s refetchInterval instead.
    setTimeout(() => {
      queryClient.invalidateQueries({ queryKey: ["notifications", "unread-count"] });
      queryClient.invalidateQueries({ queryKey: ["notifications", "list"] });
    }, 500);
  }

  return (
    <>
      <IconButton
        onClick={(e) => setAnchorEl(e.currentTarget)}
        aria-label="Notifications"
        sx={{ width: 40, height: 40, flexShrink: 0, borderRadius: "0.75rem", bgcolor: "gray.50", color: "gray.600", "&:hover": { bgcolor: "gray.100" }, boxShadow: shadows.sm }}
      >
        {/* right: 3 — the bell is drawn narrower than its emoji box, so the dot moves in onto it */}
        <Badge variant="dot" color="error" invisible={unreadCount === 0} slotProps={{ badge: { sx: { right: 3 } } }}>
          {/* lineHeight 1: the box is the bell's own height, so the dot sits on the bell, not above it */}
          <Box component="span" sx={{ typography: "lead", lineHeight: 1 }}>🔔</Box>
        </Badge>
      </IconButton>

      <Popover
        open={open}
        anchorEl={anchorEl}
        onClose={() => setAnchorEl(null)}
        anchorOrigin={{ vertical: "bottom", horizontal: "right" }}
        transformOrigin={{ vertical: "top", horizontal: "right" }}
        // Phone: the list takes the Popover's full width; the Popover keeps
        // its own edge margin each side.
        slotProps={{ paper: { sx: { width: { xs: "100%", sm: "auto" } } } }}
      >
        <Box sx={{ width: { xs: "100%", sm: 380 }, maxHeight: 420, overflowY: "auto" }}>
          <Typography sx={{ px: 2, py: 1.5, typography: "body2", fontWeight: 800, borderBottom: 1, borderColor: "gray.100" }}>
            Notifications
          </Typography>
          {notifications.length === 0 ? (
            <Typography sx={{ px: 2, py: 3, typography: "body3", color: "gray.400", textAlign: "center" }}>
              Nothing yet.
            </Typography>
          ) : (
            <List disablePadding>
              {notifications.map((n) => (
                <ListItemButton
                  key={n.id}
                  onClick={() => handleSelect(n)}
                  sx={{
                    alignItems: "flex-start",
                    borderBottom: 1,
                    borderColor: "gray.50",
                    bgcolor: n.read_at ? "transparent" : "blue.50",
                  }}
                >
                  <ListItemText
                    primary={describeNotification(n)}
                    secondary={
                      <>
                        {n.account_name && <>{n.account_name} · </>}
                        {formatDateTime(n.created_at)}
                        {n.is_urgent && !n.read_at && " · URGENT"}
                      </>
                    }
                    slotProps={{
                      primary: { sx: { typography: "body3", fontWeight: n.read_at ? 500 : 800 } },
                      secondary: {
                        sx: { typography: "caption2", color: n.is_urgent && !n.read_at ? "red.600" : "gray.400" },
                      },
                    }}
                  />
                </ListItemButton>
              ))}
            </List>
          )}
        </Box>
      </Popover>

      <ReceivedHandoverDialog isOpen={handoverListOpen} onClose={() => setHandoverListOpen(false)} />
    </>
  );
}
