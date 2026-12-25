# API Specification

**Status:** *Built* means implemented and tested (M1 to M3). Everything else names the milestone that adds it. The generated contract is [`contracts/openapi.json`](../contracts/openapi.json), and a running API shows it at `/docs`. Payload details are in [Data Contracts](DATA_CONTRACTS.md). All examples are synthetic.

## Conventions

- Base path `/api/v1`. JSON in and out.
- Lists take `page` (default 1) and `page_size` (default 50, max 200) and return `{ "items": [], "page": 1, "page_size": 50, "total": 0 }`.
- Time filters `from` and `to` are ISO 8601; `from` must not be after `to`.
- A known session with no data returns `200` with `null` or an empty list. An unknown ID returns `404`, also when it is used as a filter.
- Every response has an `X-Request-ID` header. Errors repeat it as `request_id`, and each error writes a line with that ID to the log, so a report can be matched with it.

## Errors

```json
{ "error": { "code": "SESSION_NOT_FOUND", "message": "Session SES-999 does not exist.", "details": [], "request_id": "req-123" } }
```

| Status | Code | When |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Missing or invalid credential |
| 403 | `FORBIDDEN` | Source or user not allowed |
| 404 | `*_NOT_FOUND` | Unknown ID. An unknown path gives `NOT_FOUND` |
| 405 | `METHOD_NOT_ALLOWED` | Path exists, method does not |
| 409 | `CONFLICT` | Same key with different content, or data mode mix (A-09) |
| 422 | `VALIDATION_ERROR` | Schema, range or unit failure |
| 500 | `INTERNAL_ERROR` | Unexpected fault, no internals exposed |
| 503 | `SERVICE_UNAVAILABLE` | Database or dependency down |

FastAPI's default validation response is mapped to this shape. `details` names the field and the problem but never repeats the submitted value, which could contain health details.

## Authentication

| Stage | Read endpoints | Ingest endpoints | Demo and config endpoints |
|---|---|---|---|
| Local demo (M1–M8) | None, local network only | Not exposed | None, local only |
| Integration (M9) | None for synthetic data | Per-source API key | Restricted |
| Before any real patient data | User authentication and roles | Per-source credential | Admin role only |

The role model is undecided (OQ-16).

## Read endpoints

All are `GET` with no request body. Common errors: 404, 422, 500, 503 (and 401/403 once authentication exists).

| Path | Purpose | Request parameters and validation | Response | Status |
|---|---|---|---|---|
| `/dashboard/overview` | Summary for one session | `session_id` required | Overview (below) | Built |
| `/patients` | Patient list | paging | `items: {patient_id, display_name, data_mode}` | Built |
| `/patients/{id}` | Patient details | `id` pattern `PAT-\d+` | Patient with `session_count` | Built |
| `/sessions` | Session list, newest first | `patient_id` optional, paging | `items: {session_id, patient_id, started_at, ended_at, scenario_key}` | Built |
| `/sessions/{id}` | Session details | `id` pattern `SES-\d+` | Session with provenance per module (below) | Built |
| `/risk/{session_id}` | Latest prediction | — | `{ "latest": RiskPrediction or null }` | Built |
| `/environment/{session_id}` | Readings and status | `metric`, `from`, `to` optional | Environment (below) | Built |
| `/airflow/{session_id}` | Airflow data | `from`, `to` optional | `{ "latest": AirflowReading or null, "history": [] }` | Built |
| `/technique/{session_id}` | Latest technique result | — | `{ "latest": TechniqueResult or null }` | Built |
| `/alerts` | Alert history | `session_id`, `type`, `severity`, `source`, `from`, `to`, paging; enums validated | Paged `Alert` | Built, empty until M5 |
| `/notifications` | Notification history | `session_id`, `delivery_status`, paging | Paged notification events | Built, empty until M8 |
| `/devices/status` | Device connectivity | — | `items: {source_id, source_type, state, last_seen_at, data_mode}` | Built |
| `/system/health` | API health | — | `{ "status": "ok", "database": "ok", "version": "0.1.0" }` | Built |

With the database down, `/system/health` answers `503` with `{ "status": "degraded", "database": "unavailable", ... }` instead of the error format (P-10). That way a monitor sees a failure and a person sees the reason.

Added beyond the original list because the UI needs them:

| Method and path | Purpose | Request | Response | Status |
|---|---|---|---|---|
| `GET /verification/{session_id}` | CV vs airflow comparison | — | `{status, message, cv_result, airflow_rating, data_mode}` | M8 |
| `GET /buzzer/{session_id}` | Current state and history | — | `{state, reason, sensor, triggered_at, data_mode, history: []}`; `state` is `null` if no command was ever recorded | Built, empty until M5 |
| `GET /technique/frames/{frame_id}` | Frame image | — | Image bytes | Built for `demo-placeholder` (demo only) |
| `GET /config/thresholds` | Active limits | — | List of `Threshold` | Built |
| `PUT /config/thresholds/{metric}` | Change a limit | `{min, max, unit}`; at least one bound; `min < max` | New `Threshold` version | M5 |
| `GET /demo/scenarios` | List scenarios (demo only) | — | `[{key, title, description}]` | Built |
| `POST /demo/scenarios/{key}/activate` | Load a scenario (demo only) | — | `201 {session_id, patient_id}`; 404 if demo disabled | Built |

