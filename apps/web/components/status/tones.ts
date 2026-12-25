import {
  CircleCheck,
  CircleDashed,
  Info,
  type LucideIcon,
  OctagonAlert,
  TriangleAlert,
} from "lucide-react";

export type Tone = "ok" | "warning" | "critical" | "info" | "neutral";

/** Icon and colours of a status. The icon carries the meaning for people who cannot see colour. */
export const TONES: Record<Tone, { icon: LucideIcon; text: string; surface: string }> = {
  ok: { icon: CircleCheck, text: "text-ok", surface: "bg-ok-surface" },
  warning: { icon: TriangleAlert, text: "text-warning", surface: "bg-warning-surface" },
  critical: { icon: OctagonAlert, text: "text-critical", surface: "bg-critical-surface" },
  info: { icon: Info, text: "text-info", surface: "bg-info-surface" },
  neutral: { icon: CircleDashed, text: "text-muted-foreground", surface: "bg-muted" },
};
