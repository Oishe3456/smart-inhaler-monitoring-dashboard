"use client";

import { cn } from "cn";
import Link from "next/link";

import { Card } from "@/components/shared/Card";
import { Timestamp } from "@/components/shared/Timestamp";
import { DataModeBadge } from "@/components/status/DataModeBadge";
import { TONES } from "@/components/status/tones";
import { useSession } from "@/features/session/SessionProvider";
import type { ModuleProvenance } from "@/lib/api/types";
import { PAGES } from "@/lib/constants/pages";

import type { ModuleSummary } from "./summaries";

interface ModuleSummaryCardProps {
  summary: ModuleSummary;
  provenance: ModuleProvenance;
}

/** Latest result of one module. The whole card leads to the module page. */
export function ModuleSummaryCard({ summary, provenance }: ModuleSummaryCardProps) {
  const { hrefFor } = useSession();
  const { title, href } = PAGES[summary.key];
  const { icon: Icon, text } = TONES[summary.tone];
  return (
    <Card
      as="article"
      title={
        <Link href={hrefFor(href)} className="after:absolute after:inset-0 after:rounded-lg">
          {title}
        </Link>
      }
      aside={<DataModeBadge mode={summary.mode} />}
      className="relative transition-colors duration-150 hover:border-input"
    >
      <div className="flex gap-2.5">
        <Icon aria-hidden="true" className={cn("mt-0.5 size-6 shrink-0", text)} />
        <div>
          <p className="text-xl leading-tight font-bold text-balance">{summary.headline}</p>
          {summary.detail && (
            <p className="mt-1 text-sm text-muted-foreground">{summary.detail}</p>
          )}
        </div>
      </div>
      <p className="mt-auto border-t pt-3 text-sm text-muted-foreground">
        {provenance.source ? (
          <>
            <span translate="no" className="block truncate">
              {provenance.source.source_id}
            </span>
            {provenance.last_measured_at && (
              <span className="block">
                Measured <Timestamp value={provenance.last_measured_at} />
              </span>
            )}
          </>
        ) : (
          "No records in this session"
        )}
      </p>
    </Card>
  );
}
