import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Alert, Box, Button, Paper, TextField, Typography } from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import HelpDrawer from "../components/HelpDrawer";
import useHelpPages, { HELP_PAGES_KEY } from "../hooks/useHelpPages";
import { saveHelpPage } from "../services/helpPages";
import { HELP_SCREEN_GROUPS, type HelpScreen } from "../utils/helpScreens";
import type { HelpPageResponse, HelpPageSave } from "../types/api-aliases";

// Admin/GM write every screen's `?` help here (In-App Help Editor plan D1, D5).
// The list and the Add/Edit page are the same screen; the server holds the rules
// (who may save, what is complete, how long).

type Draft = {
  title: string;
  sections: { key: number; heading: string; body: string }[];
  note: string;
};

let nextKey = 0;
const newSection = (heading = "", body = "") => ({ key: nextKey++, heading, body });

function toDraft(target: HelpScreen, saved: HelpPageResponse | undefined): Draft {
  if (saved) {
    return {
      title: saved.title,
      sections: saved.sections.map((s) => newSection(s.heading, s.body)),
      note: saved.manager_note ?? "",
    };
  }
  return {
    title: `${target.titleName} — Help`,
    sections: [newSection(target.popup ? "What this screen is for" : "What this page is for")],
    note: "",
  };
}

const toPage = (draft: Draft): HelpPageSave => ({
  title: draft.title,
  sections: draft.sections.map(({ heading, body }) => ({ heading, body })),
  manager_note: draft.note.trim() ? draft.note : null,
});

function Header({ title }: { title: string }) {
  return (
    <Box sx={{ px: 2, py: 1.5, bgcolor: "background.paper", borderBottom: 1, borderColor: "gray.100", flexShrink: 0 }}>
      <Typography component="h2" sx={{ typography: "h5", fontWeight: 800, color: "gray.800", letterSpacing: "-0.025em" }}>
        {title}
      </Typography>
    </Box>
  );
}

function EditPage({ target, saved, onDone }: { target: HelpScreen; saved: HelpPageResponse | undefined; onDone: () => void }) {
  const queryClient = useQueryClient();
  const [draft, setDraft] = useState(() => toDraft(target, saved));
  const [preview, setPreview] = useState(false);
  const save = useMutation({
    mutationFn: () => saveHelpPage(target.id, toPage(draft)),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: HELP_PAGES_KEY });
      onDone();
    },
  });

  const change = (next: Partial<Draft>) => {
    save.reset(); // a refusal message goes once the text is changed
    setDraft((d) => ({ ...d, ...next }));
  };
  const setSection = (index: number, next: Partial<Draft["sections"][number]>) =>
    change({ sections: draft.sections.map((s, i) => (i === index ? { ...s, ...next } : s)) });
  const move = (index: number, by: number) => {
    const sections = [...draft.sections];
    [sections[index], sections[index + by]] = [sections[index + by], sections[index]];
    change({ sections });
  };

  const error = save.error as { response?: { data?: { detail?: string } }; message?: string } | null;

  return (
    <>
      <Header title={`${saved ? "Edit" : "Add"} help: ${target.label}`} />
      <Box sx={{ flex: 1, overflowY: "auto", minHeight: 0, p: 2, display: "flex", flexDirection: "column", gap: 2 }}>
        <Box>
          <Button size="small" startIcon={<ArrowBackIcon fontSize="small" />} onClick={onDone} sx={{ textTransform: "none" }}>
            Back to the list
          </Button>
        </Box>
        <Alert severity="info">
          For bold, put two stars on each side: **+ Add**. For a bullet point, start the line with a dash and a space: -
        </Alert>
        <TextField label="Title" value={draft.title} onChange={(e) => change({ title: e.target.value })} fullWidth size="small" />

        {draft.sections.map((section, i) => (
          <Paper key={section.key} variant="outlined" sx={{ p: 1.5, display: "flex", flexDirection: "column", gap: 1.5 }}>
            <Box sx={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 0.5 }}>
              <Typography sx={{ typography: "caption", fontWeight: 900, color: "gray.500", flex: 1 }}>Section {i + 1}</Typography>
              <Button size="small" onClick={() => move(i, -1)} disabled={i === 0}>Move up</Button>
              <Button size="small" onClick={() => move(i, 1)} disabled={i === draft.sections.length - 1}>Move down</Button>
              <Button size="small" color="error" onClick={() => change({ sections: draft.sections.filter((_, j) => j !== i) })}>
                Remove
              </Button>
            </Box>
            <TextField label="Heading" value={section.heading} onChange={(e) => setSection(i, { heading: e.target.value })} fullWidth size="small" />
            <TextField label="Text" value={section.body} onChange={(e) => setSection(i, { body: e.target.value })} multiline minRows={4} fullWidth size="small" />
          </Paper>
        ))}

        <Box>
          <Button variant="outlined" onClick={() => change({ sections: [...draft.sections, newSection()] })}>
            Add section
          </Button>
        </Box>
        <TextField
          label="Tip for managers (optional)"
          value={draft.note}
          onChange={(e) => change({ note: e.target.value })}
          multiline
          minRows={2}
          fullWidth
          size="small"
        />
      </Box>

      <Box sx={{ flexShrink: 0, borderTop: 1, borderColor: "gray.100", bgcolor: "background.paper", p: 2, display: "flex", flexDirection: "column", gap: 1 }}>
        {error && <Alert severity="error">{error.response?.data?.detail ?? error.message ?? "Something went wrong"}</Alert>}
        <Box sx={{ display: "flex", justifyContent: "flex-end", gap: 1 }}>
          <Button onClick={() => setPreview(true)} sx={{ mr: "auto" }}>Preview</Button>
          <Button color="inherit" onClick={onDone} disabled={save.isPending}>Cancel</Button>
          <Button variant="contained" onClick={() => save.mutate()} disabled={save.isPending}>
            {save.isPending ? "Saving..." : "Save"}
          </Button>
        </Box>
      </Box>
      <HelpDrawer isOpen={preview} onClose={() => setPreview(false)} page={toPage(draft)} />
    </>
  );
}

export default function HelpPagesScreen() {
  const { pages, isLoading, isError } = useHelpPages();
  const [editing, setEditing] = useState<HelpScreen | null>(null);
  const [previewId, setPreviewId] = useState<string | null>(null);

  if (editing) return <EditPage target={editing} saved={pages[editing.id]} onDone={() => setEditing(null)} />;

  return (
    <>
      <Header title="Help Pages" />
      <Box sx={{ flex: 1, overflowY: "auto", minHeight: 0, p: 2, display: "flex", flexDirection: "column", gap: 2 }}>
        {isLoading && <Typography variant="body2">Loading...</Typography>}
        {isError && <Alert severity="error">The help pages could not be loaded. Reload the app.</Alert>}
        {!isLoading &&
          !isError &&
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
                        <Button size="small" onClick={() => setEditing(s)} aria-label={`${hasHelp ? "Edit" : "Add"} help: ${s.label}`}>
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
