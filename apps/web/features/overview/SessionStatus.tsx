import type { ReactNode } from "react";

import { Card } from "@/components/shared/Card";
import { Fact, Facts } from "@/components/shared/Facts";
import { Timestamp } from "@/components/shared/Timestamp";
import { StatusBadge } from "@/components/status/StatusBadge";
import type { Tone } from "@/components/status/tones";
import type { DeviceState, DeviceStatus, Overview } from "@/lib/api/types";
import { DEVICE_STATE_LABELS } from "@/lib/constants/labels";

const DEVICE_TONES: Record<DeviceState, Tone> = {
  ONLINE: "ok",
  OFFLINE: "critical",
  UNKNOWN: "neutral",
};

interface SessionStatusProps {
  overview: Overview;
  /** Device behind the environment readings of this session. */
  environmentDevice: DeviceStatus | undefined;
  isDeviceLoading: boolean;
}

export function SessionStatus({
  overview,
  environmentDevice,
  isDeviceLoading,
}: SessionStatusProps) {
  const { active_alerts: alerts, buzzer_on: isBuzzerOn } = overview;
  return (
    <Card title="Session status">
      <Facts className="sm:grid-cols-3">
        <Fact name="Active alerts">
          {alerts === null ? (
            <NotEvaluated />
          ) : (
            <StatusBadge tone={alerts > 0 ? "critical" : "ok"}>{alerts}</StatusBadge>
          )}
        </Fact>
        <Fact name="Buzzer">
          {isBuzzerOn === null ? (
            <NotEvaluated />
          ) : (
            <StatusBadge tone={isBuzzerOn ? "critical" : "neutral"}>
              {isBuzzerOn ? "On" : "Off"}
            </StatusBadge>
          )}
        </Fact>
        <Fact name="Environment device">
          {environmentDevice && <Device device={environmentDevice} />}
          {!environmentDevice && (isDeviceLoading ? "Loading…" : "Unavailable")}
        </Fact>
      </Facts>
    </Card>
  );
}

/** Zero alerts would be a claim. Until the rules exist, nothing has been checked. */
function NotEvaluated() {
  return (
    <>
      <StatusBadge tone="neutral">Not evaluated</StatusBadge>
      <Note>The rules for this start with milestone M5.</Note>
    </>
  );
}

function Device({ device }: { device: DeviceStatus }) {
  return (
    <>
      <StatusBadge tone={DEVICE_TONES[device.state]}>
        {DEVICE_STATE_LABELS[device.state]}
      </StatusBadge>
      <Note>
        {device.last_seen_at ? (
          <>
            Last seen <Timestamp value={device.last_seen_at} />
          </>
        ) : (
          "Never seen"
        )}
      </Note>
    </>
  );
}

function Note({ children }: { children: ReactNode }) {
  return <span className="mt-1 block text-sm font-normal text-muted-foreground">{children}</span>;
}
