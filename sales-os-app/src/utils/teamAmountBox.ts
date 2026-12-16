// Who gets the "My team" box in the Plan & Coverage pop-up (Target Plan Fixes D2).
// Admin and General Manager never set a "My team" amount: their managers'
// figures already count separately, and the server refuses one from them.
// Kept as its own function so the rule can be checked without opening the
// pop-up. The role comes first on purpose: the pop-up reads the General
// Manager's team figures too (for "left for you"), and the screen behind it
// may have loaded them for Admin, so "has reports" alone must never decide.
const NO_TEAM_AMOUNT_ROLES = new Set(["Admin", "General Manager"]);

export function showsTeamAmountBox(
  roleName: string | undefined,
  hasReports: boolean,
  existingTeamAmount: string | null | undefined,
): boolean {
  if (roleName && NO_TEAM_AMOUNT_ROLES.has(roleName)) return false;
  return hasReports || existingTeamAmount != null;
}
