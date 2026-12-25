import { cn } from "cn";

/** Placeholder with the size of the content that will replace it. */
export function Skeleton({ className }: { className?: string }) {
  return (
    <span
      aria-hidden="true"
      className={cn("block rounded-md bg-muted motion-safe:animate-pulse", className)}
    />
  );
}
