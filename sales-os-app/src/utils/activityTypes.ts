// The icon and colours of each activity type, in one place (D9 of
// docs/Activity-Type-Table-Implementation-Plan.md). Names and rules come from
// the server (activity_type_ref).
// bg/color are theme colour names, for use in `sx`.
const ACTIVITY_TYPE_STYLES: Record<string, { icon: string; bg: string; color: string }> = {
  VISIT: { icon: "🏥", bg: "violet.50", color: "violet.700" },
  CALL: { icon: "📞", bg: "blue.50", color: "blue.700" },
  EMAIL: { icon: "✉️", bg: "sky.50", color: "sky.700" },
  MEETING: { icon: "🤝", bg: "emerald.50", color: "emerald.700" },
  NOTE: { icon: "📝", bg: "amber.50", color: "amber.700" },
  MANAGER_NOTE: { icon: "📋", bg: "gray.100", color: "gray.600" },
  // BR-ACT-09: Sales Development Activities — no Account required, no
  // mandatory next action. See docs/Business-Rules.md.
  CONFERENCE_EXPO: { icon: "🎪", bg: "fuchsia.50", color: "fuchsia.700" },
  OEM_PRODUCT_TRAINING: { icon: "🎓", bg: "orange.50", color: "orange.700" },
  CERTIFICATION: { icon: "📜", bg: "green.50", color: "green.700" },
  SALES_TRAINING: { icon: "📚", bg: "indigo.50", color: "indigo.700" },
  SEMINAR_TRADE_SHOW: { icon: "🗣️", bg: "red.50", color: "red.700" },
  OTHER_DEVELOPMENT: { icon: "🌱", bg: "lime.50", color: "lime.700" },
  // BR-ACT-10: cross-SBU informal help on an Opportunity the logger has no
  // standing access to. See docs/Business-Rules.md.
  RELATIONSHIP_SUPPORT: { icon: "🤲", bg: "pink.50", color: "pink.700" },
};

// A type with no icon yet (one just added to the table) looks like a Note (D9).
export function getActivityTypeStyle(code: string) {
  return ACTIVITY_TYPE_STYLES[code] ?? ACTIVITY_TYPE_STYLES.NOTE;
}
