import { Button, Dialog, DialogActions, DialogContent, DialogTitle, Typography } from "@mui/material";
import { screenName } from "./shared";

/** Names the screens before a question on several of them is changed. */
export default function ConfirmScreens({
  screens,
  removed = [],
  action,
  onConfirm,
  onCancel,
}: {
  screens: string[] | null;
  removed?: string[];
  action: string;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  return (
    <Dialog open={screens !== null} onClose={onCancel} maxWidth="xs" fullWidth>
      <DialogTitle>
        This question {removed.length ? "affects" : "is on"} {screens?.length} screens
      </DialogTitle>
      <DialogContent>
        <Typography variant="body2">{action} changes it on all of them:</Typography>
        <ul>
          {screens?.map((id) => (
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
