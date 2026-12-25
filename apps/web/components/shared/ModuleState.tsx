import { cn } from "cn";
import type { LucideIcon } from "lucide-react";
import type { ReactNode } from "react";

import { type Tone, TONES } from "@/components/status/tones";

interface ModuleStateProps {
  tone?: Tone;
  icon?: LucideIcon;
  title: string;
  children?: ReactNode;
  /** The way out, usually one button. */
  action?: ReactNode;
}

/** Stands in for content that is empty, failed or not available. */
export function ModuleState({ tone = "neutral", icon, title, children, action }: ModuleStateProps) {
  const Icon = icon ?? TONES[tone].icon;
  return (
    <div className="flex gap-3 rounded-lg border bg-card p-4 md:p-5">
      <Icon aria-hidden="true" className={cn("mt-0.5 size-5 shrink-0", TONES[tone].text)} />
      <div className="min-w-0 max-w-prose">
        <p className="text-base font-semibold">{title}</p>
        {children && <div className="mt-1 text-sm text-muted-foreground">{children}</div>}
        {action && <div className="mt-4">{action}</div>}
      </div>
    </div>
  );
}
