"use client";

import { useToday } from "@/hooks/useToday";
import { formatFullTime, formatTime } from "@/lib/format";

/** A time in the viewer's time zone. The full form with the zone is in the tooltip. */
export function Timestamp({ value }: { value: string }) {
  const today = useToday();
  return (
    <time dateTime={value} title={formatFullTime(value)} className="tabular-nums">
      {formatTime(value, today)}
    </time>
  );
}
