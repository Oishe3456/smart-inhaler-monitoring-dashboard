# Product Requirements

This document owns the business rules (`BR-xx`). Field names and enums are in [Data Contracts](DATA_CONTRACTS.md).

## 1. Global requirements

| ID | Rule |
|---|---|
| BR-01 | Every data record is `SIMULATED` or `REAL`. |
| BR-02 | `REAL` is assigned only by the server, for a registered and verified source. A payload cannot declare itself real. |
| BR-03 | A derived record (prediction, alert, buzzer or notification event, verification) is `SIMULATED` if any input is `SIMULATED`. |
| BR-04 | Dashboard mode is aggregated from the modules of the selected session: all real → `REAL`; all simulated → `SIMULATED`; both → `MIXED`; nothing → `NO_DATA`. |
| BR-05 | Each module shows its own data mode. One real module never makes the dashboard `REAL`. |
| BR-06 | The front end gets data only from the back-end API, never from bundled JSON. |
| BR-07 | Demo values are never presented as validated measurements, real predictions or real hardware readings. |

The header shows: dashboard name, patient ID, session ID, last synced time, connection (`ONLINE` / `OFFLINE` / `CONNECTING`) and data mode. Connection means browser-to-API. Device connectivity is shown separately.

## 2. Patient Risk

Shows: risk level (Low / Medium / High), model prediction, confidence, model name and version, top three factors, prediction time.

| ID | Rule |
|---|---|
| BR-10 | The back end validates risk level and confidence before storing. Invalid responses are rejected and logged; the UI shows an error or the last valid result with its time. |
| BR-11 | At most three factors are shown, in the order supplied by the source. The dashboard does not compute or reorder SHAP values. |
| BR-12 | Demo factors are labelled "Illustrative factors, not SHAP output". |
| BR-13 | A risk alert is raised when `risk_score` is greater than the configured threshold. Confidence is not used as the risk score (C-01). With no score or no threshold, no alert is raised. |

## 3. Environment

| Metric | Unit | Initial limit |
|---|---|---|
| Temperature | °C | 15–30 |
| Humidity | % | 20–60 |
| PM2.5 | µg/m³ | Pending validation |
| PM10 | µg/m³ | Pending validation |
| NO₂ | Pending (OQ-05) | Pending validation |
| SO₂ | Pending (OQ-05) | Pending validation |
| CO | Pending (OQ-05) | Pending validation |
| AQI | Index (standard pending, OQ-06) | Pending validation |

Each metric card shows: current value, unit, status, last reading time, mini trend chart.

| ID | Rule |
|---|---|
| BR-20 | All limits are configurable. The temperature and humidity limits are initial values, not clinically validated. |
| BR-21 | Status is `OK`, `OUT_OF_RANGE`, `NOT_CONFIGURED` or `NO_DATA`. Limits are inclusive: a value equal to a limit is `OK` (A-04). |
| BR-22 | An environment alert needs **three consecutive** out-of-range readings of the same metric in the same session (A-02). |
| BR-23 | A normal reading resets that metric's counter to zero. |
| BR-24 | One alert per abnormal episode. A new alert needs a normal reading followed by three new abnormal ones (A-03). |
| BR-25 | Duplicate readings are counted once. Order is by measurement time, not arrival time. A late reading is stored and shown but does not raise a retroactive alert (A-05). |
| BR-26 | Missing or invalid readings neither increase nor reset the counter (pending, OQ-07). |

Example: `abnormal, abnormal, abnormal` → alert. `abnormal, abnormal, normal, abnormal` → no alert.

### Buzzer card

Shows: ON/OFF, trigger reason, triggering sensor, trigger time. The buzzer is simulated until ESP32 integration.

| ID | Rule |
|---|---|
| BR-30 | A risk alert or environment alert turns the buzzer ON and records a buzzer event. |
| BR-31 | The buzzer turns OFF when no active trigger remains (a normal reading, a newer below-threshold prediction, or session end). Proposed, pending OQ-08. |

## 4. Airflow

| Measurement | Unit |
|---|---|
| Peak flow | L/s |
| Inhalation duration | s |
| Inhaled volume | L |

Shows: three cards, a Flow (L/s) vs Time (s) chart with the measured line and sample points, and a rating of Good / Moderate / Poor.

| ID | Rule |
|---|---|
| BR-40 | The dashboard defines no clinical classification thresholds. The rating comes from the Airflow source together with its method name and version. |
| BR-41 | In demo mode the rating is written into the scenario and marked `DEMO_ASSIGNED` (C-08). |
| BR-42 | With no rating, show "Not rated". |

## 5. Technique

Shows: latest camera frame or demo placeholder; face, inhaler and hand boxes; landmarks; detection confidence; inhaler-to-mouth distance; inhaler angle; posture; technique score; visible errors; recommendations.

Results: Correct, Wrong mouth position, Wrong inhaler position, Unable to Determine.

| ID | Rule |
|---|---|
| BR-50 | The module always displays: "Camera detects only visible positioning and cannot measure airflow." |
| BR-51 | Overlays are drawn from coordinates, so the same component serves demo and real output. |
| BR-52 | A missing confidence, distance, angle or score is shown as "Unavailable", never as zero. |
| BR-53 | The score scale comes from the source (OQ-12). "4/5" is a demo example only. |

## 6. Alerts and Notifications

Alert table: time, type, message, source, severity, buzzer, notification, data mode. It can be filtered by type, severity, source and date, and each row opens a detail view.

| Severity | Meaning |
|---|---|
| Info | General information |
| Warning | Attention required |
| Critical | A configured critical condition |

| ID | Rule |
|---|---|
| BR-60 | Risk flow: threshold exceeded → risk alert → buzzer ON → notification event. |
| BR-61 | Environment flow: three consecutive abnormal readings → environment alert → buzzer ON. |
| BR-62 | A notification has a delivery status (`PENDING`, `SENT`, `FAILED`) and its own data mode. Simulated delivery is shown as "Simulated" or "Failed (simulated)", never as "Sent" (C-02). |
| BR-63 | Default demo severity: risk = Critical, environment = Warning (A-08, pending OQ-09). |
| BR-64 | `AIRFLOW` and `TECHNIQUE` alert types are reserved. No automatic rule exists for them yet (OQ-11). |

Future channels: mobile push, SMS, email, delivery tracking.

## 7. Verification Summary (optional)

Compares two system outputs. It is **not** a medical diagnosis.

Rows are checked from top to bottom.

| CV result | Airflow rating | Status | Message |
|---|---|---|---|
| Any | Unavailable | `CANNOT_VERIFY` | Airflow data is unavailable. |
| Unavailable | Any | `CANNOT_VERIFY` | Technique result is unavailable. |
| Unable to Determine | Any | `INCONCLUSIVE` | Camera could not determine technique. |
| Correct | Poor | `DISAGREEMENT` | Visual technique appears correct, but measured airflow is poor. |
| Wrong (either) | Poor | `BOTH_CONCERN` | Both outputs indicate concern. |
| All other pairs | Good or Moderate | `NOT_DEFINED` | No comparison rule defined yet (OQ-13). |

In demo data the measured-airflow wording carries the `SIMULATED` label.

## 8. Interactions

Patient and session selection, date/time filtering, alert filtering, chart time range, demo scenario switching (demo only), module refresh, connection status updates, alert detail inspection.

## 9. Non-functional requirements

- The dashboard does not crash on missing, invalid, duplicate or out-of-order data.
- Responsive from mobile to desktop.
- Colour is never the only carrier of status.
- Times are stored in UTC and displayed in the viewer's local time (A-06).
