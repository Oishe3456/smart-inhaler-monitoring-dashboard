import { cn } from "cn";
import type { LucideIcon } from "lucide-react";
import type { ReactNode } from "react";

import { type Tone, TONES } from "./tones";

interface StatusBadgeProps {
  tone: Tone;
  /** Replaces the default icon of the tone. */
  icon?: LucideIcon;
  children: ReactNode;
}

export function StatusBadge({ tone, icon, children }: StatusBadgeProps) {
  const { icon: defaultIcon, text, surface } = TONES[tone];
  const Icon = icon ?? defaultIcon;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-md px-2 py-0.5 text-sm font-semibold whitespace-nowrap",
        text,
        surface,
      )}
    >
      <Icon aria-hidden="true" className="size-4 shrink-0" />
      {children}
    </span>
  );
}
