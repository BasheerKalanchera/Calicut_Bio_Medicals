import { useQuery } from "@tanstack/react-query";
import { Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, Divider, Typography } from "@mui/material";
import { listReceivedHandovers } from "../services/masterData";
import type { HandoverItem } from "../types/api-aliases";

function formatDateTime(iso: string) {
  return new Date(iso).toLocaleString("en-IN", {
    day: "numeric", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit", hour12: true,
  });
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
}

function ItemList({ title, items }: { title: string; items: HandoverItem[] }) {
  if (items.length === 0) return null;
  return (
    <Box>
      <Typography variant="body2" sx={{ fontWeight: 700 }}>
        {title} ({items.length})
      </Typography>
      <Box component="ul" sx={{ m: 0, pl: 2.5 }}>
        {items.map((i) => (
          <li key={i.id}>
            <Typography variant="body2">{i.label}</Typography>
          </li>
        ))}
      </Box>
    </Box>
  );
}

// "What was handed to you" (Hand Over Work plan D14): read-only, newest first.
// Opened from the bell's "handed work over to you" line.
export default function ReceivedHandoverDialog({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  const { data: records = [], isLoading, isError } = useQuery({
    queryKey: ["work-handovers", "received"],
    queryFn: listReceivedHandovers,
    enabled: isOpen,
  });

  return (
    <Dialog open={isOpen} onClose={onClose} fullWidth maxWidth="sm">
      <DialogTitle component="h3">What was handed to you</DialogTitle>
      <DialogContent>
        {isLoading ? (
          <Typography color="text.secondary">Loading…</Typography>
        ) : isError ? (
          <Typography color="error">Couldn't load the list — try again.</Typography>
        ) : records.length === 0 ? (
          <Typography color="text.secondary">Nothing has been handed to you.</Typography>
        ) : (
          <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
            {records.map((r, index) => (
              <Box key={r.id} sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
                {index > 0 && <Divider />}
                <Typography sx={{ fontWeight: 700 }}>
                  From {r.from_user_name} · {formatDateTime(r.done_at)}
                </Typography>
                <ItemList title="Opportunities" items={r.items.opportunities} />
                <ItemList title="Projects" items={r.items.projects} />
                <ItemList title="Marketing leads" items={r.items.marketing_leads} />
                {r.items.next_actions.length > 0 && (
                  <Box>
                    <Typography variant="body2" sx={{ fontWeight: 700 }}>
                      Next actions ({r.items.next_actions.length})
                    </Typography>
                    <Box component="ul" sx={{ m: 0, pl: 2.5 }}>
                      {r.items.next_actions.map((a) => (
                        <li key={a.id}>
                          <Typography variant="body2">
                            {a.target_name} — {a.reminder_text} (due {formatDate(a.due_date)})
                          </Typography>
                        </li>
                      ))}
                    </Box>
                  </Box>
                )}
              </Box>
            ))}
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button variant="contained" onClick={onClose}>
          Close
        </Button>
      </DialogActions>
    </Dialog>
  );
}
