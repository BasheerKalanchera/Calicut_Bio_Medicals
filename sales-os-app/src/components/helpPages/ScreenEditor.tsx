import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Alert, Box, Button, TextField, Typography } from "@mui/material";
import HelpDrawer from "../HelpDrawer";
import EditorFrame, { FORMAT_HINT } from "./EditorParts";
import QuestionList from "./QuestionList";
import { OPEN_FAILED, defaultTitle, errorText, readPages, useGuardedSave } from "./shared";
import { HELP_PAGES_KEY } from "../../hooks/useHelpPages";
import { saveHelpPage, saveHelpQuestionOrder } from "../../services/helpPages";
import { helpContent, purposeHeading, screenQuestions } from "../../utils/helpContent";
import type { HelpScreen } from "../../utils/helpScreens";
import type { HelpFaqResponse, HelpPageResponse } from "../../types/api-aliases";

// A screen with no page reads like the page a first question would create, so
// adding one doesn't count as "someone else changed it".
const textOf = (viewId: string, page: HelpPageResponse | undefined) =>
  JSON.stringify([page?.title ?? defaultTitle(viewId), page?.purpose ?? "", page?.manager_note ?? ""]);

const ORDER_CHANGED = "Someone else has changed the questions. The list now shows theirs; move it again.";

/** One screen's title, "What this page is for" and manager tip, saved together,
 * with its questions below, each saved on its own. */
export default function ScreenEditor({
  target,
  saved,
  faqs,
  onEditQuestion,
  onAddQuestion,
  opening,
  openFailed,
  onDone,
  away,
}: {
  target: HelpScreen;
  saved: HelpPageResponse | undefined;
  faqs: HelpFaqResponse[];
  onEditQuestion: (faq: HelpFaqResponse) => void;
  onAddQuestion: () => void;
  /** A question is being read before editing; `openFailed`: it couldn't be. */
  opening: boolean;
  openFailed: boolean;
  onDone: () => void;
  away: boolean;
}) {
  const client = useQueryClient();
  const [opened] = useState(saved);
  const [draft, setDraft] = useState(() => ({
    title: saved?.title ?? defaultTitle(target.id),
    purpose: saved?.purpose ?? "",
    note: saved?.manager_note ?? "",
  }));
  const [preview, setPreview] = useState(false);
  const page = () => ({ title: draft.title, purpose: draft.purpose, manager_note: draft.note.trim() ? draft.note : null });

  const save = useGuardedSave({
    opened: textOf(target.id, opened),
    readNow: async (c) => textOf(target.id, (await readPages(c)).find((p) => p.view_id === target.id)),
    write: () => saveHelpPage(target.id, page()),
    onDone,
  });
  const change = (next: Partial<typeof draft>) => {
    if (save.isError) save.reset();
    setDraft((d) => ({ ...d, ...next }));
  };

  const order = saved?.question_order ?? [];
  const questions = screenQuestions(target.id, order, faqs);
  const move = useMutation({
    networkMode: "always",
    mutationFn: async ({ index, by }: { index: number; by: number }) => {
      const now = (await readPages(client)).find((p) => p.view_id === target.id);
      if (JSON.stringify(now?.question_order ?? []) !== JSON.stringify(order)) throw new Error(ORDER_CHANGED);
      const ids = questions.map((q) => q.id);
      [ids[index], ids[index + by]] = [ids[index + by], ids[index]];
      await saveHelpQuestionOrder(target.id, ids);
    },
    onSettled: () => client.invalidateQueries({ queryKey: HELP_PAGES_KEY }),
  });

  return (
    <>
      <EditorFrame
        title={`${opened ? "Edit" : "Add"} help: ${target.label}`}
        saving={save.isPending}
        error={save.error}
        onPreview={() => setPreview(true)}
        onCancel={onDone}
        onSave={() => save.mutate()}
      >
        <Alert severity="info">{FORMAT_HINT}</Alert>
        <TextField label="Title" value={draft.title} onChange={(e) => change({ title: e.target.value })} fullWidth size="small" />
        <TextField label={purposeHeading(target.id)} value={draft.purpose} onChange={(e) => change({ purpose: e.target.value })} multiline minRows={4} fullWidth size="small" />
        <TextField label="Tip for managers (optional)" value={draft.note} onChange={(e) => change({ note: e.target.value })} multiline minRows={2} fullWidth size="small" />
        <Box sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
          <Typography component="h3" sx={{ typography: "subtitle2", fontWeight: 800 }}>Questions</Typography>
          <Typography sx={{ typography: "caption", color: "gray.500" }}>
            Each question is saved on its own. Common tasks are on the FAQs tab.
          </Typography>
          {openFailed && <Alert severity="error">{OPEN_FAILED}</Alert>}
          {move.isError && <Alert severity="warning">{errorText(move.error)}</Alert>}
          <QuestionList
            faqs={questions}
            onEdit={onEditQuestion}
            opening={opening}
            away={away}
            onMove={saved ? (index, by) => move.mutate({ index, by }) : undefined}
            moving={move.isPending}
          />
          <Box>
            <Button variant="outlined" disabled={opening} onClick={onAddQuestion}>Add question</Button>
          </Box>
        </Box>
      </EditorFrame>
      <HelpDrawer
        isOpen={preview}
        onClose={() => setPreview(false)}
        page={helpContent({ view_id: target.id, question_order: order, ...page() }, faqs)}
      />
    </>
  );
}
