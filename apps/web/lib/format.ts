/** Times arrive in UTC and are shown in the viewer's own time zone (A-06). */

const LOCALE = "en-GB";

const time = new Intl.DateTimeFormat(LOCALE, {
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
});

const day = new Intl.DateTimeFormat(LOCALE, { day: "numeric", month: "short", year: "numeric" });

const dateTime = new Intl.DateTimeFormat(LOCALE, {
  day: "numeric",
  month: "short",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
});

const full = new Intl.DateTimeFormat(LOCALE, {
  day: "numeric",
  month: "long",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
  timeZoneName: "short",
});

export function formatDay(date: Date): string {
  return day.format(date);
}

/** Time of day, with the date added when it is not `today` (a day from `formatDay`). */
export function formatTime(value: string, today: string): string {
  const date = new Date(value);
  const timeOfDay = time.format(date);
  return formatDay(date) === today ? timeOfDay : `${formatDay(date)}, ${timeOfDay}`;
}

export function formatDateTime(value: string): string {
  return dateTime.format(new Date(value));
}

export function formatFullTime(value: string): string {
  return full.format(new Date(value));
}
