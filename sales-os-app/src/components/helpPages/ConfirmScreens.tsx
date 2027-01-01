import { Button, Dialog, DialogActions, DialogContent, DialogTitle, Typography } from "@mui/material";
import { screenName } from "./shared";

/** Names the screens before a question on several of them is changed. */
export default function ConfirmScreens({
  open,
  screens,
  removed = [],
  action,
  onConfirm,
  onCancel,
}: {
  open: boolean;
  /** Kept while the box closes, so its text doesn't vanish. */
  screens: string[];
  removed?: string[];
  action: string;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  return (
    <Dialog open={open} onClose={onCancel} maxWidth="xs" fullWidth>
      <DialogTitle>
        This question {removed.length ? "affects" : "is on"} {screens.length} screens
      </DialogTitle>
      <DialogContent>
        <Typography variant="body2">{action} changes it on all of them:</Typography>
        <ul>
          {screens.map((id) => (
            <Typography component="li" variant="body2" key={id}>{screenName(id)}
              {removed.includes(id) && " (being removed)"}
            </Typography>
          ))}
        </ul>
      </DialogContent>
      <DialogActions>
        <Button color="inherit" onClick={onCancel}>Cancel</Button>
        <Button variant="contained" onClick={onConfirm}>{action}</Button>
      </DialogActions>
    </Dialog>
  );
}
