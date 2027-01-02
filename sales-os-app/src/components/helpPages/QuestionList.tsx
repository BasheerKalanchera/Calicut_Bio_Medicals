import { useEffect, useRef, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Alert, Box, Button, Chip, Paper, Typography } from "@mui/material";
import ConfirmScreens from "./ConfirmScreens";
import { audienceLabel, errorText, readFaqs, screenNames, toFaqSave } from "./shared";
import { HELP_PAGES_KEY } from "../../hooks/useHelpPages";
import { saveHelpFaq } from "../../services/helpPages";
import type { HelpFaqResponse } from "../../types/api-aliases";

/** Questions, each with Edit and Hide. There is no Delete. `onMove` adds the
 * reorder buttons. */
export default function QuestionList({
  faqs,
  onEdit,
  onMove,
  moving = false,
  opening = false,
  away = false,
}: {
  faqs: HelpFaqResponse[];
  onEdit: (faq: HelpFaqResponse) => void;
  onMove?: (index: number, by: number) => void;
  moving?: boolean;
  opening?: boolean;
  /** The user is on another screen, or an editor covers this list. */
  away?: boolean;
}) {
  const client = useQueryClient();
  const [confirm, setConfirm] = useState<HelpFaqResponse | null>(null);
  const hide = useMutation({
    networkMode: "always",
    // Only the Hidden mark changes, on the question as it is now.
    mutationFn: async (shown: HelpFaqResponse) => {
      const fresh = (await readFaqs(client)).find((f) => f.id === shown.id) ?? shown;
      await saveHelpFaq(shown.id, toFaqSave({ ...fresh, is_hidden: !shown.is_hidden }));
    },
    onSuccess: () => client.invalidateQueries({ queryKey: HELP_PAGES_KEY }),
  });
  const [asking, setAsking] = useState(false);
  // How many times the user has walked away, so a slow read started before
  // then can't open the box after they come back.
  const departures = useRef(0);
  // Read first, so the screens named are the ones it is on now.
  const toggle = useMutation({
    networkMode: "always",
    onMutate: () => departures.current,
    mutationFn: async (shown: HelpFaqResponse) => (await readFaqs(client)).find((f) => f.id === shown.id) ?? shown,
    onSuccess: (fresh, shown, started) => {
      if (fresh.screens.length > 1) {
        if (started !== departures.current) return;
        setConfirm({ ...fresh, is_hidden: shown.is_hidden });
        setAsking(true);
      } else hide.mutate(shown);
    },
  });
  const error = toggle.error ?? hide.error;

  // The box floats above everything, so it must not open once the user has left.
  if (away && asking) setAsking(false);
  const { reset: resetToggle } = toggle;
  const { reset: resetHide } = hide;
  useEffect(() => {
    if (!away) return;
    departures.current += 1;
    resetToggle();
    resetHide();
  }, [away, resetToggle, resetHide]);

  return (
    <>
      {error && <Alert severity="error">{errorText(error)}</Alert>}
      {faqs.length > 0 && (
        <Paper variant="outlined">
          {faqs.map((faq, i) => (
            <Box
              key={faq.id}
              data-testid={`help-question-${faq.id}`}
              sx={{ px: 1.5, py: 1, borderBottom: 1, borderColor: "divider", "&:last-of-type": { borderBottom: 0 }, display: "flex", flexDirection: { xs: "column", sm: "row" }, alignItems: { sm: "center" }, gap: 1 }}
            >
              <Box sx={{ flex: 1, minWidth: 0 }}>
                <Typography variant="body2" sx={{ fontWeight: 700, overflowWrap: "anywhere" }}>{faq.question}</Typography>
                <Typography sx={{ typography: "caption", color: "gray.500", display: "block" }}>
                  {audienceLabel(faq.audience)}
                  {faq.screens.length > 0 && ` · ${screenNames(faq.screens)}`}
                </Typography>
                {faq.is_common_task && <Chip size="small" label="Common task" sx={{ mr: 0.5 }} />}
                {faq.is_hidden && <Chip size="small" label="Hidden" color="warning" />}
              </Box>
              <Box sx={{ display: "flex", flexWrap: "wrap", flexShrink: 0 }}>
                {onMove && (
                  <>
                    <Button size="small" onClick={() => onMove(i, -1)} disabled={moving || i === 0} aria-label={`Move up: ${faq.question}`}>
                      Move up
                    </Button>
                    <Button size="small" onClick={() => onMove(i, 1)} disabled={moving || i === faqs.length - 1} aria-label={`Move down: ${faq.question}`}>
                      Move down
                    </Button>
                  </>
                )}
                <Button size="small" onClick={() => onEdit(faq)} disabled={opening}aria-label={`Edit: ${faq.question}`}>Edit</Button>
                <Button size="small" onClick={() => { resetHide(); toggle.mutate(faq); }} disabled={toggle.isPending || hide.isPending} aria-label={`${faq.is_hidden ? "Show" : "Hide"}: ${faq.question}`}>
                  {faq.is_hidden ? "Show" : "Hide"}
                </Button>
              </Box>
            </Box>
          ))}
        </Paper>
      )}
      <ConfirmScreens
        open={asking}
        screens={confirm?.screens ?? []}
        action={confirm?.is_hidden ? "Show" : "Hide"}
        onCancel={() => setAsking(false)}
        onConfirm={() => {
          if (confirm) hide.mutate(confirm);
          setAsking(false);
        }}
      />
    </>
  );
}
