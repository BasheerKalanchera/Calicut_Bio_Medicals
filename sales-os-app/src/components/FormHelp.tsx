import { Box, IconButton } from "@mui/material";
import HelpDrawer from "./HelpDrawer";
import useHelpPages from "../hooks/useHelpPages";
import { hasHelp } from "../utils/helpContent";

// The `?` in a pop-up's title bar, and the panel it opens. FormModal places it
// outside its <form>, so nothing here can submit or touch the form.
interface Props {
  helpKey: string;
  isOpen: boolean;
  onOpen: () => void;
  onClose: () => void;
}

export default function FormHelp({ helpKey, isOpen, onOpen, onClose }: Props) {
  const { pages, reload } = useHelpPages();
  const page = pages[helpKey];
  if (!hasHelp(page)) return null;

  return (
    <>
      <IconButton
        type="button"
        onClick={() => {
          reload();
          onOpen();
        }}
        aria-label="Help"
        sx={{ position: "absolute", top: 12, right: 16, width: 36, height: 36, borderRadius: "0.75rem", bgcolor: "gray.50", color: "gray.600", "&:hover": { bgcolor: "gray.100" } }}
      >
        <Box component="span" sx={{ typography: "body1", fontWeight: 900 }}>?</Box>
      </IconButton>
      <HelpDrawer isOpen={isOpen} onClose={onClose} page={page} />
    </>
  );
}
