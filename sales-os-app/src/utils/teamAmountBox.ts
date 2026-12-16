// Who gets the "My team" box in the Plan & Coverage pop-up (Target Plan Fixes D2).
// Admin and General Manager never set a "My team" amount: their managers'
// figures already count separately, and the server refuses one from them.
// Kept as its own function so the rule can be checked without opening the
// pop-up. The role comes first on purpose: the team figures the pop-up reads
// may already be loaded by the screen behind it even for a role that is not
// meant to ask for them, so "has reports" alone must never decide.
export const NO_TEAM_AMOUNT_ROLES = new Set(["Admin", "General Manager"]);

export function showsTeamAmountBox(
  roleName: string | undefined,
  hasReports: boolean,
  existingTeamAmount: string | null | undefined,
): boolean {
  if (roleName && NO_TEAM_AMOUNT_ROLES.has(roleName)) return false;
  return hasReports || existingTeamAmount != null;
}
