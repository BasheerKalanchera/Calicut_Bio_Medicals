import { Box, Typography } from "@mui/material";

// The only formatting help has: **bold**, a line starting with "- " as a bullet,
// and a line starting with "1. " as a numbered step (How do I page plan D25).
// Everything else shows as typed -- only React elements are built, so no web
// code can get in.
function boldParts(text: string) {
  // With one captured group, every odd piece is what sat between the stars.
  return text.split(/\*\*(.+?)\*\*/).map((part, i) => (i % 2 ? <strong key={i}>{part}</strong> : part));
}

type Step = { value: number; text: string; bullets: string[] };
type Block =
  | { kind: "text" | "bullets"; lines: string[] }
  | { kind: "steps"; steps: Step[] };

const STEP = /^(\d+)\. (.*)$/;

function toBlocks(text: string): Block[] {
  const blocks: Block[] = [];
  let open: Block | null = null;
  for (const line of text.split(/\r?\n/)) {
    if (!line.trim()) {
      open = null; // a blank line ends the paragraph or list
      continue;
    }
    const step = STEP.exec(line);
    if (step) {
      if (open?.kind !== "steps") {
        open = { kind: "steps", steps: [] };
        blocks.push(open);
      }
      open.steps.push({ value: Number(step[1]), text: step[2], bullets: [] });
      continue;
    }
    const kind = line.startsWith("- ") ? "bullets" : "text";
    const content = kind === "bullets" ? line.slice(2) : line;
    // Bullets straight after a step sit under it.
    if (kind === "bullets" && open?.kind === "steps") {
      open.steps[open.steps.length - 1].bullets.push(content);
      continue;
    }
    if (!open || open.kind !== kind) {
      open = { kind, lines: [] };
      blocks.push(open);
    }
    open.lines.push(content);
  }
  return blocks;
}

function Bullets({ lines }: { lines: string[] }) {
  return (
    <Box component="ul" sx={{ m: 0, pl: 2.5, listStyleType: "disc" }}>
      {lines.map((line, i) => (
        <li key={i}>{boldParts(line)}</li>
      ))}
    </Box>
  );
}

export default function HelpText({ text }: { text: string }) {
  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 1, typography: "body3", color: "gray.600", lineHeight: 1.6 }}>
      {toBlocks(text).map((block, i) => {
        if (block.kind === "steps") {
          return (
            <Box component="ol" key={i} sx={{ m: 0, pl: 3, listStyleType: "decimal", "& > li + li": { mt: 0.5 } }}>
              {block.steps.map((step, j) => (
                <li key={j} value={step.value}>
                  {boldParts(step.text)}
                  {step.bullets.length > 0 && <Bullets lines={step.bullets} />}
                </li>
              ))}
            </Box>
          );
        }
        if (block.kind === "bullets") return <Bullets key={i} lines={block.lines} />;
        return (
          <Typography key={i} sx={{ fontSize: "inherit", lineHeight: "inherit", whiteSpace: "pre-line" }}>
            {boldParts(block.lines.join("\n"))}
          </Typography>
        );
      })}
    </Box>
  );
}
