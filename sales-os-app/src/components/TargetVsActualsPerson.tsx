import type { ReactNode } from "react";
import { Box, IconButton } from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { StatTile } from "./ReportingUI";
import TableOrCards, { TocCell, TocRow } from "./TableOrCards";
import { NoPoDateNote, TileCell, TileGrid, WonBar } from "./TargetVsActualsParts";
import { useAuth } from "../contexts/AuthContext";
import type { TargetVsActualPerson } from "../types/targetPlanning";
import { lakhs, noteSx, numCellSx, percent, personTarget, ratio, rejectedNote } from "../utils/targetVsActuals";

// One person's own screen in Target vs Actuals' Quarter view (Redesign D4,
// D10; Simpler Table D7): their three boxes, By hospital and By brand
// (Planned against Won), and the note on Opportunities with no PO date.

// A name column, an optional target column, then Planned and Won, ending in a
// Total line.
function PlannedWonTable({ heading, rows, totalPlanned, totalWon, targetColumn }: {
  heading: string;
  rows: { key: string; name: string; target?: string | null; planned: string | null; won: string | null; italic?: boolean }[];
  totalPlanned: number;
  totalWon: number;
  targetColumn?: { label: string; total: string | null };
}) {
  return (
    <TableOrCards
      columns={[
        { label: heading },
        ...(targetColumn ? [{ label: targetColumn.label, align: "right" as const }] : []),
        { label: "Planned", align: "right" },
        { label: "Won", align: "right" },
      ]}
    >
      {rows.map((r) => (
        <TocRow key={r.key}>
          <TocCell title sx={r.italic ? { fontStyle: "italic" } : undefined}>{r.name}</TocCell>
          {targetColumn && (
            <TocCell label={targetColumn.label} align="right" sx={numCellSx}>{lakhs(r.target ?? null)}</TocCell>
          )}
          <TocCell label="Planned" align="right" sx={numCellSx}>{lakhs(r.planned)}</TocCell>
          <TocCell label="Won" align="right" sx={numCellSx}>{lakhs(r.won)}</TocCell>
        </TocRow>
      ))}
      <TocRow total shaded>
        <TocCell title>Total</TocCell>
        {targetColumn && (
          <TocCell label={targetColumn.label} align="right" sx={numCellSx}>{lakhs(targetColumn.total)}</TocCell>
        )}
        <TocCell label="Planned" align="right" sx={numCellSx}>{lakhs(String(totalPlanned))}</TocCell>
        <TocCell label="Won" align="right" sx={numCellSx}>{lakhs(String(totalWon))}</TocCell>
      </TocRow>
    </TableOrCards>
  );
}

function sum(values: string[]): number {
  return values.reduce((s, v) => s + parseFloat(v), 0);
}

// "By brand": each brand's target beside Planned and Won (Brand Targets per
// Person D19). A target never split by brand is one line of its own.
function BrandTable({ person }: { person: TargetVsActualPerson }) {
  const { userProfile } = useAuth();
  // The General Manager's column is the SBU's brand targets (D34), which only
  // Admin and the General Manager may read: anyone else gets no column.
  const showTarget = !person.is_general_manager || SBU_BRAND_TARGET_ROLES.has(userProfile?.role_name);
  const targets = person.brands.flatMap((b) => (b.target_lakhs === null ? [] : [b.target_lakhs]));
  const rows: Parameters<typeof PlannedWonTable>[0]["rows"] = person.brands.map((b) => ({
    key: b.brand_id, name: b.brand_name, target: b.target_lakhs, planned: b.planned_lakhs, won: b.won_lakhs,
  }));
  if (notSplitByBrand(person)) {
    rows.push({ key: "not-split", name: "Not split by brand", target: person.target_lakhs, planned: null, won: null, italic: true });
  }
  const total = notSplitByBrand(person) ? person.target_lakhs : targets.length ? String(sum(targets)) : null;

  return (
    <PlannedWonTable
      heading="Brand"
      rows={rows}
      totalPlanned={sum(person.brands.map((b) => b.planned_lakhs))}
      totalWon={sum(person.brands.map((b) => b.won_lakhs))}
      targetColumn={showTarget ? { label: person.is_general_manager ? "SBU target" : "Target", total } : undefined}
    />
  );
}

