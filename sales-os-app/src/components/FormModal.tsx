import { useState, useEffect, useRef, type ReactNode, type FormEvent } from "react";
import {
  Box,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Alert,
} from "@mui/material";
import useIsPhone from "../hooks/useIsPhone";
import FormHelp from "./FormHelp";
import { SilentModalError } from "../lib/formErrors";

// A half-filled date box reads as "no date" to its screen, so saving would blank
// a stored date without a word. It turns red only after the person leaves it,
// which is too late for Save -- so look at its parts as well. A red box holds a
// day that isn't allowed.
function dateBoxProblem(form: HTMLElement | null): string | null {
  const box = [...(form?.querySelectorAll(".MuiPickersTextField-root") ?? [])].find((field) => {
    const parts = [...field.querySelectorAll('[role="spinbutton"]')];
    const empty = parts.filter((part) => part.getAttribute("aria-valuetext") === "Empty").length;
    return (empty > 0 && empty < parts.length) || field.querySelector(".Mui-error") !== null;
  });
  if (!box) return null;
  const text = box.querySelector("label")?.textContent ?? "the date";
  const label = text.replace(/[\s*]+$/, "");
  // A required date (label ends in *) can't be left blank, so don't offer that.
  const fix = /\*\s*$/.test(text) ? "complete it or pick an allowed day" : "complete it, pick an allowed day, or clear it";
  return `Please check ${label}: ${fix}.`;
}

interface FormModalProps {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  onSubmit: () => Promise<void>;
  submitLabel?: string;
  children: ReactNode;
  // MUI nested-dialog caveat: when this FormModal stays open underneath a second,
  // nested FormModal (e.g. an "Add Product" sub-dialog), its focus trap fights the
  // inner dialog's for focus on every re-render -- kicking focus out of the inner
  // dialog's inputs after each keystroke. Pass true while the nested dialog is open
  // to stand this dialog's trap down; MUI's own documented fix for nested modals.
  disableEnforceFocus?: boolean;
  // Paper max width; defaults to the standard narrow form. The hospital-wise
  // target plan dialog passes a wider one for its hospital list.
  maxWidth?: string;
  // An optional second action beside the main one (e.g. "Save draft"). Runs
  // through the same saving/error handling as onSubmit, and closes on success.
  secondaryAction?: { label: string; onClick: () => Promise<void> };
  // True while a save started from a button inside the form (e.g. the
  // duplicate warning's "Create Anyway") is in flight -- that save doesn't
  // run through onSubmit, so the dialog can't see it on its own. Greys out
  // the footer buttons and blocks closing, same as its own saving state.
  busy?: boolean;
  // Greys out only the main (submit) button -- Cancel stays usable. For a pop-up
  // that must show something first (e.g. the Product Deactivate counts).
  submitDisabled?: boolean;
  // A help_page view_id: puts a `?` in the title bar once that help exists.
  helpKey?: string;
}

