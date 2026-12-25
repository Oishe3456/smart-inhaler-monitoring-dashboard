import type { Tone } from "@/components/status/tones";
import type {
  AggregateMode,
  AirflowRating,
  DeviceState,
  ModuleKey,
  Overview,
  RiskLevel,
  TechniqueOutcome,
} from "@/lib/api/types";
import { METRIC_LABELS } from "@/lib/constants/labels";

interface Result {
  headline: string;
  tone: Tone;
  detail?: string;
}

export interface ModuleSummary extends Result {
  key: ModuleKey;
  mode: AggregateMode;
}

const NO_DATA: Result = { headline: "No data", tone: "neutral" };

const RISK: Record<RiskLevel, Result> = {
  LOW: { headline: "Low risk", tone: "ok" },
  MEDIUM: { headline: "Medium risk", tone: "warning" },
  HIGH: { headline: "High risk", tone: "critical" },
};

const AIRFLOW: Record<AirflowRating, Result> = {
  GOOD: { headline: "Good airflow", tone: "ok" },
  MODERATE: { headline: "Moderate airflow", tone: "warning" },
  POOR: { headline: "Poor airflow", tone: "critical" },
};

const TECHNIQUE: Record<TechniqueOutcome, Result> = {
  CORRECT: { headline: "Correct technique", tone: "ok" },
  WRONG_MOUTH_POSITION: { headline: "Wrong mouth position", tone: "warning" },
  WRONG_INHALER_POSITION: { headline: "Wrong inhaler position", tone: "warning" },
  UNABLE_TO_DETERMINE: { headline: "Unable to determine", tone: "neutral" },
};

/** Added when the readings may be out of date. */
const DEVICE_CAVEATS: Record<DeviceState, string | null> = {
  ONLINE: null,
  OFFLINE: "Device offline, last values only.",
  UNKNOWN: "Device state unknown.",
};

function environment(outOfRange: Overview["environment_out_of_range"], device: DeviceState): Result {
  const caveat = DEVICE_CAVEATS[device];
  if (outOfRange === null) {
    return {
      headline: "Limits not configured",
      tone: "neutral",
      detail: caveat ?? "The readings are not judged.",
    };
  }
  if (outOfRange.length === 0) {
    return {
      headline: "Within configured limits",
      // Old readings are no all-clear, so green needs a device that is known to be online.
      tone: caveat ? "neutral" : "ok",
      detail: caveat ?? "Metrics without a limit are not judged.",
    };
  }
  const metrics = outOfRange.map((metric) => METRIC_LABELS[metric]).join(", ");
  return {
    headline: `${outOfRange.length} ${outOfRange.length === 1 ? "metric" : "metrics"} out of range`,
    tone: "warning",
    detail: caveat ? `${metrics}. ${caveat}` : metrics,
  };
}

/** One plain sentence per module. Interpretation stays in the API; this only translates it. */
export function summariseModules(
  overview: Overview,
  environmentDevice: DeviceState,
): ModuleSummary[] {
  const { module_modes: modes } = overview;
  const results: Record<ModuleKey, Result> = {
    risk: overview.risk_level ? RISK[overview.risk_level] : NO_DATA,
    environment: environment(overview.environment_out_of_range, environmentDevice),
    airflow: overview.airflow_rating
      ? AIRFLOW[overview.airflow_rating]
      : { headline: "Not rated", tone: "neutral", detail: "The source sent no rating." },
    technique: overview.technique_result ? TECHNIQUE[overview.technique_result] : NO_DATA,
  };
  return (["risk", "environment", "airflow", "technique"] as const).map((key) => ({
    key,
    mode: modes[key],
    ...(modes[key] === "NO_DATA" ? NO_DATA : results[key]),
  }));
}
