// The boxes' Indian-English setting: calendar weeks start on Monday (Date Format
// Sweep plan D4). Display text elsewhere comes from ./dates.
import "dayjs/locale/en-in";

export const PICKER_LOCALE = "en-in";
export const DATE_BOX_FORMAT = "D MMM YYYY";
export const DATE_TIME_BOX_FORMAT = "D MMM YYYY hh:mm A";

// Date-and-time boxes always open in the centre (`MobileDateTimePicker`): the
// box attached to its field ran under the taskbar on short laptop screens.
// Their large date-and-time header is hidden on every screen: its mixed text
// sizes looked uneven, and without it the box fits short screens.
// Pass as `slotProps.toolbar`.
export const DATE_TIME_TOOLBAR = { hidden: true };

// `sx` for each box of a from/to filter pair: one size on laptop and phone.
// Text and buttons are a little smaller so "31 Dec 2026" fits and the two
// still share one line on a phone.
export const DATE_PAIR_BOX_SX = {
  width: 165,
  minWidth: 0,
  "& .MuiPickersInputBase-root": { typography: "body2", pl: 1, pr: 0.5 },
  "& .MuiIconButton-root": { p: 0.25 },
  // MUI pulls the calendar button outwards to suit the default padding; with
  // the smaller padding here that would push it over the border.
  "& .MuiIconButton-edgeEnd": { mr: 0 },
};
