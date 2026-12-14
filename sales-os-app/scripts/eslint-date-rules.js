// Lint rules that stop dates drifting back into several styles (Date Format
// Sweep plan D6 and D9; Frontend standards "Dates and times"). Run by
// `npm run lint`, which the pre-commit hook runs. src/utils/dates.ts and
// src/components/DateBox.tsx are the two shared places and are not checked
// (eslint.config.js).
//
//   dates/shared-format  no formatting a date outside utils/dates.ts, and no
//                        date box outside components/DateBox.tsx
//   dates/no-raw-date    no stored date (a name ending _date or _at, or
//                        as_of) put on screen as it is
//
// Both work from names and method calls, so they can't catch everything: a date
// held under another name gets through. The E2E visual date check covers that.

const PICKERS = "@mui/x-date-pickers";
const PICKER_SETUP = [`${PICKERS}/LocalizationProvider`, `${PICKERS}/AdapterDayjs`];
const DATE_INPUT_TYPES = ["date", "datetime-local", "time", "month", "week"];
const DATE_OPTIONS = ["day", "month", "year", "hour", "minute", "weekday", "dateStyle", "timeStyle"];
// The stored form, used for API keys and comparisons rather than for reading.
const STORED_FORMAT = "YYYY-MM-DD";
const RAW_DATE_NAME = /(_(date|at)|^as_of)$/;
const TEXT_PROPS = ["value", "label", "title", "primary", "secondary", "subheader", "subtitle", "helperText", "alt", "aria-label"];
// These take the stored date and do their own display.
const DATE_INPUTS = ["DateBox", "DateTimeBox", "TextField", "input"];
const CUTS_TEXT = ["slice", "substring", "substr", "split", "replace", "toString", "at"];

const nameOf = (node) => (node?.type === "Identifier" ? node.name : node?.type === "MemberExpression" && !node.computed ? node.property.name : null);

function isDateMethodCall(node) {
  const method = nameOf(node.callee);
  if (["toLocaleDateString", "toLocaleTimeString", "toDateString", "toTimeString", "toUTCString"].includes(method)) return true;
  // toLocaleString also formats numbers: refuse it only when it is plainly a date.
  if (method === "toLocaleString") {
    const target = node.callee.object;
    if (target.type === "NewExpression" && target.callee.name === "Date") return true;
    if (RAW_DATE_NAME.test(nameOf(target) ?? "")) return true;
    return node.arguments[1]?.properties?.some((p) => DATE_OPTIONS.includes(p.key?.name)) ?? false;
  }
  if (method === "format") {
    const arg = node.arguments[0];
    const text = arg?.type === "Literal" ? arg.value : arg?.type === "TemplateLiteral" ? arg.quasis.map((q) => q.value.raw).join("") : null;
    return typeof text === "string" && text !== STORED_FORMAT && /[DMYHhd]|mm/.test(text);
  }
  return false;
}

const sharedFormat = {
  meta: {
    type: "problem",
    schema: [],
    messages: {
      format: "Show dates through utils/dates.ts (formatDate, formatDateTime, formatTime), not a format of this screen's own.",
      box: "Use DateBox or DateTimeBox from components/DateBox.tsx for a date box.",
    },
  },
  create(context) {
    return {
      CallExpression(node) {
        if (node.callee.type === "MemberExpression" && isDateMethodCall(node)) context.report({ node, messageId: "format" });
      },
      "MemberExpression[object.name='Intl'][property.name='DateTimeFormat']"(node) {
        context.report({ node, messageId: "format" });
      },
      ImportDeclaration(node) {
        const source = node.source.value;
        if (source.startsWith(PICKERS) && !PICKER_SETUP.includes(source)) context.report({ node, messageId: "box" });
      },
      JSXAttribute(node) {
        if (node.name.name === "type" && DATE_INPUT_TYPES.includes(node.value?.value)) context.report({ node, messageId: "box" });
      },
    };
  },
};

// Follows the value outwards through `??`, `? :`, `${}` and the like, and says
// whether it ends up as text on screen. Any other function call (formatDate
// among them) ends the trail.
function reachesScreen(node) {
  let child = node;
  for (let parent = node.parent; parent; child = parent, parent = parent.parent) {
    switch (parent.type) {
      case "ChainExpression":
      case "TSNonNullExpression":
      case "TSAsExpression":
      case "TemplateLiteral":
        break;
      case "LogicalExpression":
        if (parent.operator === "&&" && child === parent.left) return false;
        break;
      case "ConditionalExpression":
        if (child === parent.test) return false;
        break;
      case "BinaryExpression":
        if (parent.operator !== "+") return false;
        break;
      case "MemberExpression": {
        if (child !== parent.object) return false;
        // value.slice(0, 10), value.split("T")[0]
        if (parent.computed) break;
        const call = parent.parent;
        if (!CUTS_TEXT.includes(parent.property.name) || call?.type !== "CallExpression" || call.callee !== parent) return false;
        parent = call;
        break;
      }
      case "CallExpression":
        if (parent.callee.name !== "String") return false;
        break;
      case "JSXExpressionContainer": {
        const holder = parent.parent;
        if (holder.type !== "JSXAttribute") return true;
        return TEXT_PROPS.includes(holder.name.name) && !DATE_INPUTS.includes(holder.parent.name.name);
      }
      case "Property":
        // { label: "Bid Date", value: p.bid_date } -- a list of fields to show.
        return child === parent.value && parent.key.name === "value" && parent.parent.properties.some((p) => p.key?.name === "label");
      default:
        return false;
    }
  }
  return false;
}

const noRawDate = {
  meta: {
    type: "problem",
    schema: [],
    messages: { raw: "'{{name}}' is a stored date: show it with formatDate or formatDateTime (utils/dates.ts)." },
  },
  create(context) {
    function check(node) {
      const name = nameOf(node);
      if (name && RAW_DATE_NAME.test(name) && reachesScreen(node)) context.report({ node, messageId: "raw", data: { name } });
    }
    return { Identifier: check, MemberExpression: check };
  },
};

export default { rules: { "shared-format": sharedFormat, "no-raw-date": noRawDate } };
