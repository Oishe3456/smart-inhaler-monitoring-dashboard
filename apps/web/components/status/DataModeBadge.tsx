import { cn } from "cn";
import { CircleDashed, FlaskConical, Layers, type LucideIcon, RadioTower } from "lucide-react";

import type { AggregateMode } from "@/lib/api/types";

const MODES: Record<AggregateMode, { label: string; icon: LucideIcon; look: string }> = {
  SIMULATED: {
    label: "SIMULATED",
    icon: FlaskConical,
    look: "border-simulated bg-simulated text-simulated-foreground",
  },
  MIXED: {
    label: "MIXED – includes simulated data",
    icon: Layers,
    look: "border-simulated bg-simulated-stripes text-simulated-foreground",
  },
  REAL: {
    label: "REAL",
    icon: RadioTower,
    look: "border-foreground bg-foreground text-card",
  },
  NO_DATA: {
    label: "NO DATA",
    icon: CircleDashed,
    look: "border-input bg-card text-muted-foreground",
  },
};

interface DataModeBadgeProps {
  mode: AggregateMode;
  /** `lg` is the indicator in the header, `sm` marks a single module. */
  size?: "sm" | "lg";
  className?: string;
}

/** Whether values are simulated or real. The most important status in the dashboard (BR-04). */
export function DataModeBadge({ mode, size = "sm", className }: DataModeBadgeProps) {
  const { label, icon: Icon, look } = MODES[mode];
  return (
    <span
      className={cn(
        "inline-flex shrink-0 items-center border font-bold whitespace-nowrap",
        size === "lg"
          ? "h-10 gap-2 rounded-lg px-4 text-lg tracking-wide"
          : "gap-1 rounded-md px-1.5 py-px text-xs tracking-wide",
        look,
        className,
      )}
    >
      <Icon aria-hidden="true" className={size === "lg" ? "size-5" : "size-3.5"} />
      <span className="sr-only">Data mode:</span>
      <span>{label}</span>
    </span>
  );
}
