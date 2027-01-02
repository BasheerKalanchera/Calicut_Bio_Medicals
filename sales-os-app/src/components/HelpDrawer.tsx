import { Accordion, AccordionDetails, AccordionSummary, Box, Drawer, IconButton, Typography } from "@mui/material";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";
import type { ReactNode } from "react";
import HelpText from "./HelpText";
import { hasHelp, type HelpContent } from "../utils/helpContent";

// The `?` panel. Shows one screen's help from the database; the Help Pages
// screen also passes it unsaved text for Preview. The first section is always
// open; the other headings open when pressed, except the manager part of a
// one-section text (In-App Help Editor plan D17).
interface Props {
  isOpen: boolean;
  onClose: () => void;
  page: HelpContent | null | undefined;
  // Shown below `page` in the same panel. The server sends it to Admin and
  // General Manager only, so for everyone else there is nothing to pass.
  adminPage?: HelpContent | null;
}

const headingSx = { typography: "body3", fontWeight: 800, color: "gray.800" } as const;

/** A heading that opens when pressed. `lazy`: draw the inside only while open. */
export function HelpRow({ heading, children, lazy = false }: { heading: ReactNode; children: ReactNode; lazy?: boolean }) {
  return (
    <Accordion
      slotProps={{ transition: { unmountOnExit: lazy } }}
      disableGutters
      elevation={0}
      square
      sx={{ borderTop: 1, borderColor: "gray.100", "&::before": { display: "none" } }}
    >
      <AccordionSummary
        expandIcon={<ChevronRightIcon />}
        sx={{
          px: 0,
          minHeight: 44,
          "& .MuiAccordionSummary-expandIconWrapper.Mui-expanded": { transform: "rotate(90deg)" },
        }}
      >
        <Typography component="span" sx={headingSx}>{heading}</Typography>
      </AccordionSummary>
      <AccordionDetails sx={{ px: 0, pt: 0, pb: 1.5 }}>{children}</AccordionDetails>
    </Accordion>
  );
}

function HelpBody({ page, firstOpen = false }: { page: HelpContent; firstOpen?: boolean }) {
  const first = firstOpen ? page.sections[0] : undefined;
  const rows = page.sections.slice(first ? 1 : 0);
  // With only one section there is nothing else to choose between, so the
  // manager part is shown open as well.
  const managerOpen = firstOpen && page.sections.length === 1;
  const related = page.related ?? [];
  return (
    <Box>
      {first && (
        <Box sx={{ mb: 2 }}>
          <Typography sx={{ ...headingSx, mb: 0.5 }}>{first.heading}</Typography>
          <HelpText text={first.body ?? ""} />
        </Box>
      )}

      {first && rows.length > 0 && (
        <Typography sx={{ typography: "caption", fontStyle: "italic", color: "gray.500", mb: 1 }}>
          Press a question to open it.
        </Typography>
      )}

      {/* Keyed by the question, not its place, so an opened answer stays open on
          its own question when the help is re-read. The count covers a screen
          with the same question twice. */}
      {rows.map((section, i) => (
        <HelpRow
          key={`${section.heading}#${rows.slice(0, i).filter((r) => r.heading === section.heading).length}`}
          heading={section.heading}
        >
          <HelpText text={section.body ?? ""} />
        </HelpRow>
      ))}

      {page.manager_note &&
        (managerOpen ? (
          <Box>
            <Typography sx={{ ...headingSx, mb: 0.5 }}>If you're a Manager</Typography>
            <HelpText text={page.manager_note} />
          </Box>
        ) : (
          <HelpRow heading="If you're a Manager">
            <HelpText text={page.manager_note} />
          </HelpRow>
        ))}

      {related.length > 0 && (
        <Box sx={{ mt: 2 }}>
          <Typography component="h3" sx={{ ...headingSx, color: "gray.500", mb: 0.5 }}>Related questions</Typography>
          {related.map((question, i) => (
            <HelpRow key={`${question.heading}#${i}`} heading={question.heading}>
              <HelpText text={question.body} />
            </HelpRow>
          ))}
        </Box>
      )}
    </Box>
  );
}

export default function HelpDrawer({ isOpen, onClose, page, adminPage }: Props) {
  if (!page) return null;
  // A common task tagged to both halves is listed once, in the general one.
  const admin = adminPage && {
    ...adminPage,
    related: adminPage.related?.filter((a) => !page.related?.some((r) => r.heading === a.heading && r.body === a.body)),
  };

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

      <Box sx={{ px: 2, py: 2, overflowY: "auto" }}>
        <HelpBody page={page} firstOpen />

        {admin && hasHelp(admin) && (
          <Box sx={{ mt: 2, pt: 1.5, borderTop: 1, borderColor: "gray.100" }}>
            <Typography sx={{ typography: "caption2", fontWeight: 800, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.05em", mb: 1 }}>
              For Admin and GM
            </Typography>
            <HelpBody page={admin} />
          </Box>
        )}
      </Box>
    </Drawer>
  );
}
