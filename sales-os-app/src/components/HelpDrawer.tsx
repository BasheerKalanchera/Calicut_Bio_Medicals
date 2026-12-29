import { Box, Drawer, IconButton, Typography } from "@mui/material";
import HelpText from "./HelpText";
import type { HelpPageSave } from "../types/api-aliases";

// The `?` panel. Shows one screen's help from the database; the Help Pages
// screen also passes it unsaved text for Preview.
interface Props {
  isOpen: boolean;
  onClose: () => void;
  page: HelpPageSave | null | undefined;
  // Shown below `page` in the same panel. The server sends it to Admin and
  // General Manager only, so for everyone else there is nothing to pass.
  adminPage?: HelpPageSave | null;
}

function HelpBody({ page }: { page: HelpPageSave }) {
  return (
    <>
      {page.sections.map((section, i) => (
        <Box key={i}>
          <Typography sx={{ typography: "body3", fontWeight: 800, color: "gray.800", mb: 0.5 }}>
            {section.heading}
          </Typography>
          <HelpText text={section.body ?? ""} />
        </Box>
      ))}

      {page.manager_note && (
        <Box sx={{ mt: 1, pt: 1.5, borderTop: 1, borderColor: "gray.100" }}>
          <Typography sx={{ typography: "caption2", fontWeight: 800, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em", mb: 0.5 }}>
            If you're a Manager
          </Typography>
          <HelpText text={page.manager_note} />
        </Box>
      )}
    </>
  );
}

export default function HelpDrawer({ isOpen, onClose, page, adminPage }: Props) {
  if (!page) return null;

  return (
    <Drawer
      anchor="right"
      open={isOpen}
      onClose={onClose}
      // Above a pop-up (dialogs sit above drawers by default).
      sx={{ zIndex: (theme) => theme.zIndex.modal + 1 }}
      slotProps={{ paper: { sx: { width: { xs: "100%", sm: 380 } } } }}
    >
      <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", px: 2, py: 1.5, borderBottom: 1, borderColor: "gray.100" }}>
        <Typography sx={{ typography: "body1", fontWeight: 900, color: "gray.800" }}>{page.title}</Typography>
        <IconButton type="button" onClick={onClose} aria-label="Close help" sx={{ color: "gray.400" }}>
          <Box component="span" sx={{ typography: "h6", lineHeight: 1 }}>&times;</Box>
        </IconButton>
      </Box>

      <Box sx={{ px: 2, py: 2, overflowY: "auto", display: "flex", flexDirection: "column", gap: 2 }}>
        <HelpBody page={page} />

        {adminPage && (
          <Box sx={{ mt: 1, pt: 1.5, borderTop: 1, borderColor: "gray.100", display: "flex", flexDirection: "column", gap: 2 }}>
            <Typography sx={{ typography: "caption2", fontWeight: 800, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em" }}>
              For Admin and GM
            </Typography>
            <HelpBody page={adminPage} />
          </Box>
        )}
      </Box>
    </Drawer>
  );
}
