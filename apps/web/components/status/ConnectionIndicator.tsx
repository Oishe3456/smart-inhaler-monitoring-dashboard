import { cn } from "cn";
import { LoaderCircle, type LucideIcon, Wifi, WifiOff } from "lucide-react";

import type { ConnectionState } from "@/hooks/useConnection";

const STATES: Record<ConnectionState, { label: string; icon: LucideIcon; look: string }> = {
  CONNECTING: { label: "Connecting", icon: LoaderCircle, look: "text-muted-foreground" },
  ONLINE: { label: "Online", icon: Wifi, look: "text-ok" },
  OFFLINE: { label: "Offline", icon: WifiOff, look: "text-critical" },
};

/** Connection between this browser and the API. Devices have their own status. */
export function ConnectionIndicator({ state }: { state: ConnectionState }) {
  const { label, icon: Icon, look } = STATES[state];
  return (
    <span className={cn("inline-flex shrink-0 items-center gap-1.5 text-sm font-semibold", look)}>
      <Icon
        aria-hidden="true"
        className={cn("size-4", state === "CONNECTING" && "motion-safe:animate-spin")}
      />
      <span className="sr-only">API connection:</span>
      <span>{label}</span>
    </span>
  );
}