### Overview example

```json
{
  "patient_id": "PAT-001",
  "session_id": "SES-001",
  "data_mode": "SIMULATED",
  "module_modes": { "risk": "SIMULATED", "environment": "SIMULATED", "airflow": "SIMULATED", "technique": "SIMULATED" },
  "last_synced_at": "2026-12-25T06:01:00Z",
  "risk_level": "HIGH",
  "environment_out_of_range": ["PM25"],
  "airflow_rating": "GOOD",
  "technique_result": "CORRECT",
  "active_alerts": 1,
  "buzzer_on": true
}
```

`last_synced_at` is the server time of this answer (P-17). Until the rules exist (M5 and M8), `active_alerts` and `buzzer_on` are `null`, which means "not evaluated" and must not be shown as zero or off (P-06).

`environment_out_of_range` is `null` if no reading could be compared with a limit. An empty list means that every reading with a limit is in range.

### Session example

`modules` always has the four keys `risk`, `environment`, `airflow` and `technique`. One is shown here.

```json
{
  "session_id": "SES-001",
  "patient_id": "PAT-001",
  "started_at": "2026-12-25T05:55:00Z",
  "ended_at": null,
  "scenario_key": "normal",
  "data_mode": "SIMULATED",
  "modules": {
    "risk": {
      "data_mode": "SIMULATED",
      "record_count": 1,
      "source": { "source_id": "SRC-DEMO-RISK", "source_type": "DEMO", "version": "1.0.0" },
      "validation_status": "UNVALIDATED",
      "last_measured_at": "2026-12-25T06:00:00Z"
    }
  }
}
```

A module without records has `data_mode: "NO_DATA"`, `record_count: 0` and `null` for the rest.

### Environment example

```json
{
  "session_id": "SES-001",
  "data_mode": "SIMULATED",
  "metrics": [
    {
      "metric": "PM25",
      "unit": "ug_m3",
      "current": 55.0,
      "status": "OUT_OF_RANGE",
      "consecutive_abnormal": 3,
      "last_reading_at": "2026-12-25T06:00:30Z",
      "threshold": { "min": null, "max": 35, "origin": "DEMO_PLACEHOLDER" },
      "trend": [ { "t": "2026-12-25T06:00:00Z", "value": 20.0 }, { "t": "2026-12-25T06:00:30Z", "value": 55.0 } ]
    }
  ]
}
```

## Ingestion endpoints (M9)

These endpoints do not exist yet. The payload schemas do ([`contracts/ingest/`](../contracts/ingest)), and so does the service behind them: the demo providers already pass through every check below except the API key.

Common to all:

- Request: one record as in Data Contracts, client fields only.
- Response: `201 { "record_id": "...", "data_mode": "REAL", "alerts_created": [] }`.
- Idempotency: an identical repeat returns `200` with the existing `record_id`; a different payload for the same key returns `409`.
- Validation: registered source allowed for that domain, known session, correct unit, range and enum checks, `measured_at` at most 5 minutes ahead of the server clock (P-08).
- Errors: 401, 403, 404, 409, 422, 503.
- Authentication: per-source API key in a header over HTTPS.

| Method and path | Payload | Extra validation |
|---|---|---|
| `POST /ingest/environment` | Environment reading | Unit matches metric |
| `POST /ingest/airflow` | Airflow reading | `t_s` increasing |
| `POST /ingest/risk` | Risk prediction | Scores 0–1; at most 3 factors |
| `POST /ingest/technique` | Technique result | Coordinates 0–1 |

Request example:

```json
{
  "session_id": "SES-001",
  "source": { "source_id": "SRC-ESP32-01", "version": "fw-0.1" },
  "measured_at": "2026-12-25T06:00:00Z",
  "metric": "TEMPERATURE",
  "value": 25.5,
  "unit": "degC"
}
```

## WebSocket (M9)

`WS /api/v1/ws/sessions/{session_id}`

```json
{ "event": "alert.created", "session_id": "SES-001", "sent_at": "2026-12-25T06:00:31Z", "data": { "alert_id": "ALT-001" } }
```

Events: `reading.created`, `prediction.created`, `technique.created`, `alert.created`, `buzzer.changed`, `device.changed`. Events signal change; the client reads details through REST. Unknown session closes the socket with code 4404 (proposed). Authentication follows the read-endpoint stage.
