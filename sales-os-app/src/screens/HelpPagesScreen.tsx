import { useEffect, useRef, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { Alert, Box, Button, IconButton, InputAdornment, Paper, Tab, Tabs, TextField, Typography } from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";
import ClearIcon from "@mui/icons-material/Clear";
import HelpDrawer from "../components/HelpDrawer";
import { Header } from "../components/helpPages/EditorParts";
import QuestionEditor from "../components/helpPages/QuestionEditor";
import QuestionList from "../components/helpPages/QuestionList";
import ScreenEditor from "../components/helpPages/ScreenEditor";
import { OPEN_FAILED, readFaqs, readPages } from "../components/helpPages/shared";
import useHelpPages from "../hooks/useHelpPages";
import { HELP_SCREEN_GROUPS, type HelpScreen } from "../utils/helpScreens";
import { matchesSearch } from "../utils/helpSearch";
import { hasHelp } from "../utils/helpContent";
import type { HelpFaqResponse } from "../types/api-aliases";

// Admin/GM write the help here, by screen or question by question (How do I
// page plan D13). The server holds the rules: who may save, what is complete.

/** `active`: false while another screen is showing; this one stays mounted. */
export default function HelpPagesScreen({ active = true }: { active?: boolean }) {
  const { pages, savedPages, faqs, isLoading, isError, hasData, reload } = useHelpPages();
  const client = useQueryClient();
  const [tab, setTab] = useState<"screens" | "faqs">("screens");
  const [screen, setScreen] = useState<HelpScreen | null>(null);
  const [question, setQuestion] = useState<{ saved: HelpFaqResponse | null; screens: string[] } | null>(null);
  const [opening, setOpening] = useState(false);
  const [openFailed, setOpenFailed] = useState(false);
  const [previewId, setPreviewId] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const found = (faqs ?? []).filter((f) => matchesSearch(search, f.question, f.answer));

  useEffect(() => {
    if (active) reload();
  }, [active, reload]);

  if (!active && openFailed) setOpenFailed(false); // don't greet the next visit with it

  // Help is kept while the app is open, so re-read it before editing: saving an
  // old copy would wipe what someone else has written since.
  // The latest open; one that was walked away from shows nothing when it ends.
  const latestOpen = useRef(0);
  async function open(show: (fresh: HelpFaqResponse[]) => void) {
    const mine = ++latestOpen.current;
    setOpening(true);
    setOpenFailed(false);
    try {
      const [, fresh] = await Promise.all([readPages(client), readFaqs(client)]);
      if (mine === latestOpen.current) show(fresh);
    } catch {
      if (mine === latestOpen.current) setOpenFailed(true);
    } finally {
      if (mine === latestOpen.current) setOpening(false);
    }
  }
  // Changing tab, or going to another app screen, walks away from it too.
  useEffect(
    () => () => {
      latestOpen.current++;
      setOpening(false);
    },
    [active, tab],
  );
  const leaveScreen = () => {
    latestOpen.current++;
    setOpening(false);
    setOpenFailed(false);
    setScreen(null);
  };
  const addQuestion = (screens: string[]) => {
    setOpenFailed(false);
    setQuestion({ saved: null, screens });
  };
  const editQuestion = (faq: HelpFaqResponse) =>
    open((fresh) => setQuestion({ saved: fresh.find((f) => f.id === faq.id) ?? faq, screens: [] }));

  const questionEditor = question && (
    <QuestionEditor key={question.saved?.id ?? "new"} saved={question.saved} screens={question.screens} onDone={() => setQuestion(null)} />
  );

  if (screen) {
    return (
      <>
        {/* Stays mounted under the question editor, so unsaved text is kept. */}
        <Box sx={{ display: question ? "none" : "contents" }}>
          <ScreenEditor
            target={screen}
            saved={savedPages?.find((p) => p.view_id === screen.id)}
            faqs={faqs ?? []}
            onEditQuestion={editQuestion}
            onAddQuestion={() => addQuestion([screen.id])}
            opening={opening}
            openFailed={openFailed}
            onDone={leaveScreen}
            away={!active || question !== null}
          />
        </Box>
        {questionEditor}
      </>
    );
  }
  if (questionEditor) return questionEditor;

  return (
    <>
      <Header title="Help Pages" />
      <Tabs value={tab} onChange={(_, value) => setTab(value)} sx={{ borderBottom: 1, borderColor: "divider", flexShrink: 0 }}>
        <Tab value="screens" label="By screen" />
        <Tab value="faqs" label="FAQs" />
      </Tabs>
      <Box sx={{ flex: 1, overflowY: "auto", minHeight: 0, p: 2, display: "flex", flexDirection: "column", gap: 2 }}>
        {isLoading && <Typography variant="body2">Loading...</Typography>}
        {isError && !hasData && <Alert severity="error">The help pages could not be loaded. Reload the app.</Alert>}
        {isError && hasData && !openFailed && (
          <Alert severity="warning">The latest help could not be loaded, so this list may be out of date.</Alert>
        )}
        {openFailed && <Alert severity="error">{OPEN_FAILED}</Alert>}
        {hasData && tab === "faqs" && (
          <>
            <Box sx={{ display: "flex", flexDirection: { xs: "column", sm: "row" }, alignItems: { sm: "center" }, gap: 1 }}>
              <TextField
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search questions and answers"
                size="small"
                sx={{ flex: 1 }}
                slotProps={{
                  htmlInput: { "aria-label": "Search questions and answers" },
                  input: {
                    startAdornment: (
                      <InputAdornment position="start">
                        <SearchIcon fontSize="small" />
                      </InputAdornment>
                    ),
                    endAdornment: search ? (
                      <InputAdornment position="end">
                        <IconButton size="small" aria-label="Clear search" onClick={() => setSearch("")}>
                          <ClearIcon fontSize="small" />
                        </IconButton>
                      </InputAdornment>
                    ) : null,
                  },
                }}
              />
              <Button variant="contained" disabled={opening} onClick={() => addQuestion([])}>Add question</Button>
            </Box>
            {search.trim() && found.length === 0 && (
              <Typography variant="body2">No question matches your search.</Typography>
            )}
            <QuestionList faqs={found} onEdit={editQuestion} opening={opening} away={!active} />
          </>
        )}
        {hasData &&
          tab === "screens" &&
          HELP_SCREEN_GROUPS.map((group) => (
            <Box component="section" key={group.title}>
              <Typography component="h3" sx={{ typography: "tiny", fontWeight: 900, color: "gray.400", textTransform: "uppercase", letterSpacing: "0.2em", mb: 1 }}>
                {group.title}
              </Typography>
              <Paper variant="outlined">
                {group.screens.map((s) => {
                  const page = pages[s.id];
                  return (
                    <Box
                      key={s.id}
                      data-testid={`help-row-${s.id}`}
                      sx={{ display: "flex", alignItems: "center", gap: 1, px: 1.5, py: 0.75, borderBottom: 1, borderColor: "divider", "&:last-of-type": { borderBottom: 0 } }}
                    >
                      <Typography variant="body2" sx={{ flex: 1, minWidth: 0, pl: s.child ? 2 : 0 }}>{s.label}</Typography>
                      {/* Fixed widths, so Add and Edit start at the same place on every row. */}
                      <Box sx={{ width: 64, flexShrink: 0 }}>
                        <Button size="small" onClick={() => open(() => setScreen(s))} disabled={opening} aria-label={`${page ? "Edit" : "Add"} help: ${s.label}`}>
                          {page ? "Edit" : "Add"}
                        </Button>
                      </Box>
                      <Box sx={{ width: 96, flexShrink: 0 }}>
                        {hasHelp(page) ? (
                          <Button size="small" onClick={() => setPreviewId(s.id)} aria-label={`Preview help: ${s.label}`}>
                            Preview
                          </Button>
                        ) : (
                          <Typography sx={{ typography: "caption", color: "gray.400", pl: 0.625 }}>{page ? "Nothing to show" : "No help yet"}</Typography>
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
