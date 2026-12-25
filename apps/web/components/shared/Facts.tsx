import { cn } from "cn";
import type { ReactNode } from "react";

/** Name and value pairs. */
export function Facts({ className, children }: { className?: string; children: ReactNode }) {
  return <dl className={cn("grid gap-x-6 gap-y-4", className)}>{children}</dl>;
}

export function Fact({ name, children }: { name: string; children: ReactNode }) {
  return (
    <div className="min-w-0">
      <dt className="text-sm text-muted-foreground">{name}</dt>
      <dd className="mt-0.5 text-base font-semibold break-words tabular-nums">{children}</dd>
    </div>
  );
}
