import { useState } from "react";
import { Alert, Autocomplete, Checkbox, FormControlLabel, MenuItem, TextField } from "@mui/material";
import HelpDrawer from "../HelpDrawer";
import ConfirmScreens from "./ConfirmScreens";
import EditorFrame, { FORMAT_HINT } from "./EditorParts";
import { ALL_SCREENS, AUDIENCES, faqContent, readFaqs, screenName, toFaqSave, useGuardedSave } from "./shared";
import { HELP_SCREEN_GROUPS } from "../../utils/helpScreens";
import { saveHelpFaq } from "../../services/helpPages";
import type { HelpFaqResponse, HelpFaqSave } from "../../types/api-aliases";

const groupOf = new Map(HELP_SCREEN_GROUPS.flatMap((g) => g.screens.map((s) => [s.id, g.title])));

/** Adds a question (`saved` null) or edits one. */
export default function QuestionEditor({
  saved,
  screens,
  onDone,
}: {
  saved: HelpFaqResponse | null;
  screens: string[];
  onDone: () => void;
}) {
  const [draft, setDraft] = useState(() => ({
    question: saved?.question ?? "",
    answer: saved?.answer ?? "",
    audience: (saved?.audience ?? "EVERYONE") as HelpFaqSave["audience"],
    is_common_task: saved?.is_common_task ?? false,
    screens: saved?.screens ?? screens,
    is_hidden: saved?.is_hidden ?? false,
  }));
  const [preview, setPreview] = useState(false);
  const [confirm, setConfirm] = useState(false);
  // Where the question is in the server's newest copy read here.
  const [onServer, setOnServer] = useState(saved?.screens ?? []);
  const save = useGuardedSave({
    opened: faqContent(saved ?? undefined),
    readNow: async (client) => {
      if (!saved) return "";
      const now = (await readFaqs(client)).find((f) => f.id === saved.id);
      if (now) setOnServer(now.screens);
      return faqContent(now);
    },
    write: () => saveHelpFaq(saved?.id ?? null, toFaqSave(draft)),
    onDone,
  });
  // Screens it is on now or is being taken off: a save changes all of them.
  const touched = [...new Set([...onServer, ...draft.screens])];
  const removed = touched.filter((id) => !draft.screens.includes(id));
  const change = (next: Partial<typeof draft>) => {
    if (save.isError) save.reset();
    setDraft((d) => ({ ...d, ...next }));
  };

  return (
    <>
      <EditorFrame
        title={saved ? "Edit question" : "Add question"}
        saving={save.isPending}
        error={save.error}
        onPreview={() => setPreview(true)}
        onCancel={onDone}
        onSave={() => (touched.length > 1 ? setConfirm(true) : save.mutate())}
      >
        <Alert severity="info">{FORMAT_HINT}</Alert>
        <TextField label="Question" value={draft.question} onChange={(e) => change({ question: e.target.value })} fullWidth size="small" />
        <TextField label="Answer" value={draft.answer} onChange={(e) => change({ answer: e.target.value })} multiline minRows={6} fullWidth size="small" />
        <TextField select disabled={save.isPending} label="Who sees it" value={draft.audience} onChange={(e) => change({ audience: e.target.value as HelpFaqSave["audience"] })} fullWidth size="small">
          {AUDIENCES.map((a) => (
            <MenuItem key={a.value} value={a.value}>{a.label}</MenuItem>
          ))}
        </TextField>
        <FormControlLabel
          control={<Checkbox checked={draft.is_common_task} onChange={(e) => change({ is_common_task: e.target.checked })} />}
          label="Common task (work that spans screens)"
        />
        <Autocomplete
          multiple
          disableCloseOnSelect
          disabled={save.isPending}
          options={ALL_SCREENS.map((s) => s.id)}
          groupBy={(id) => groupOf.get(id) ?? ""}
          getOptionLabel={screenName}
          value={draft.screens}
          onChange={(_, value) => change({ screens: value })}
          renderInput={(params) => <TextField {...params} label="Screens" size="small" />}
        />
      </EditorFrame>
      <HelpDrawer
        isOpen={preview}
        onClose={() => setPreview(false)}
        page={{ title: "Preview", sections: [{ heading: draft.question, body: draft.answer }] }}
      />
      <ConfirmScreens
        open={confirm}
        screens={touched}
        removed={removed}
        action="Save"
        onCancel={() => setConfirm(false)}
        onConfirm={() => {
          setConfirm(false);
          save.mutate();
        }}
      />
    </>
  );
}
