# Integration Guide

You should be able to connect your module without changing the dashboard. The front end depends only on the API contract, never on a particular model or sensor.

**What you can use today:** the payload schemas in [`contracts/ingest/`](../contracts/ingest), to check your output against, and a running demo ([README](../README.md#start)) that shows how your data will appear. The `/ingest` endpoints, API keys and a test client arrive in M9.

## Common workflow

```mermaid
flowchart LR
  A[Read contract] --> B[Answer your open questions]
  B --> C[Register source as SIMULATED]
  C --> D[Send test data to staging]
  D --> E[Pass integration tests]
  E --> F[Mark source verified]
  F --> G[Switch provider to real]
  G --> H[New session, check REAL label]
```

## Common rules

- **Contract:** [Data Contracts](DATA_CONTRACTS.md) and [API Specification](API_SPECIFICATION.md).
- **Authentication:** your own API key in a header, HTTPS, never committed to git.
- **Errors:** do not retry 4xx without fixing the request. Retry network errors and 503 with increasing delays, keeping the same `measured_at` so repeats are recognised.
- **Time:** send UTC measurement time. Keep your device clock synchronised: a time more than 5 minutes ahead of the server is refused (P-08).
- **Data mode:** you do not send it; the server assigns it.
- **Replacement:** register source → set the matching `PROVIDER_*` to `real` → start a new session.

Note that until a source is verified its test data is stored as `SIMULATED`.

## Common test cases

Valid record accepted; wrong unit rejected; unknown session rejected; wrong key rejected; repeat is idempotent; out-of-order record stored; source silence shows offline.

## ML developer

- **Send:** `POST /ingest/risk`, the risk prediction shape.
- **Provide:** `risk_score` with its definition, `confidence` with its meaning, model name and version, up to three factors with `explanation_kind: "SHAP"`, direction and value.
- **Own:** preprocessing pipeline, feature mapping, model version tracking.
- **Errors:** if the model cannot predict, send nothing and log it. Never send a default risk level.
- **Tests:** score above and below threshold; score out of range; missing factor values.
- **Answer first:** OQ-01, OQ-02.

## CV developer

- **Send:** `POST /ingest/technique`; frame reference, detections, landmarks, result.
- **Units:** coordinates as fractions of the frame; angle in degrees; distance unit to be agreed.
- **Errors:** poor view → `UNABLE_TO_DETERMINE`, not a guess.
- **Frames:** transport and storage method is undecided; do not send real people's images until it and consent are agreed.
- **Tests:** each of the four results; box outside 0–1 rejected; null confidence shows "Unavailable".
- **Answer first:** OQ-12, OQ-13.

## Hardware developer (ESP32)

- **Send:** `POST /ingest/environment`, one record per metric.
- **Units:** `degC`, `percent`, `ug_m3`; gas units to be agreed.
- **Buzzer:** the back end decides; the device only executes and reports the result. How the command reaches the device (polling, WebSocket or MQTT) is undecided.
- **Errors:** buffer readings while offline and send them later with original times. Do not send placeholder values for a failed sensor.
- **Tests:** three abnormal readings raise one alert; buffered late readings raise no retroactive alert; buzzer on and off acknowledged.
- **Answer first:** OQ-05, OQ-06, OQ-08, OQ-15.

## Airflow developer

- **Send:** `POST /ingest/airflow` with time–flow samples and derived values.
- **Provide:** classification algorithm, thresholds, unit confirmation, validation rules, sampling rate, how one inhalation is detected.
- **Own:** `rating`, `classification_method`, `classification_version`.
- **Errors:** no detected inhalation → send nothing; unclassifiable → `rating: null`.
- **Tests:** volume consistent with samples within an agreed tolerance; negative flow rejected; null rating shows "Not rated".
- **Answer first:** OQ-03, OQ-04.

## Notification integrator (later)

Implement `NotificationProvider`, return `SENT` or `FAILED` from the channel's real response, and record errors without personal data. Recipients, channels and consent are undecided (OQ-10).
