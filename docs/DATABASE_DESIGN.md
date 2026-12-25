# Database Design

**Status:** all tables exist since migration `20261225_0001`. `alerts`, `notification_events` and `buzzer_events` stay empty until the rules arrive in M5 and M8.

## Conventions

- Primary key `id` (UUID). Human codes such as `PAT-001` are unique `code` columns used by the API.
- All times are `timestamptz` in UTC.
- Every table has `created_at` and `updated_at`.
- Data tables also carry `session_id`, `data_source_id`, `source_version`, `data_mode`, `validation_status`, `measured_at`, `received_at`.
- `source_version` is copied from the payload, so a later firmware or model update does not change what is known about old records (P-03).
- Enum values are those in [Data Contracts](DATA_CONTRACTS.md). They are stored as text with a `CHECK` constraint, so a new value needs a small migration.
- `SES-` and `ALT-` codes come from database sequences. Two requests at the same time never get the same code; gaps in the numbering are normal.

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
| `sessions` | code, patient_id FK, started_at, ended_at, scenario_key (demo only, P-03) | unique(code); index(patient_id, started_at desc); ended_at ≥ started_at |
| `data_sources` | code, type, domain, version, data_mode, is_verified | unique(code); `REAL` requires is_verified; type `DEMO` is always `SIMULATED` |
| `device_status` | data_source_id FK, state, last_seen_at | unique(data_source_id) |
| `environment_readings` | metric, value, unit | unique(session_id, data_source_id, metric, measured_at); index(session_id, metric, measured_at) |
| `airflow_readings` | peak_flow_l_s, duration_s, inhaled_volume_l, samples JSONB, rating, classification_method, classification_version | unique(session_id, data_source_id, measured_at); values ≥ 0 |
| `risk_predictions` | risk_level, prediction, risk_score, confidence, model_name, model_version, explanation_kind, top_factors JSONB | unique(session_id, data_source_id, measured_at) (P-04); 0 ≤ score, confidence ≤ 1; index(session_id, measured_at desc) |
| `technique_results` | result, confidence, distance, distance_unit, angle_deg, posture, score, score_max, frame JSONB, detections JSONB, landmarks JSONB, issues JSONB | unique(session_id, data_source_id, measured_at) (P-04); 0 ≤ confidence ≤ 1; index(session_id, measured_at desc) |
| `alerts` | code (P-03), type, source, severity, message, rule_id, metric, evidence JSONB, data_mode, triggered_at, resolved_at | unique(code); index(session_id, triggered_at desc); partial unique(session_id, type, metric) where resolved_at is null, also for alerts without a metric |
| `notification_events` | alert_id FK, channel, delivery_status, data_mode, attempted_at, error | index(alert_id); index(delivery_status) |
| `buzzer_events` | session_id FK, alert_id FK nullable, state, reason, sensor, data_mode, occurred_at | index(session_id, occurred_at desc) |
| `thresholds` | metric, min_value, max_value, unit, origin, version, active | one active row per (metric, origin); at least one bound; min < max |

`thresholds` is added beyond the planned entity list because limits must be configurable (C-10). A risk threshold uses `metric = RISK_SCORE`. The migration creates four limits:

| Metric | Min | Max | Origin |
|---|---|---|---|
| `TEMPERATURE` | 15 | 30 | `INITIAL` |
| `HUMIDITY` | 20 | 60 | `INITIAL` |
| `PM25` | – | 35 | `DEMO_PLACEHOLDER` |
| `RISK_SCORE` | – | 0.70 | `DEMO_PLACEHOLDER` |

If a metric has several active limits, `APPROVED` is used before `INITIAL` before `DEMO_PLACEHOLDER` (P-05, OQ-19).

## Provenance

Every data row points to a `data_sources` row. `data_mode` is copied onto the row at ingest, so changing a source later never rewrites history. Alerts store `evidence`: the IDs of the records that caused them and the threshold version.

One session does not mix `REAL` and `SIMULATED` records within the same domain (A-09). This stops a chart from blending them.

## Data kept outside the database

Camera frames are stored as files; the database holds a reference and dimensions. Demo mode uses a placeholder image.

## Deletion and retention

Records are not hard-deleted by the application. Retention periods for readings, frames and audit data are undecided (OQ-17). `python -m app.demo.maintenance reset` deletes demo data and loads the scenarios again. It touches only `SIMULATED` rows and sessions that a scenario created.

## Migrations

Alembic owns the schema, and the application never creates tables itself. Tests run every migration up, down and up again and then compare the result with the models, so a model change without a migration fails.
