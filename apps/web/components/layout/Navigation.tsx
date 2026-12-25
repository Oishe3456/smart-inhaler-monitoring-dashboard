"use client";

import { cn } from "cn";
import Link from "next/link";
import { usePathname } from "next/navigation";

import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import { useSession } from "@/features/session/SessionProvider";
import { PAGES } from "@/lib/constants/pages";

interface NavigationProps {
  /** Icons only on tablets, icons with labels on desktops. */
  isCollapsible?: boolean;
  onNavigate?: () => void;
}

export function Navigation({ isCollapsible = false, onNavigate }: NavigationProps) {
  const pathname = usePathname();
  const { hrefFor } = useSession();
  return (
    <nav aria-label="Main" className="p-3">
      <ul className="grid gap-1">
        {Object.values(PAGES).map(({ href, title, icon: Icon }) => {
          const isCurrent = pathname === href;
          const link = (
            <Link
              href={hrefFor(href)}
              aria-current={isCurrent ? "page" : undefined}
              onClick={onNavigate}
              className={cn(
                "flex min-h-10 items-center gap-3 rounded-lg px-3 py-1.5 text-base leading-snug transition-colors duration-150 pointer-coarse:min-h-11",
                isCollapsible && "md:max-lg:justify-center md:max-lg:px-0",
                isCurrent
                  ? "bg-accent font-semibold text-accent-foreground"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground",
              )}
            >
              <Icon aria-hidden="true" className="size-5 shrink-0" />
              <span className={cn(isCollapsible && "md:max-lg:sr-only")}>{title}</span>
            </Link>
          );
          return (
            <li key={href}>
              {isCollapsible ? (
                <Tooltip>
                  <TooltipTrigger asChild>{link}</TooltipTrigger>
                  <TooltipContent side="right" className="lg:hidden">
                    {title}
                  </TooltipContent>
                </Tooltip>
              ) : (
                link
              )}
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
