"use client";

import type { ReactNode } from "react";

import { TooltipProvider } from "@/components/ui/tooltip";
import { SelectionFailure } from "@/features/session/SelectionFailure";
import { SessionProvider } from "@/features/session/SessionProvider";
import { PROTOTYPE_NOTICE } from "@/lib/constants/notices";

import { AppHeader } from "./AppHeader";
import { AppSidebar } from "./AppSidebar";
import { OutageBanner } from "./OutageBanner";

/** Frame around every page. */
export function AppShell({ children }: { children: ReactNode }) {
  return (
    <SessionProvider>
      <TooltipProvider delayDuration={300}>
        <a
          href="#content"
          className="fixed top-2 left-2 z-50 -translate-y-20 rounded-lg bg-primary px-4 py-2 font-semibold text-primary-foreground focus:translate-y-0"
        >
          Skip to content
        </a>
        <div className="flex min-h-dvh">
          <AppSidebar />
          <div className="flex min-w-0 flex-1 flex-col">
            <AppHeader />
            <OutageBanner />
            <main
              id="content"
              tabIndex={-1}
              className="mx-auto w-full max-w-360 flex-1 px-4 py-6 outline-none md:px-6"
            >
              <SelectionFailure />
              {children}
            </main>
            <footer className="border-t px-4 py-4 text-sm text-muted-foreground md:px-6">
              {PROTOTYPE_NOTICE}
            </footer>
          </div>
        </div>
      </TooltipProvider>
    </SessionProvider>
  );
}
