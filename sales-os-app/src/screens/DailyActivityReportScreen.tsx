import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Alert, Box, Button, MenuItem, TextField } from "@mui/material";
import dayjs, { Dayjs } from "dayjs";
import { listActivityReport } from "../services/activities";
import { listRepUsers } from "../services/masterData";
import { getActivityTypeStyle } from "../utils/activityTypes";
import { shadows } from "../theme/shadows";
import type { ActivityReportRow } from "../types/api-aliases";
import { formatTime } from "../utils/dates";
import { DateBox } from "../components/DateBox";

const PAGE_SIZE = 100;

interface UserOption { id: string; display_name: string }

function ReportRow({
  row,
  onSelectAccount,
  onSelectOpportunity,
}: {
  row: ActivityReportRow;
  onSelectAccount?: (account: { id: string; name: string }) => void;
  onSelectOpportunity?: (opportunity: { id: string; name: string }) => void;
}) {
  const cfg = getActivityTypeStyle(row.activity_type);

  return (
    <Box sx={{ bgcolor: "common.white", borderRadius: "1rem", boxShadow: shadows.sm, border: "1px solid", borderColor: "gray.100", p: 2, display: "flex", gap: "0.75rem" }}>
      <Box
        sx={{
          width: 32, height: 32, borderRadius: "0.75rem", display: "flex", alignItems: "center",
          justifyContent: "center", typography: "body2", bgcolor: cfg.bg, color: cfg.color, flexShrink: 0,
        }}
      >
        {cfg.icon}
      </Box>

      <Box sx={{ flex: 1, minWidth: 0 }}>
        <Box sx={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 1, mb: 0.25 }}>
          <Box
            component="span"
            sx={{
              typography: "tiny", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em",
              px: 1, py: 0.25, borderRadius: "0.375rem", bgcolor: cfg.bg, color: cfg.color,
            }}
          >
            {row.activity_type_label}
          </Box>
          <Box component="span" sx={{ typography: "tiny", color: "gray.400" }}>{formatTime(row.activity_date)}</Box>
        </Box>

        <Box sx={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 0.75, typography: "caption2", color: "gray.500", fontWeight: 500, mb: 0.5 }}>
          {/* BR-ACT-09: the six Sales Development Activity types are
              deliberately unattached -- row.account is genuinely null here,
              not just a type technicality. */}
          {row.account ? (
            <Box
              component="span"
              onClick={onSelectAccount ? () => onSelectAccount(row.account!) : undefined}
              sx={onSelectAccount ? { color: "primary.main", cursor: "pointer", "&:hover": { textDecoration: "underline" } } : { color: "inherit" }}
            >
              {row.account.name}
            </Box>
          ) : (
            <Box component="span" sx={{ color: "gray.400" }}>—</Box>
          )}
          {row.opportunity && (
            <>
              <Box component="span" sx={{ color: "gray.300" }}>•</Box>
              <Box
                component="span"
                onClick={() => onSelectOpportunity?.(row.opportunity!)}
                sx={{ color: "primary.main", cursor: "pointer", "&:hover": { textDecoration: "underline" } }}
              >
                {row.opportunity.name}
              </Box>
            </>
          )}
          {row.project && (
            <>
              <Box component="span" sx={{ color: "gray.300" }}>•</Box>
              <Box component="span" sx={{ px: 1, py: 0.25, borderRadius: "0.375rem", typography: "tiny", fontWeight: 700, bgcolor: "gray.100", color: "gray.600" }}>
                {row.project.name}
              </Box>
            </>
          )}
        </Box>

        <Box sx={{ typography: "tiny", fontWeight: 700, color: "gray.500", mb: (row.notes || row.outcome_notes) ? 0.5 : 0 }}>
          {/* row.user is who this is logged AGAINST (BR-ACT-04), not who wrote
              it -- see ActivityTimeline.tsx's matching comment. */}
          {row.created_by_user?.display_name ?? row.user.display_name}
        </Box>

        {/* Labels only shown when both notes and outcome_notes are present
            (Other Development, BR-ACT-09) -- that's the only case where two
            boxes need telling apart. Every other type has always had just
            one box, unlabeled, and stays that way. */}
        {row.notes && (
          <Box sx={{ typography: "caption", color: "gray.700", bgcolor: "background.default", borderRadius: "0.75rem", px: 1.5, py: 1, lineHeight: 1.625, whiteSpace: "pre-wrap", mb: row.outcome_notes ? 0.5 : 0 }}>
            {row.outcome_notes && (
              <Box component="span" sx={{ typography: "tiny", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: "gray.400" }}>
                Description:{" "}
              </Box>
            )}
            {row.notes}
          </Box>
        )}

        {row.outcome_notes && (
          <Box sx={{ typography: "caption", color: "gray.700", bgcolor: cfg.bg, borderRadius: "0.75rem", px: 1.5, py: 1, lineHeight: 1.625, whiteSpace: "pre-wrap" }}>
            {row.notes && (
              <Box component="span" sx={{ typography: "tiny", fontWeight: 900, textTransform: "uppercase", letterSpacing: "0.05em", color: cfg.color }}>
                Outcome/Learning:{" "}
              </Box>
            )}
            {row.outcome_notes}
          </Box>
        )}
      </Box>
    </Box>
  );
}

