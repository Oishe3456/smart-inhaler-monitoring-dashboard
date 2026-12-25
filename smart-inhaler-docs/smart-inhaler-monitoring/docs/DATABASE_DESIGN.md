# Database Design (initial)

## Conventions

- Primary key `id` (UUID). Human codes such as `PAT-001` are unique `code` columns used by the API.
- All times are `timestamptz` in UTC.
- Every table has `created_at` and `updated_at`.
- Data tables also carry `session_id`, `data_source_id`, `data_mode`, `validation_status`, `measured_at`, `received_at`.
- Enum values are those in [Data Contracts](DATA_CONTRACTS.md).

## Relationships

```mermaid
erDiagram
  PATIENTS ||--o{ SESSIONS : has
  SESSIONS ||--o{ ENVIRONMENT_READINGS : has
  SESSIONS ||--o{ AIRFLOW_READINGS : has
  SESSIONS ||--o{ RISK_PREDICTIONS : has
  SESSIONS ||--o{ TECHNIQUE_RESULTS : has
  SESSIONS ||--o{ ALERTS : has
  ALERTS ||--o{ NOTIFICATION_EVENTS : triggers
  ALERTS |o--o{ BUZZER_EVENTS : causes
  DATA_SOURCES ||--o{ ENVIRONMENT_READINGS : produces
  DATA_SOURCES ||--o{ AIRFLOW_READINGS : produces
  DATA_SOURCES ||--o{ RISK_PREDICTIONS : produces
  DATA_SOURCES ||--o{ TECHNIQUE_RESULTS : produces
  DATA_SOURCES ||--o| DEVICE_STATUS : reports
```

## Tables

Common columns are not repeated.

| Table | Main columns | Constraints and indexes |
|---|---|---|
| `patients` | code, display_name (synthetic), data_mode | unique(code) |
| `sessions` | code, patient_id FK, started_at, ended_at | unique(code); index(patient_id, started_at desc) |
| `data_sources` | code, type, domain, version, data_mode, is_verified | unique(code); `REAL` requires is_verified |
| `device_status` | data_source_id FK, state, last_seen_at | unique(data_source_id) |
| `environment_readings` | metric, value, unit | unique(session_id, data_source_id, metric, measured_at); index(session_id, metric, measured_at) |
| `airflow_readings` | peak_flow_l_s, duration_s, inhaled_volume_l, samples JSONB, rating, classification_method, classification_version | unique(session_id, data_source_id, measured_at); values ≥ 0 |
| `risk_predictions` | risk_level, prediction, risk_score, confidence, model_name, model_version, explanation_kind, top_factors JSONB | 0 ≤ score, confidence ≤ 1; index(session_id, measured_at desc) |
| `technique_results` | result, confidence, distance, distance_unit, angle_deg, posture, score, score_max, frame JSONB, detections JSONB, landmarks JSONB, issues JSONB | 0 ≤ confidence ≤ 1; index(session_id, measured_at desc) |
| `alerts` | type, source, severity, message, rule_id, metric, evidence JSONB, triggered_at, resolved_at | index(session_id, triggered_at desc); partial unique(session_id, type, metric) where resolved_at is null |
| `notification_events` | alert_id FK, channel, delivery_status, attempted_at, error | index(alert_id); index(delivery_status) |
| `buzzer_events` | alert_id FK nullable, state, reason, sensor, occurred_at | index(session_id, occurred_at desc) |
| `thresholds` | metric, min_value, max_value, unit, origin, version, active | one active row per (metric, origin) |

`thresholds` is added beyond the planned entity list because limits must be configurable (C-10). A risk threshold uses `metric = RISK_SCORE`.

## Provenance

Every data row points to a `data_sources` row. `data_mode` is copied onto the row at ingest, so changing a source later never rewrites history. Alerts store `evidence`: the IDs of the records that caused them and the threshold version.

One session does not mix `REAL` and `SIMULATED` records within the same domain (A-09). This stops a chart from blending them.

## Data kept outside the database

Camera frames are stored as files; the database holds a reference and dimensions. Demo mode uses a placeholder image.

## Deletion and retention

Records are not hard-deleted by the application. Retention periods for readings, frames and audit data are undecided (OQ-17). Demo data can be reset by a script that touches only `SIMULATED` rows.
