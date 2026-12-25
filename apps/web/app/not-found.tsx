import type { Metadata } from "next";
import Link from "next/link";

import { buttonVariants } from "@/components/ui/button";
import { PAGES } from "@/lib/constants/pages";

export const metadata: Metadata = { title: "Page not found" };

export default function NotFound() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-prose flex-col items-start justify-center gap-4 px-6">
      <h1 className="text-2xl font-bold">Page not found</h1>
      <p className="text-base text-muted-foreground">
        The dashboard has no page at this address. It may contain a typing mistake.
      </p>
      <Link href={PAGES.overview.href} className={buttonVariants()}>
        Go to the overview
      </Link>
    </main>
  );
}
