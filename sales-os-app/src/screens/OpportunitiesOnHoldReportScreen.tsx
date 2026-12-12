import { useQuery } from "@tanstack/react-query";
import { Box } from "@mui/material";
import { LoadingOrEmpty } from "../components/ReportingUI";
import { getOpportunitiesOnHold } from "../services/reporting";
import { formatDate } from "../utils/dates";
import { shadows } from "../theme/shadows";

export default function OpportunitiesOnHoldReportScreen({
  onSelectOpportunity,
}: {
  onSelectOpportunity?: (opportunity: { id: string; name: string }) => void;
}) {
  const query = useQuery({
    queryKey: ["reporting", "opportunities-on-hold"],
    queryFn: () => getOpportunitiesOnHold(),
  });

  const rows = query.data?.rows ?? [];

  return (
    <Box sx={{ flex: 1, overflowY: "auto", bgcolor: "background.default", px: 2, pb: 2, pt: 2 }}>
      <LoadingOrEmpty
        isLoading={query.isLoading}
        isError={query.isError}
        isEmpty={rows.length === 0}
        emptyText="No opportunities are currently On Hold."
        errorText="Couldn't load opportunities on hold."
        onRetry={() => query.refetch()}
      />
      {rows.length > 0 && (
        <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5 }}>
          {rows.map((row) => (
            <Box
              key={row.opportunity_id}
              onClick={onSelectOpportunity ? () => onSelectOpportunity({ id: row.opportunity_id, name: row.opportunity_name }) : undefined}
              sx={{
                bgcolor: "common.white",
                borderRadius: "1rem",
                boxShadow: shadows.sm,
                border: "1px solid",
                borderColor: "gray.100",
                p: 2,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 1,
                cursor: onSelectOpportunity ? "pointer" : "default",
              }}
            >
              <Box sx={{ minWidth: 0 }}>
                <Box sx={{ typography: "body2", fontWeight: 700, color: "text.primary", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                  {row.opportunity_name}
                </Box>
                <Box sx={{ typography: "caption", color: "gray.500", mt: 0.25 }}>
                  {row.account_name} · {row.owner_name} · {row.stage_name}
                </Box>
                <Box sx={{ typography: "caption", color: "gray.500", mt: 0.25 }}>
                  Reason: {row.hold_reason ?? "—"}
                  {row.reactivation_date && ` · Reactivates ${formatDate(row.reactivation_date)}`}
                </Box>
              </Box>
              <Box
                sx={{
                  flexShrink: 0,
                  typography: "caption",
                  fontWeight: 900,
                  px: 1.25,
                  py: 0.5,
                  borderRadius: "0.5rem",
                  bgcolor: "report.waitingBg",
                  color: "report.waiting",
                }}
              >
                {row.days_on_hold}d on hold
              </Box>
            </Box>
          ))}
        </Box>
      )}
    </Box>
  );
}
