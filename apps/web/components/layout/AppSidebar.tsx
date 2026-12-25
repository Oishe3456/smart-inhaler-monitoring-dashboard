import { InhalerMark } from "./InhalerMark";
import { Navigation } from "./Navigation";

/** Desktop: icons with labels. Tablet: icons only. Mobile: replaced by the drawer in the header. */
export function AppSidebar() {
  return (
    <aside
      aria-label="Sidebar"
      className="sticky top-0 hidden h-dvh shrink-0 flex-col overflow-y-auto border-r bg-card md:flex md:w-16 lg:w-64"
    >
      <SidebarBrand isCollapsible />
      <Navigation isCollapsible />
    </aside>
  );
}

export function SidebarBrand({ isCollapsible = false }: { isCollapsible?: boolean }) {
  return (
    <div className="flex h-14 shrink-0 items-center gap-3 px-3.5">
      <span className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-primary text-primary-foreground">
        <InhalerMark className="size-5.5" />
      </span>
      <span className={isCollapsible ? "md:max-lg:sr-only" : undefined}>
        <span className="block text-sm leading-tight font-semibold">Prototype</span>
        <span className="block text-xs leading-tight text-muted-foreground">
          Not a medical device
        </span>
      </span>
    </div>
  );
}
