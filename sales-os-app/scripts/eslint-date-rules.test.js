// @vitest-environment node
import { describe, it } from "vitest";
import { RuleTester } from "eslint";
import dates from "./eslint-date-rules.js";

RuleTester.describe = describe;
RuleTester.it = it;

const tester = new RuleTester({ languageOptions: { parserOptions: { ecmaFeatures: { jsx: true } } } });
const refused = (code, messageId) => ({ code, errors: [{ messageId }] });

tester.run("shared-format", dates.rules["shared-format"], {
  valid: [
    'const key = day.format("YYYY-MM-DD");',
    'const money = value.toLocaleString("en-IN");',
    "const text = formatDate(opp.po_date);",
    'const text = new Intl.NumberFormat("en-IN").format(value);',
    'import { LocalizationProvider } from "@mui/x-date-pickers/LocalizationProvider";',
    '<TextField type="number" />;',
  ],
  invalid: [
    refused('new Date(x).toLocaleDateString("en-IN");', "format"),
    refused("new Date(x).toLocaleString();", "format"),
    refused('when.toLocaleString("en-IN", { month: "short" });', "format"),
    refused('new Intl.DateTimeFormat("en-IN");', "format"),
    refused('dayjs(x).format("DD/MM/YYYY");', "format"),
    refused("dayjs(x).format(`D MMM`);", "format"),
    refused('import { DatePicker } from "@mui/x-date-pickers/DatePicker";', "box"),
    refused('<TextField type="date" />;', "box"),
    refused('<input type="datetime-local" />;', "box"),
  ],
});

tester.run("no-raw-date", dates.rules["no-raw-date"], {
  valid: [
    "<p>{formatDate(opp.po_date)}</p>;",
    "<p>{opp.po_date && <span>set</span>}</p>;",
    '<p>{opp.po_date ? "Yes" : "No"}</p>;',
    "<Row key={save.changed_at} />;",
    "<DateBox value={opp.po_date} />;",
    "const body = { due_date: form.due_date };",
    "<p>{opp.po_number}</p>;",
  ],
  invalid: [
    refused("<p>{opp.po_date}</p>;", "raw"),
    refused('<Field label="PO Date" value={opp.po_date} />;', "raw"),
    refused('<p>{opp.po_date ?? "—"}</p>;', "raw"),
    refused("<p>{row.created_at.slice(0, 10)}</p>;", "raw"),
    refused('<p>{row.created_at.split("T")[0]}</p>;', "raw"),
    refused("<p>{`Due ${r.due_date}`}</p>;", "raw"),
    refused("<p>{row.last_at && ` · seen ${row.last_at}`}</p>;", "raw"),
    refused('const fields = [{ label: "Bid Date", value: p.bid_date }];', "raw"),
    refused("<p>{due_date}</p>;", "raw"),
    refused("<p>as of {data.as_of}</p>;", "raw"),
  ],
});
