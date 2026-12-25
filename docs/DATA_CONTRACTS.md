# Data Contracts

This document owns enums, units and payload shapes. All examples are synthetic. JSON fields are `snake_case`; times are ISO 8601 UTC.

## Enums

| Name | Values |
|---|---|
| `DataMode` (records) | `SIMULATED`, `REAL` |
| `AggregateMode` (dashboard) | `SIMULATED`, `REAL`, `MIXED`, `NO_DATA` |
| `ValidationStatus` | `UNVALIDATED`, `VALIDATED`, `SUSPECT` |
| `SourceType` | `DEMO`, `ESP32`, `ML_MODEL`, `CV`, `AIRFLOW` |
| `Metric` | `TEMPERATURE`, `HUMIDITY`, `PM25`, `PM10`, `NO2`, `SO2`, `CO`, `AQI` |
| `MetricStatus` | `OK`, `OUT_OF_RANGE`, `NOT_CONFIGURED`, `NO_DATA` |
| `ThresholdOrigin` | `INITIAL`, `DEMO_PLACEHOLDER`, `APPROVED` |
| `RiskLevel` | `LOW`, `MEDIUM`, `HIGH` |
| `Prediction` | `LOW_RISK`, `MEDIUM_RISK`, `HIGH_RISK` |
| `ExplanationKind` | `ILLUSTRATIVE`, `SHAP` |
| `AirflowRating` | `GOOD`, `MODERATE`, `POOR` (nullable) |
| `TechniqueResult` | `CORRECT`, `WRONG_MOUTH_POSITION`, `WRONG_INHALER_POSITION`, `UNABLE_TO_DETERMINE` |
| `AlertType` | `RISK`, `ENVIRONMENT`, `AIRFLOW`, `TECHNIQUE` |
| `AlertSource` | `ESP32`, `ML`, `CV`, `AIRFLOW` |
| `Severity` | `INFO`, `WARNING`, `CRITICAL` |
| `DeliveryStatus` | `PENDING`, `SENT`, `FAILED` |
| `DeviceState` | `ONLINE`, `OFFLINE`, `UNKNOWN` |
| `BuzzerState` | `ON`, `OFF` |
| `VerificationStatus` | `DISAGREEMENT`, `BOTH_CONCERN`, `INCONCLUSIVE`, `CANNOT_VERIFY`, `NOT_DEFINED` (M8) |

Thresholds accept every `Metric` and also `RISK_SCORE`, which is not an environment metric.

`AlertSource` names the logical origin. Whether it was simulated is given by `data_mode` (C-09).

`VALIDATED` means the owning team's documented procedure was applied. Demo records are always `UNVALIDATED`.

## Units

| Quantity | Unit string |
|---|---|
| Temperature | `degC` |
| Humidity | `percent` |
| PM2.5, PM10 | `ug_m3` |
| NO₂, SO₂, CO | pending (OQ-05); demo uses `demo_unit` |
| AQI | `index` |
| Peak flow | `L/s` |
| Duration | `s` |
| Volume | `L` |
| Angle | `deg` |
| Distance | pending (OQ-12) |
| Scores, confidence | number from 0 to 1 |

## Provenance block

Present on every data record.

```json
{
  "patient_id": "PAT-001",
  "session_id": "SES-001",
  "source": { "source_id": "SRC-DEMO-ENV", "source_type": "DEMO", "version": "1.0.0" },
  "data_mode": "SIMULATED",
  "validation_status": "UNVALIDATED",
  "measured_at": "2026-12-25T06:00:00Z",
  "received_at": "2026-12-25T06:00:01Z"
}
```

In ingestion requests the client sends `session_id`, `source.source_id`, `source.version` and `measured_at`. The server fills `patient_id`, `source_type`, `data_mode`, `validation_status` and `received_at` (BR-02).

In the payloads below `"...provenance": "see above"` stands for these fields.

Checks that apply to every ingest payload:

- Unknown fields are refused, so a payload cannot carry its own `data_mode`.
- `measured_at` needs a time zone and may be at most 5 minutes ahead of the server (P-08).
- Numbers must be finite. A value that is not known is `null` or left out, never 0.

The machine-readable schemas are in [`contracts/ingest/`](../contracts/ingest).

## Environment reading

```json
{
  "...provenance": "see above",
  "metric": "PM25",
  "value": 52.0,
  "unit": "ug_m3"
}
```

## Threshold

```json
{ "metric": "PM25", "min": null, "max": 35, "unit": "ug_m3", "origin": "DEMO_PLACEHOLDER", "version": 1 }
```

