"use client";

import { useEffect } from "react";

import { ModuleState } from "@/components/shared/ModuleState";
import { Button } from "@/components/ui/button";

interface PageErrorProps {
  error: unknown;
  retry: () => void;
}

/** Catches programming errors of one page. The shell around it keeps working. */
export default function PageError({ error, retry }: PageErrorProps) {
  useEffect(() => console.error(error), [error]);
  return (
    <ModuleState
      tone="critical"
      title="This page stopped working"
      action={<Button onClick={retry}>Try again</Button>}
    >
      The dashboard ran into an unexpected error. The browser console has the details.
    </ModuleState>
  );
}
