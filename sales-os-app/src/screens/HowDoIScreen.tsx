import { useEffect, useState } from "react";
import { Alert, Box, CircularProgress, IconButton, InputAdornment, Tab, Tabs, TextField, Typography } from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";
import ClearIcon from "@mui/icons-material/Clear";
import { HelpRow } from "../components/HelpDrawer";
import HelpText from "../components/HelpText";
import TrainingVideosScreen from "./TrainingVideosScreen";
import useHelpPages from "../hooks/useHelpPages";
import { purposeHeading, screenQuestions } from "../utils/helpContent";
import { HELP_SCREEN_GROUPS, type HelpScreen } from "../utils/helpScreens";
import { matchesSearch } from "../utils/helpSearch";

// "How do I…?": every answer the person may see, and the training videos (How
// do I page plan D1 to D6). The server decides which questions they get.

interface Props {
  /** The ids on the person's own menu. */
  menuIds: string[];
  /** A Marketing User has no pop-up help here and no Videos tab (D5). */
  isMarketingUser: boolean;
}

interface Entry {
  key: string;
  heading: string;
  body: string;
  /** Where a search result says it is from. */
  where: string[];
  /** The app's own heading, which search must not match on. */
  fixedHeading?: boolean;
}

const groupSx = { typography: "subtitle2", fontWeight: 800, color: "gray.700" } as const;

const row = (entry: Entry, showWhere = false) => (
  <HelpRow
    key={entry.key}
    lazy
    heading={
      <>
        {entry.heading}
        {showWhere && (
          <Box component="span" sx={{ display: "block", typography: "caption", color: "gray.500" }}>
            {entry.where.join(", ")}
          </Box>
        )}
      </>
    }
  >
    <HelpText text={entry.body} />
  </HelpRow>
);

export default function HowDoIScreen({ menuIds, isMarketingUser }: Props) {
  const { savedPages, faqs, isError, hasData, reload } = useHelpPages();
  const [tab, setTab] = useState<"faqs" | "videos">("faqs");
  const [search, setSearch] = useState("");

  useEffect(() => reload(), [reload]); // D22

  // The screens this person can open; a record page follows the screen above
  // it in the list (D4). Only those with help of their own are kept.
  const visible = (faqs ?? []).filter((f) => !f.is_hidden);
  const openable = new Map<string, string>(); // screen id -> name
  for (const group of HELP_SCREEN_GROUPS) {
    let parentOpen = false;
    for (const s of group.screens) {
      if (!s.child && !s.popup) parentOpen = menuIds.includes(s.id);
      if (s.popup ? !isMarketingUser : parentOpen) openable.set(s.id, s.label);
    }
  }
  const groups = HELP_SCREEN_GROUPS.map((group) => {
    const screens = group.screens.flatMap((s: HelpScreen) => {
      const page = savedPages?.find((p) => p.view_id === s.id);
      if (!openable.has(s.id) || !page) return [];
      const where = [s.label];
      const entries: Entry[] = [
        ...(page.purpose ? [{ key: `${s.id}:purpose`, heading: purposeHeading(s.id), body: page.purpose, where, fixedHeading: true }] : []),
        ...screenQuestions(s.id, page.question_order, visible).map((f) => ({ key: f.id, heading: f.question, body: f.answer, where })),
        ...(page.manager_note ? [{ key: `${s.id}:tip`, heading: "If you're a Manager", body: page.manager_note, where, fixedHeading: true }] : []),
      ];
      return entries.length ? [{ id: s.id, label: s.label, entries }] : [];
    });
    return { title: group.title, screens };
  }).filter((group) => group.screens.length > 0);

  const tasks: Entry[] = visible
    .filter((f) => f.is_common_task)
    .map((f) => ({
      key: f.id,
      heading: f.question,
      body: f.answer,
      where: ["Common task", ...f.screens.flatMap((id) => openable.get(id) ?? [])],
    }));

  // A question on several screens is one result, naming them all.
  const results = new Map<string, Entry>();
  for (const entry of [...tasks, ...groups.flatMap((g) => g.screens.flatMap((s) => s.entries))]) {
    const found = results.get(entry.key);
    if (found) found.where = [...new Set([...found.where, ...entry.where])];
    else if (matchesSearch(search, entry.fixedHeading ? "" : entry.heading, entry.body)) results.set(entry.key, { ...entry });
  }

  return (
    <>
      {!isMarketingUser && (
        <Tabs value={tab} onChange={(_, value) => setTab(value)} sx={{ borderBottom: 1, borderColor: "divider", bgcolor: "background.paper", flexShrink: 0 }}>
          <Tab value="faqs" label="FAQs" />
          <Tab value="videos" label="Videos" />
        </Tabs>
      )}
      {/* Mounted only while selected: leaving the tab stops the video. */}
      {tab === "videos" && <TrainingVideosScreen />}
      {tab === "faqs" && (
        <Box sx={{ flex: 1, overflowY: "auto", minHeight: 0, p: 2 }}>
          <Box sx={{ maxWidth: 720, mx: "auto", display: "flex", flexDirection: "column", gap: 2 }}>
            <TextField
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search for an answer"
              size="small"
              fullWidth
              slotProps={{
                htmlInput: { "aria-label": "Search for an answer" },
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
            {isError && !hasData && <Alert severity="error">The answers could not be loaded. Check your connection and open this page again.</Alert>}
            {isError && hasData && <Alert severity="warning">The latest answers could not be loaded, so some may be out of date.</Alert>}
            {!hasData && !isError && <CircularProgress sx={{ alignSelf: "center" }} />}
            {hasData && search.trim() && (
              <Box>
                {results.size === 0 && <Typography variant="body2">No answer matches your search.</Typography>}
                {[...results.values()].map((entry) => row(entry, true))}
              </Box>
            )}
            {hasData && !search.trim() && (
              <>
                {tasks.length > 0 && (
                  <Box component="section">
                    <Typography component="h3" sx={groupSx}>Common tasks</Typography>
                    {tasks.map((entry) => row(entry))}
                  </Box>
                )}
                <Typography component="h3" sx={{ ...groupSx, typography: "body1" }}>By screen</Typography>
                {groups.map((group) => (
                  <Box component="section" key={group.title}>
                    {!isMarketingUser && <Typography component="h4" sx={groupSx}>{group.title}</Typography>}
                    {group.screens.map((s) => (
                      <HelpRow key={s.id} lazy heading={s.label}>
                        <Box sx={{ pl: 2 }}>{s.entries.map((entry) => row(entry))}</Box>
                      </HelpRow>
                    ))}
                  </Box>
                ))}
              </>
            )}
          </Box>
        </Box>
      )}
    </>
  );
}