`DEMO_PLACEHOLDER` limits exist only to make demo scenarios work. They are not health limits and are never applied to `REAL` readings.

## Risk prediction

```json
{
  "...provenance": "see above",
  "risk_level": "HIGH",
  "prediction": "HIGH_RISK",
  "risk_score": 0.78,
  "confidence": 0.82,
  "model": { "name": "XGBoost (demo)", "version": "demo-1" },
  "explanation_kind": "ILLUSTRATIVE",
  "top_factors": [
    { "feature": "PM2.5", "impact": "HIGH", "direction": null, "shap_value": null },
    { "feature": "Smoking History", "impact": "MEDIUM", "direction": null, "shap_value": null },
    { "feature": "Humidity", "impact": "LOW", "direction": null, "shap_value": null }
  ]
}
```

`direction` (`INCREASES` / `DECREASES`) and `shap_value` stay `null` until a real model supplies them. No model has produced these demo values.

Rules: `prediction` must match `risk_level`; at most three factors; `ILLUSTRATIVE` factors cannot carry a SHAP value or direction. `risk_score` may be `null`, `confidence` may not (P-09).

## Airflow reading

```json
{
  "...provenance": "see above",
  "peak_flow_l_s": 1.0,
  "duration_s": 3.0,
  "inhaled_volume_l": 1.85,
  "samples": [
    { "t_s": 0.0, "flow_l_s": 0.0 },
    { "t_s": 0.5, "flow_l_s": 0.7 },
    { "t_s": 1.0, "flow_l_s": 1.0 },
    { "t_s": 1.5, "flow_l_s": 0.9 },
    { "t_s": 2.0, "flow_l_s": 0.7 },
    { "t_s": 2.5, "flow_l_s": 0.4 },
    { "t_s": 3.0, "flow_l_s": 0.0 }
  ],
  "rating": "GOOD",
  "classification_method": "DEMO_ASSIGNED",
  "classification_version": "demo-1"
}
```

Rules: `t_s` strictly increasing; values not negative; a `rating` needs its method and version. Sampling rate and the official derivation of volume belong to the Airflow team (OQ-03, OQ-04).

## Technique result

Coordinates are fractions of the frame (0 to 1), origin top left.

```json
{
  "...provenance": "see above",
  "result": "WRONG_INHALER_POSITION",
  "confidence": 0.92,
  "frame": { "url": "/api/v1/technique/frames/demo-placeholder", "width": 1280, "height": 720 },
  "detections": [
    { "label": "FACE", "confidence": 0.97, "box": { "x": 0.32, "y": 0.10, "width": 0.34, "height": 0.52 } },
    { "label": "INHALER", "confidence": 0.90, "box": { "x": 0.60, "y": 0.50, "width": 0.12, "height": 0.20 } },
    { "label": "HAND", "confidence": 0.88, "box": { "x": 0.58, "y": 0.60, "width": 0.22, "height": 0.28 } }
  ],
  "landmarks": [ { "name": "mouth_center", "x": 0.49, "y": 0.47, "confidence": 0.95 } ],
  "distance": null,
  "angle_deg": null,
  "posture": null,
  "score": { "value": 2, "max": 5 },
  "issues": [
    { "code": "INHALER_TOO_FAR", "message": "Inhaler is too far from the mouth.", "recommendation": "Hold the inhaler closer to your mouth." }
  ]
}
```

Rules: a box must lie inside the frame; a score cannot exceed its own `max`; `distance` is `{ "value": 4.0, "unit": "..." }` or `null`, because the unit is still open (P-09, OQ-12). `confidence`, `distance`, `angle_deg`, `posture` and `score` are `null` when unknown.

## Alert

```json
{
  "alert_id": "ALT-001",
  "patient_id": "PAT-001",
  "session_id": "SES-001",
  "type": "ENVIRONMENT",
  "message": "PM2.5 above configured limit for 3 consecutive readings.",
  "source": "ESP32",
  "severity": "WARNING",
  "data_mode": "SIMULATED",
  "rule_id": "BR-22",
  "triggered_at": "2026-12-25T06:00:30Z",
  "resolved_at": null,
  "buzzer_triggered": true,
  "notification": null
}
```

When a notification exists: `{ "delivery_status": "FAILED", "data_mode": "SIMULATED", "channel": "DEMO", "attempted_at": "..." }`.

## Contract change rules

Adding an optional field is allowed within `v1`. Removing, renaming or changing the meaning or unit of a field requires `v2`.