const SBU_BRAND_TARGET_ROLES = new Set(["Admin", "General Manager"]);

function notSplitByBrand(person: TargetVsActualPerson): boolean {
  return (
    !person.is_general_manager &&
    parseFloat(person.target_lakhs ?? "0") > 0 &&
    person.brands.every((b) => b.target_lakhs === null)
  );
}

export default function TargetVsActualsPerson({
  person,
  sbuTarget,
  periodLabel,
  onBack,
}: {
  person: TargetVsActualPerson;
  sbuTarget: string | null;
  periodLabel: string;
  onBack: () => void;
}) {
  const target = personTarget(person, sbuTarget);
  const wonPct = ratio(person.won_lakhs, person.target_lakhs);
  const hasBrandRows = person.brands.length > 0 || notSplitByBrand(person);
  const rejected = rejectedNote(person);
  // A name sits on a line of its own so a long one wraps rather than pushing the button.
  const section = (title: string, body: ReactNode) => (
    <Box>
      <Box sx={{ typography: "caption", fontWeight: 900, textTransform: "uppercase", color: "gray.500", mb: 0.5 }}>{title}</Box>
      {body}
    </Box>
  );

  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
      {/* Stays at the top while the boxes and tables scroll under it. The
          negative margin and padding stretch its solid background across the
          card's own padding, so nothing shows at the sides. */}
      <Box
        sx={{
          position: "sticky", top: 0, zIndex: 1, bgcolor: "background.paper",
          mx: -2, px: 2, my: -0.5, py: 0.5,
          display: "flex", alignItems: "center", gap: 1, flexWrap: "wrap",
        }}
      >
        <IconButton
          onClick={onBack}
          aria-label="Back"
          sx={{ width: 40, height: 40, color: "gray.600", "&:hover": { bgcolor: "gray.200" } }}
        >
          <ArrowBackIcon fontSize="small" />
        </IconButton>
        <Box sx={{ typography: "body1", fontWeight: 700 }}>{person.display_name}</Box>
        <Box sx={noteSx}>{periodLabel}</Box>
      </Box>

      <TileGrid columns={3}>
        <TileCell><StatTile inGrid label="Target" value={target.value} sublabel={target.note} /></TileCell>
        <TileCell>
          <StatTile inGrid label="Won (paid)" value={lakhs(person.won_lakhs)} sublabel={`${person.own_won_lakhs !== null ? `own ${lakhs(person.own_won_lakhs)} · ` : ""}PO received ${lakhs(person.po_received_lakhs)}`} />
        </TileCell>
        <TileCell wide>
          <StatTile inGrid label="Won % of target" value={percent(wonPct)}>
            <WonBar wonPct={wonPct} />
          </StatTile>
        </TileCell>
      </TileGrid>

      {rejected && <Box sx={noteSx}>{rejected}</Box>}

      {person.customers.length > 0 &&
        section(
          "By customer",
          <PlannedWonTable
            heading="Customer"
            rows={person.customers.map((h) => ({
              key: h.account_id ?? h.account_name,
              name: h.account_name,
              planned: h.planned_lakhs,
              won: h.won_lakhs,
              italic: h.account_id === null,
            }))}
            totalPlanned={sum(person.customers.map((h) => h.planned_lakhs))}
            totalWon={sum(person.customers.map((h) => h.won_lakhs))}
          />,
        )}
      {hasBrandRows && section("By brand", <BrandTable person={person} />)}
      {person.customers.length === 0 && !hasBrandRows && (
        <Box sx={noteSx}>No planned customers or brands to show for this quarter.</Box>
      )}

      {person.no_po_date_count > 0 && (
        <Box sx={{ ...noteSx, borderTop: 1, borderColor: "divider", pt: 1.5 }}>
          <NoPoDateNote count={person.no_po_date_count} />
        </Box>
      )}
    </Box>
  );
}
