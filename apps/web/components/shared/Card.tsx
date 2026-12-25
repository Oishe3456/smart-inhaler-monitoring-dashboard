import { cn } from "cn";
import { type ReactNode, useId } from "react";

interface CardProps {
  as?: "section" | "article";
  title: ReactNode;
  /** Shown at the end of the title row, usually a badge. */
  aside?: ReactNode;
  className?: string;
  children: ReactNode;
}

/** The one surface that content sits on. Its title names the region for screen readers. */
export function Card({ as: Element = "section", title, aside, className, children }: CardProps) {
  const titleId = useId();
  return (
    <Element
      aria-labelledby={titleId}
      className={cn("@container flex flex-col gap-4 rounded-lg border bg-card p-4 md:p-5", className)}
    >
      {/* Too narrow for title and badge: stack them, so that cards in one row stay aligned */}
      <div className="flex flex-col items-start gap-x-3 gap-y-1.5 @min-[13rem]:min-h-6 @min-[13rem]:flex-row @min-[13rem]:items-center @min-[13rem]:justify-between">
        <h2 id={titleId} className="text-base font-semibold">
          {title}
        </h2>
        {aside}
      </div>
      {children}
    </Element>
  );
}
