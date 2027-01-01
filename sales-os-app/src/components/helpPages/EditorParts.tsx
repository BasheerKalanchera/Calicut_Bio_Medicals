import type { ReactNode } from "react";
import { Alert, Box, Button, Typography } from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { CHANGED_SINCE, errorText } from "./shared";

export function Header({ title }: { title: string }) {
  return (
    <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
      <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
        {title}
      </Typography>
    </Box>
  );
}

export const FORMAT_HINT =
  "For bold, put two stars on each side: **+ Add**. For a bullet point, start the line with a dash and a space: - . For a numbered step, start the line with the number, a full stop and a space: 1. ";

/** A full-page editor: the fields scroll, Preview, Cancel and Save stay put. */
export default function EditorFrame({
  title,
  saving,
  error,
  onPreview,
  onCancel,
  onSave,
  children,
}: {
  title: string;
  saving: boolean;
  error: unknown;
  onPreview: () => void;
  onCancel: () => void;
  onSave: () => void;
  children: ReactNode;
}) {
  const message = errorText(error);
  return (
    <>
      <Header title={title} />
      {/* Locked while saving: anything typed then would be lost when the page closes. */}
      <Box component="fieldset" disabled={saving} sx={{ border: 0, m: 0, minWidth: 0, flex: 1, overflowY: "auto", minHeight: 0, p: 2, display: "flex", flexDirection: "column", gap: 2 }}>
        <Box>
          <Button size="small" startIcon={<ArrowBackIcon fontSize="small" />} onClick={onCancel} sx={{ textTransform: "none" }}>
            Back
          </Button>
        </Box>
        {children}
      </Box>
      <Box sx={{ flexShrink: 0, borderTop: 1, borderColor: "gray.100", bgcolor: "background.paper", p: 2, display: "flex", flexDirection: "column", gap: 1 }}>
        {message && <Alert severity={message === CHANGED_SINCE ? "warning" : "error"}>{message}</Alert>}
        <Box sx={{ display: "flex", justifyContent: "flex-end", gap: 1 }}>
          <Button onClick={onPreview} sx={{ mr: "auto" }}>Preview</Button>
          <Button color="inherit" onClick={onCancel} disabled={saving}>Cancel</Button>
          <Button variant="contained" onClick={onSave} disabled={saving}>
            {saving ? "Saving..." : "Save"}
          </Button>
        </Box>
      </Box>
    </>
  );
}
