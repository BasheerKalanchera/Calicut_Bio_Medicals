import { useEffect, useState } from "react";
import { Alert, Box, Button, Paper, Typography } from "@mui/material";
import HelpDrawer from "../components/HelpDrawer";
import useHelpPages from "../hooks/useHelpPages";
import { HELP_SCREEN_GROUPS } from "../utils/helpScreens";

// Every screen's `?` help (In-App Help Editor plan D1). Editing is switched off
// until the two editing tabs arrive (How do I page plan, step 3).

function Header({ title }: { title: string }) {
  return (
    <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
      <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
        {title}
      </Typography>
    </Box>
  );
}

/** `active`: false while another screen is showing; this one stays mounted. */
export default function HelpPagesScreen({ active = true }: { active?: boolean }) {
  const { pages, isLoading, isError, hasData, reload } = useHelpPages();
  const [previewId, setPreviewId] = useState<string | null>(null);

  useEffect(() => {
    if (active) reload();
  }, [active, reload]);

  return (
    <>
      <Header title="Help Pages" />
      <Box sx={{ flex: 1, overflowY: "auto", minHeight: 0, p: 2, display: "flex", flexDirection: "column", gap: 2 }}>
        {isLoading && <Typography variant="body2">Loading...</Typography>}
        {isError && !hasData && <Alert severity="error">The help pages could not be loaded. Reload the app.</Alert>}
        {isError && hasData && (
          <Alert severity="warning">The latest help could not be loaded, so this list may be out of date.</Alert>
        )}
        <Alert severity="info">Editing help is switched off while the questions are moved to their new place.</Alert>
        {hasData &&
          HELP_SCREEN_GROUPS.map((group) => (
            <Box component="section" key={group.title}>
              <Typography component="h3" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em", mb: 1 }}>
                {group.title}
              </Typography>
              <Paper variant="outlined">
                {group.screens.map((s) => {
                  const hasHelp = !!pages[s.id];
                  return (
                    <Box
                      key={s.id}
                      data-testid={`help-row-${s.id}`}
                      sx={{ display: "flex", alignItems: "center", gap: 1, px: 1.5, py: 0.75, borderBottom: 1, borderColor: "divider", "&:last-of-type": { borderBottom: 0 } }}
                    >
                      <Typography variant="body2" sx={{ flex: 1, minWidth: 0, pl: s.child ? 2 : 0 }}>{s.label}</Typography>
                      {/* Fixed widths, so Add and Edit start at the same place on every row. */}
                      <Box sx={{ width: 64, flexShrink: 0 }}>
                        <Button size="small" disabled aria-label={`${hasHelp ? "Edit" : "Add"} help: ${s.label}`}>
                          {hasHelp ? "Edit" : "Add"}
                        </Button>
                      </Box>
                      <Box sx={{ width: 96, flexShrink: 0 }}>
                        {hasHelp ? (
                          <Button size="small" onClick={() => setPreviewId(s.id)} aria-label={`Preview help: ${s.label}`}>
                            Preview
                          </Button>
                        ) : (
                          <Typography sx={{ typography: "caption", color: "gray.400", pl: 0.625 }}>No help yet</Typography>
                        )}
                      </Box>
                    </Box>
                  );
                })}
              </Paper>
            </Box>
          ))}
      </Box>
      <HelpDrawer isOpen={previewId !== null} onClose={() => setPreviewId(null)} page={previewId ? pages[previewId] : null} />
    </>
  );
}