export default function DailyActivityReportScreen({
  onSelectAccount,
  onSelectOpportunity,
}: {
  onSelectAccount?: (account: { id: string; name: string }) => void;
  onSelectOpportunity?: (opportunity: { id: string; name: string }) => void;
}) {
  const [reportDate, setReportDate] = useState<Dayjs>(dayjs());
  const [userFilter, setUserFilter] = useState<string>("");
  const [page, setPage] = useState(1);

  const { data: users = [] } = useQuery({
    queryKey: ["users", "reps", "scoped"],
    queryFn: async () => (await listRepUsers()) as UserOption[],
    staleTime: Infinity,
  });

  const dateKey = reportDate.format("YYYY-MM-DD");

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["activityReport", dateKey, userFilter, page],
    queryFn: () =>
      listActivityReport({ report_date: dateKey, user_id: userFilter || undefined, page, page_size: PAGE_SIZE }),
  });

  const rows = data?.items ?? [];
  const total = data?.total ?? 0;
  const totalPages = data?.total_pages ?? 1;
  const first = (page - 1) * PAGE_SIZE + 1;
  const countLabel =
    totalPages > 1
      ? `${first}–${first + rows.length - 1} of ${total} entries`
      : total === 1 ? "1 entry" : `${total} entries`;

  return (
    <Box sx={{ flex: 1, overflow: "hidden", display: "flex", flexDirection: "column", bgcolor: "background.default" }}>
      <Box sx={{ px: 2, pt: 2, pb: 1, bgcolor: "background.default", flexShrink: 0, display: "flex", gap: 1 }}>
        <DateBox
          label="Date"
          value={dateKey}
          onChange={(v) => {
            if (!v) return;
            setReportDate(dayjs(v));
            setPage(1);
          }}
          // The report is always for one day, so there is no Clear.
          clearable={false}
          sx={{ flex: 1 }}
        />
        <TextField
          select
          label="Team Member"
          value={userFilter}
          onChange={(e) => {
            setUserFilter(e.target.value);
            setPage(1);
          }}
          size="small"
          sx={{ flex: 1 }}
          slotProps={{ select: { displayEmpty: true }, inputLabel: { shrink: true } }}
        >
          <MenuItem value="">All Team Members</MenuItem>
          {users.map((u) => (
            <MenuItem key={u.id} value={u.id}>{u.display_name}</MenuItem>
          ))}
        </TextField>
      </Box>

      {/* outside the scrolling list, so the count stays in view */}
      {!isLoading && rows.length > 0 && (
        <Box sx={{ px: 2, py: 0.5, flexShrink: 0, typography: "body2", color: "gray.500", fontWeight: 700 }}>
          {countLabel}
        </Box>
      )}

      {/* keyed by page so Prev and Next start at the top */}
      <Box key={page} sx={{ flex: 1, overflowY: "auto", px: 2, pb: 2, pt: 1 }}>
        {isLoading && (
          <Box sx={{ display: "flex", alignItems: "center", justifyContent: "center", py: 6 }}>
            <Box sx={{ color: "gray.400", fontWeight: 700, typography: "body2" }}>Loading activity...</Box>
          </Box>
        )}

        {isError && (
          <Alert
            severity="error"
            action={<Button color="inherit" size="small" onClick={() => refetch()}>Retry</Button>}
            sx={{ mb: 2 }}
          >
            Couldn't load the activity report.
          </Alert>
        )}

        {!isLoading && !isError && rows.length === 0 && (
          <Box sx={{ textAlign: "center", py: 6, bgcolor: "common.white", borderRadius: "1.5rem", border: "2px dashed", borderColor: "gray.100", fontStyle: "italic", color: "gray.400" }}>
            No activity logged on this day.
          </Box>
        )}

        {!isLoading && rows.length > 0 && (
          <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5 }}>
            {rows.map((row) => (
              <ReportRow key={row.id} row={row} onSelectAccount={onSelectAccount} onSelectOpportunity={onSelectOpportunity} />
            ))}
            {totalPages > 1 && (
              <Box sx={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 1.5, mt: 1.5 }}>
                <Button size="small" onClick={() => setPage((p) => p - 1)} disabled={page === 1}>
                  Prev
                </Button>
                <Box sx={{ typography: "caption", color: "gray.500", fontWeight: 700 }}>
                  Page {page} of {totalPages}
                </Box>
                <Button size="small" onClick={() => setPage((p) => p + 1)} disabled={page >= totalPages}>
                  Next
                </Button>
              </Box>
            )}
          </Box>
        )}
      </Box>
    </Box>
  );
}
