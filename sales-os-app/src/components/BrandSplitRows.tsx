import { useState } from "react";
import { Box, Button, IconButton, MenuItem, TextField, Typography } from "@mui/material";
import type { BrandResponse } from "../types/api-aliases";
import type { BrandHint, SplitRow } from "../utils/brandPlan";

// A brand's name with its target (or what is left) in grey under it, and the
// below-target or left-for-you note when the planned figure differs.
function BrandLabel({ name, hint }: { name: string; hint: BrandHint | null }) {
  return (
    <Box sx={{ flex: 1, minWidth: 0 }}>
      <Typography variant="body2">{name}</Typography>
      {hint && (
        <Typography variant="caption" color="text.secondary" sx={{ display: "block" }}>{hint.under}</Typography>
      )}
      {hint?.note && (
        <Typography variant="caption" color={hint.note.warning ? "warning.main" : "text.secondary"} sx={{ display: "block" }}>
          {hint.note.text}
        </Typography>
      )}
    </Box>
  );
}

interface Props {
  brands: BrandResponse[];
  rows: SplitRow[];
  onChange: (rows: SplitRow[]) => void;
  hintFor: (brandId: string, planned: number) => BrandHint | null;
  // Shown between the rows and the add-a-brand line.
  children?: React.ReactNode;
}

// One brand split in the Plan & Coverage pop-up: a row per brand, and a line
// to add another.
export default function BrandSplitRows({ brands, rows, onChange, hintFor, children }: Props) {
  const [addBrandId, setAddBrandId] = useState("");
  const [addAmount, setAddAmount] = useState("");
  const unused = brands.filter((b) => !rows.some((r) => r.brand_id === b.id));

  const add = () => {
    if (!addBrandId || !addAmount || rows.some((r) => r.brand_id === addBrandId)) return;
    onChange([...rows, { brand_id: addBrandId, amount: addAmount }]);
    setAddBrandId("");
    setAddAmount("");
  };

  return (
    <>
      {rows.map((s, i) => (
        <Box key={s.brand_id} sx={{ display: "flex", alignItems: "center", gap: 1 }}>
          <BrandLabel
            name={brands.find((b) => b.id === s.brand_id)?.name ?? s.brand_id}
            hint={hintFor(s.brand_id, Number(s.amount) || 0)}
          />
          <TextField
            type="number"
            size="small"
            value={s.amount}
            onChange={(e) => onChange(rows.map((r, j) => (j === i ? { ...r, amount: e.target.value } : r)))}
            slotProps={{ htmlInput: { min: 0, step: "any", style: { textAlign: "right" } } }}
            sx={{ width: "7rem" }}
          />
          <IconButton size="small" onClick={() => onChange(rows.filter((_, j) => j !== i))}>
            <Box component="span" sx={{ fontWeight: 900, lineHeight: 1 }}>×</Box>
          </IconButton>
        </Box>
      ))}

      {children}

      {unused.length > 0 && (
        <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
          <TextField
            select
            size="small"
            value={addBrandId}
            onChange={(e) => setAddBrandId(e.target.value)}
            sx={{ flex: 1 }}
            slotProps={{ select: { displayEmpty: true } }}
          >
            <MenuItem value="">Select brand</MenuItem>
            {unused.map((b) => (
              <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>
            ))}
          </TextField>
          <TextField
            type="number"
            size="small"
            placeholder="Amount"
            value={addAmount}
            onChange={(e) => setAddAmount(e.target.value)}
            sx={{ width: { xs: "6rem", sm: "7rem" } }}
          />
          <Button size="small" sx={{ minWidth: { xs: 0, sm: 64 } }} onClick={add} disabled={!addBrandId || !addAmount}>
            Add
          </Button>
        </Box>
      )}
    </>
  );
}
