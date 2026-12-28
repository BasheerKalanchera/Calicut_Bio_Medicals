import { Box, Typography } from "@mui/material";

// The only formatting help has (In-App Help Editor plan D2, D6): **bold**, and a
// line starting with "- " as a bullet. Everything else shows as typed -- only
// React elements are built, so no web code can get in.
function boldParts(text: string) {
  // With one captured group, every odd piece is what sat between the stars.
  return text.split(/\*\*(.+?)\*\*/).map((part, i) => (i % 2 ? <strong key={i}>{part}</strong> : part));
}

type Block = { bullets: boolean; lines: string[] };

function toBlocks(text: string): Block[] {
  const blocks: Block[] = [];
  let open: Block | null = null;
  for (const line of text.split(/\r?\n/)) {
    if (!line.trim()) {
      open = null; // a blank line ends the paragraph or list
      continue;
    }
    const bullets = line.startsWith("- ");
    if (!open || open.bullets !== bullets) {
      open = { bullets, lines: [] };
      blocks.push(open);
    }
    open.lines.push(bullets ? line.slice(2) : line);
  }
  return blocks;
}

export default function HelpText({ text }: { text: string }) {
  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 1, typography: "body3", color: "gray.600", lineHeight: 1.6 }}>
      {toBlocks(text).map((block, i) =>
        block.bullets ? (
          <Box component="ul" key={i} sx={{ m: 0, pl: 2.5, listStyleType: "disc" }}>
            {block.lines.map((line, j) => (
              <li key={j}>{boldParts(line)}</li>
            ))}
          </Box>
        ) : (
          <Typography key={i} sx={{ fontSize: "inherit", lineHeight: "inherit", whiteSpace: "pre-line" }}>
            {boldParts(block.lines.join("\n"))}
          </Typography>
        ),
      )}
    </Box>
  );
}