export default function FormModal({
  isOpen,
  onClose,
  title,
  onSubmit,
  submitLabel = "Save",
  children,
  disableEnforceFocus,
  maxWidth = "28rem",
  secondaryAction,
  busy = false,
  submitDisabled = false,
  helpKey,
}: FormModalProps) {
  const [helpOpen, setHelpOpen] = useState(false);
  const [submittingSelf, setSubmitting] = useState(false);
  const submitting = submittingSelf || busy;
  const [error, setError] = useState<string | null>(null);
  // On a phone the pop-up fills the screen (Frontend standards §6.11 rule 3).
  const phone = useIsPhone();

  useEffect(() => {
    if (isOpen) setError(null);
    else setHelpOpen(false);
  }, [isOpen]);

  // Blocks a second press that lands before the re-render disabling the
  // buttons (docs/Duplicate-Hospital-Prevention-Implementation-Plan.md, Part A).
  const runningRef = useRef(false);
  const formRef = useRef<HTMLFormElement>(null);

  const runAction = async (action: () => Promise<void>) => {
    if (runningRef.current || busy) return;
    const problem = dateBoxProblem(formRef.current);
    if (problem) {
      setError(problem);
      return;
    }
    runningRef.current = true;
    setSubmitting(true);
    setError(null);
    try {
      await action();
      onClose();
    } catch (err) {
      if (!(err instanceof SilentModalError)) {
        const axiosErr = err as { response?: { data?: { detail?: string } }; message?: string };
        setError(axiosErr.response?.data?.detail ?? axiosErr.message ?? "Something went wrong");
      }
    } finally {
      runningRef.current = false;
      setSubmitting(false);
    }
  };

  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    void runAction(onSubmit);
  };

  return (
    <Dialog
      open={isOpen}
      onClose={() => { if (!submitting) onClose(); }}
      fullWidth
      fullScreen={phone}
      maxWidth={false}
      // The help panel needs the focus while it is open over this pop-up.
      disableEnforceFocus={disableEnforceFocus || helpOpen}
      slotProps={{ paper: { sx: { maxWidth: phone ? "none" : maxWidth } } }}
    >
      {helpKey && (
        <FormHelp helpKey={helpKey} isOpen={helpOpen} onOpen={() => setHelpOpen(true)} onClose={() => setHelpOpen(false)} />
      )}
      <Box
        component="form"
        ref={formRef}
        onSubmit={handleSubmit}
        // A refusal's red box goes away as soon as the person changes anything,
        // so it never describes a form that has since been corrected. Typing and
        // ticking bubble up as change/input events; a drop-down choice is a click
        // on an option (its menu sits in a portal, but React events still bubble
        // to this form). A button (Add, ×, a date's Clear) changes the form
        // without any of those, so any button click counts too; Save clears
        // the old message and sets it again if it still applies. The date box
        // also needs its calendar day and its own typing keys listed here.
        onChange={() => setError(null)}
        onInput={() => setError(null)}
        onClick={(e) => {
          if ((e.target as HTMLElement).closest('button, [role="option"], [role="gridcell"]')) setError(null);
        }}
        onKeyDown={(e) => {
          const tag = (e.target as HTMLElement).tagName;
          const inDatePart = (e.target as HTMLElement).getAttribute("role") === "spinbutton";
          if (inDatePart && /^(\d|[a-z]|Backspace|Delete|Arrow(Up|Down))$/i.test(e.key)) setError(null);
          if (e.key === "Enter" && tag === "INPUT") {
            e.preventDefault();
          }
        }}
        // A plain <form> here breaks the flex chain Dialog's Paper relies on to let
        // DialogContent scroll independently -- without display:flex/minHeight:0/
        // overflow:hidden here, the whole dialog (title + fields + actions) scrolls
        // as one block instead of just the fields, hiding the header/buttons on a
        // long form. Restoring the flex column + min-height:0 lets DialogContent's
        // own overflowY:auto (MUI's default) take over as intended. flex:1 fills
        // a full-screen phone pop-up, so the buttons sit at the bottom.
        sx={{ display: "flex", flexDirection: "column", flex: 1, minHeight: 0, overflow: "hidden" }}
      >
        <DialogTitle component="h3" sx={helpKey ? { pr: 8 } : undefined}>{title}</DialogTitle>
        {error && (
          // Deliberately outside DialogContent -- a sibling flex item, not part of the
          // scrollable fields area, so the error stays visible without scrolling up to it.
          <Alert severity="error" sx={{ mx: 3, mb: 1.5 }}>
            {error}
          </Alert>
        )}
        <DialogContent>
          {/* MUI removes DialogContent's own top padding whenever it directly
              follows DialogTitle (its title's bottom padding is assumed to be
              enough gap on its own) -- but an outlined TextField's floating
              label pokes upward past its box, so with no error Alert above it
              the first field's label sits nearly flush against the title.
              pt here is padding on this Box, a plain child, so it's untouched
              by that adjacent-sibling rule and always applies. */}
          <Box sx={{ display: "flex", flexDirection: "column", gap: "1rem", pt: 1.5 }}>
            {children}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button type="button" onClick={onClose} disabled={submitting} color="inherit">
            Cancel
          </Button>
          {secondaryAction && (
            <Button type="button" variant="outlined" onClick={() => void runAction(secondaryAction.onClick)} disabled={submitting}>
              {secondaryAction.label}
            </Button>
          )}
          <Button type="submit" variant="contained" disabled={submitting || submitDisabled}>
            {submitting ? "Saving..." : submitLabel}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  );
}
