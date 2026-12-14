// The boxes' Indian-English setting: calendar weeks start on Monday (Date Format
// Sweep plan D4). Display text elsewhere comes from ./dates.
import "dayjs/locale/en-in";

export const PICKER_LOCALE = "en-in";
export const DATE_BOX_FORMAT = "D MMM YYYY";
export const DATE_TIME_BOX_FORMAT = "D MMM YYYY hh:mm A";

// Date-and-time boxes always open in the centre (`MobileDateTimePicker`): the
// box attached to its field ran under the taskbar on short laptop screens.
//
// The calendar's large header is hidden on date and date-and-time boxes alike.
// On date-and-time its mixed text sizes looked uneven and it did not fit short
// screens; on date it read month first ("Wed, Nov 25"), unlike the rest of the
// app. Pass as `slotProps.toolbar`.
export const PICKER_TOOLBAR = { hidden: true };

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
