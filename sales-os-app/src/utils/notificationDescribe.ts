import type { NotificationResponse } from "../types/api-aliases";
import { formatPlanningPeriod } from "./formatter";
import { marketingLeadRef } from "./marketingLeadMilestone";

// Shared by NotificationBell.tsx (dropdown) and UrgentNotificationDialog.tsx
// (interrupting popup) so both render identical copy for the same
// notification -- UrgentNotificationDialog previously hardcoded its own
// IndiaMART-only copy and never got a MANAGER_NOTE_ADDED case when that type
// gained urgent support (2026-09-08).
export function describeNotification(n: NotificationResponse): string {
  const who = n.actor.display_name;
  if (n.type === "MARKETING_LEAD_ASSIGNED") {
    // A marketing lead has no name/title of its own (unlike an Opportunity),
    // so a reassigned-then-reassigned-back lead produces two notifications
    // that otherwise read as identical events ("assigned you a marketing
    // lead") -- weeks later there's no way to tell they're the same lead,
    // not two different ones, or notice the system silently reused an id.
    // entity_id is the same underlying marketing_lead row across all its
    // notifications -- marketingLeadRef shows consistently everywhere a
    // lead appears (this bell, the queue cards, the Marketing User's own
    // list), letting it visually recur without a backend lookup (Basheer,
    // 2026-09-03: keep this simple, don't build a live-status enrichment).
    return `${who} assigned you marketing lead ${marketingLeadRef(n.entity_id)}`;
  }
  if (n.type === "MARKETING_LEAD_COMMENT_ADDED") {
    return `${who} commented on marketing lead ${marketingLeadRef(n.entity_id)}`;
  }
  if (n.type === "MANAGER_NOTE_ADDED") {
    return n.is_urgent
      ? `${who} left you an urgent manager note`
      : `${who} left you a manager note`;
  }
  if (n.type === "ACTIVITY_COMMENT_ADDED") {
    // Always non-urgent (Activity-Comment-Implementation-Plan.md) -- no
    // is_urgent branch, unlike MANAGER_NOTE_ADDED above.
    return `${who} commented on an activity`;
  }
  if (n.type === "WORK_HANDED_OVER") {
    // Hand Over Work: one line for the whole hand-over, naming the doer and
    // the giver (D17); the click opens the receiver's "what was handed to
    // you" list.
    return n.entity_user_name
      ? `${who} handed ${n.entity_user_name}'s work over to you`
      : `${who} handed work over to you`;
  }
  if (n.type === "TARGET_PLAN_SUBMITTED" || n.type === "TARGET_PLAN_APPROVED" || n.type === "TARGET_PLAN_REJECTED") {
    // Who and which quarter only -- the plan itself is on the screen the
    // click opens (Annual Target Planning D18-D21; Basheer, 2026-10-25).
    const quarter = n.plan_period ? ` for ${formatPlanningPeriod(n.plan_period)}` : "";
    if (n.type === "TARGET_PLAN_SUBMITTED") return `${who} submitted a plan${quarter}`;
    return `${who} ${n.type === "TARGET_PLAN_APPROVED" ? "approved" : "rejected"} your plan${quarter}`;
  }
  if (n.type === "PERSON_TARGET_SET" || n.type === "PERSON_TARGET_CHANGED" || n.type === "PERSON_TARGET_REMOVED") {
    // Brand Targets per Person D28: who and which quarter, never the amount.
    // A removed target is deleted, so it has no quarter to name.
    if (n.type === "PERSON_TARGET_REMOVED") return `${who} removed your target`;
    const quarter = n.plan_period ? ` for ${formatPlanningPeriod(n.plan_period)}` : "";
    return `${who} ${n.type === "PERSON_TARGET_SET" ? "set" : "changed"} your target${quarter}`;
  }
  const what = n.opportunity_name ?? "an Opportunity";
  if (n.type === "GATE_OVERRIDE_NAMED") {
    return `${who} named you as approving manager for ${what}`;
  }
  if (n.type === "SPLIT_ADDED") {
    return `${who} added you to the revenue split on ${what}`;
  }
  return `${who} assigned you ${what}`;
}
