/** Synthetic API answers. The contract types keep them honest. */
import type {
  DeviceStatus,
  Health,
  ModuleProvenance,
  Overview,
  PatientSummary,
  Scenario,
  SessionDetail,
  SessionSummary,
} from "@/lib/api/types";

export const healthy: Health = { status: "ok", database: "ok", version: "0.1.0" };
export const degraded: Health = { status: "degraded", database: "unavailable", version: "0.1.0" };

export const patients: PatientSummary[] = [
  { patient_id: "PAT-001", display_name: "Synthetic patient 1", data_mode: "SIMULATED" },
  { patient_id: "PAT-002", display_name: "Synthetic patient 2", data_mode: "SIMULATED" },
];

function session(id: string, patient: string, scenario: string, startedAt: string): SessionSummary {
  return {
    session_id: id,
    patient_id: patient,
    started_at: startedAt,
    ended_at: null,
    scenario_key: scenario,
  };
}

/** Newest first, as the API returns them. */
export const sessions = [
  session("SES-008", "PAT-001", "normal", "2026-01-15T09:24:30Z"),
  session("SES-007", "PAT-002", "high_risk", "2026-01-15T09:20:00Z"),
  session("SES-006", "PAT-001", "env_breach", "2026-01-15T09:10:00Z"),
];

function moduleProvenance(
  source: string,
  count: number,
  changes: Partial<ModuleProvenance> = {},
): ModuleProvenance {
  return {
    data_mode: "SIMULATED",
    record_count: count,
    source: { source_id: source, source_type: "DEMO", version: "1.0.0" },
    validation_status: "UNVALIDATED",
    last_measured_at: "2026-01-15T09:30:00Z",
    ...changes,
  };
}

export const emptyModule: ModuleProvenance = {
  data_mode: "NO_DATA",
  record_count: 0,
  source: null,
  validation_status: null,
  last_measured_at: null,
};

export function sessionDetail(summary: SessionSummary): SessionDetail {
  return {
    ...summary,
    data_mode: "SIMULATED",
    modules: {
      risk: moduleProvenance("SRC-DEMO-RISK", 1),
      environment: moduleProvenance("SRC-DEMO-ENV", 96),
      airflow: moduleProvenance("SRC-DEMO-AIRFLOW", 1),
      technique: moduleProvenance("SRC-DEMO-TECHNIQUE", 1),
    },
  };
}

export function overview(summary: SessionSummary, changes: Partial<Overview> = {}): Overview {
  return {
    patient_id: summary.patient_id,
    session_id: summary.session_id,
    data_mode: "SIMULATED",
    module_modes: {
      risk: "SIMULATED",
      environment: "SIMULATED",
      airflow: "SIMULATED",
      technique: "SIMULATED",
    },
    last_synced_at: "2026-01-15T09:31:05Z",
    risk_level: "LOW",
    environment_out_of_range: [],
    airflow_rating: "GOOD",
    technique_result: "CORRECT",
    active_alerts: null,
    buzzer_on: null,
    ...changes,
  };
}

export const onlineDevice: DeviceStatus = {
  source_id: "SRC-DEMO-ENV",
  source_type: "DEMO",
  state: "ONLINE",
  last_seen_at: "2026-01-15T09:30:00Z",
  data_mode: "SIMULATED",
};

export const scenarios: Scenario[] = [
  { key: "normal", title: "All values normal", description: "Low risk and correct technique." },
  { key: "high_risk", title: "High risk score", description: "Risk score 0.78." },
];
