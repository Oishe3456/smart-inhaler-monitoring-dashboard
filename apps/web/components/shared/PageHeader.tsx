"use client";

import { cn } from "cn";
import { RefreshCw } from "lucide-react";

import { Button } from "@/components/ui/button";
import { useSession } from "@/features/session/SessionProvider";

export function PageHeader({ title, description }: { title: string; description: string }) {
  const { refresh, isRefreshing } = useSession();
  return (
    <div className="mb-6 flex items-start justify-between gap-4">
      <div>
        <h1 className="text-2xl leading-tight font-bold">{title}</h1>
        <p className="mt-1 max-w-prose text-base text-muted-foreground">{description}</p>
      </div>
      <Button variant="outline" onClick={refresh} aria-busy={isRefreshing}>
        <RefreshCw
          aria-hidden="true"
          className={cn(isRefreshing && "motion-safe:animate-spin")}
        />
        Refresh
      </Button>
    </div>
  );
}
