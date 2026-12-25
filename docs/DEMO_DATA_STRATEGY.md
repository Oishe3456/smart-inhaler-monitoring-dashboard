# Demo Data Strategy

**Status after M3:** all eight scenarios, the six demo providers and the safety rules below are built and tested. Scenarios load their *input*. The alerts, buzzer states, notifications and the verification result in the last column need the rules of M5 and M8, and until then the dashboard says "Not evaluated".

## Principles

- No fake data hard-coded in the UI. Demo data enters through the same pipeline as real data ([Architecture](SYSTEM_ARCHITECTURE.md)).
- Deterministic: the same scenario gives the same values and results. Timestamps are offsets from the activation time, so they look current while intervals stay fixed.
- Synthetic patients only.
- Always labelled `SIMULATED`, with `source_type = DEMO` and `validation_status = UNVALIDATED`.
- No claim that a model, camera, sensor or phone did something it did not.

Scenario files live in `apps/api/app/demo/scenarios/`; `catalog.py` lists all eight. Each activation creates a new session, so earlier history is not overwritten.

Three ways to load them:

- **Overview → Demo scenarios** in the dashboard
- `POST /api/v1/demo/scenarios/{key}/activate`
- `python -m app.demo.maintenance seed`, which loads every scenario into an empty database, all or none. The one-command start does this too.

## Scenarios

| Key | Input | Expected result |
|---|---|---|
| `normal` | All values normal, low risk, good airflow, correct technique | No alerts, buzzer OFF |
| `high_risk` | `risk_score` 0.78, demo threshold 0.70 | One risk alert, buzzer ON, simulated notification |
| `env_breach` | PM2.5 readings 20, 48, 52, 55 with demo limit 35 | Environment alert on the value 55 only, buzzer ON |
| `poor_airflow` | Low flow curve, rating `POOR` (demo-assigned), wrong inhaler position (P-11) | Poor rating shown; no automatic alert (BR-64) |
| `wrong_technique` | `WRONG_INHALER_POSITION` with one issue | Result, issue and recommendation shown |
| `cv_airflow_disagreement` | CV `CORRECT`, airflow `POOR` | `DISAGREEMENT` |
| `device_offline` | Environment device stops sending. It has its own source, `SRC-DEMO-ENV-OFFLINE`, so other sessions stay online (P-07) | Device `OFFLINE`, last values with their time |
| `notification_failure` | High risk, demo notifier returns failure | Alert kept, shown "Failed (simulated)" |

The demo risk threshold 0.70 and PM2.5 limit 35 are **placeholders for testing only**, not clinical or health limits.

Additional test fixtures (not in the UI switcher): counter reset (`48, 52, 20, 55` → no alert), duplicate reading, out-of-order reading, missing airflow, `UNABLE_TO_DETERMINE`, invalid ML response, missing CV confidence.

## Switching providers

```text
APP_ENV=demo
PROVIDER_RISK=demo          # demo | real
PROVIDER_ENVIRONMENT=demo
PROVIDER_AIRFLOW=demo
PROVIDER_TECHNIQUE=demo
PROVIDER_BUZZER=demo
PROVIDER_NOTIFICATION=demo
```

Safety rules:

1. Switching is per domain, set on the server only. The UI cannot switch providers.
2. A `real` setting with a missing adapter or credential stops startup with a clear error.
3. No automatic fallback from real to demo.
4. Demo endpoints are disabled unless `APP_ENV=demo`.
5. After switching, start a new session. A session never mixes modes within a domain.
6. A source becomes verified (and so `REAL`) only after its integration tests pass and the change is recorded in Project Status.
