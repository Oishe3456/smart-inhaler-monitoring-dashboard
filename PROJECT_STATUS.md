# Project Status

Last updated: 2026-12-25

## Current state

- **M1, M2 and M3 are implemented** and wait for your review.
- **Nothing from M4 onward has started.** Work stops here until M4 is approved.
- All data is simulated. No ML model, camera, sensor, buzzer or message channel is connected.
- M0 was still awaiting team review when building began. That followed a direct instruction to implement M1 to M3; the review checklist at the end of this page is still open.
- M1 to M3 are committed locally on `main`. Nothing has been pushed to GitHub.

How to start it: [README](README.md).

## Milestones

| Milestone | Status | Acceptance criteria |
|---|---|---|
| M0 Planning | Team review open | Checklist below |
| M1 Foundation | Implemented | **One command starts everything:** verified from a fresh copy with an empty database. **Health reports API and database:** yes, and 503 when the database is down. **No secrets in git:** `.env` files are ignored and the password is generated on each computer. |
| M2 Design system and layout | Implemented | **All six routes work on desktop, tablet and mobile:** checked at eight widths from 320 to 1920 px. **Header shows all required fields:** yes, with "No data" where none exists. |
| M3 Backend and demo | Implemented | **Every scenario loads repeatably:** all eight, with identical values each time. **All records carry provenance:** yes, assigned by the server. **Header uses the API for patient, session and mode:** yes. |
| M4 to M10 | Not started | |

### Deliberately missing

| Missing | Arrives in | What the dashboard shows until then |
|---|---|---|
| Full module views | M4 to M7 | A summary on the Overview, and a module page with the data source |
| Alerts, buzzer, notifications | M5 and M8 | "Not evaluated", never "0 alerts", because nothing has been checked |
| Changing limits | M5 | Limits are read-only |
| Verification Summary | M8 | Nothing |
| Receiving data over HTTP, live updates | M9 | A Refresh button |
| Real sources | After M9 | `PROVIDER_...=real` stops the start with a clear message |
| Login | Before any real patient data | For local use only (A-07) |

## Test results

Last full run: 2026-12-25, Windows 11. "Linux" means the steps of the CI workflow, run by hand in the containers `python:3.13.12-slim` and `node:22.22.2-alpine`.

| Check | Result |
|---|---|
| API tests (`pytest`) | 168 passed, none skipped, on Windows and on Linux |
| Web tests (`vitest`) | 91 passed in 10 files, on Windows and on Linux |
| Lint, format, types (ruff, mypy, ESLint, tsc) | No errors, on Windows and on Linux |
| Contract files and generated types are current | Yes |
| Migration up, down, up, and no difference to the models | Passed (part of the API tests) |
| Production build and one-command start | Passed. With an empty database, everything was ready with all eight scenarios after 37 seconds (parts of the images were already built). |
| Layout, 6 routes at 8 widths (320 to 1920 px) | 48 of 48 without overflow or console errors |
| Keyboard operation, visible focus | Passed at 1280, 768 and 375 px |
| Accessibility scan (axe) | 19 scans, 0 violations. They include the error and outage states, down to 320 px. |
| Colour contrast | Text at least 5.8:1, control outlines at least 3.4:1 |
| Database stopped, API stopped | The page keeps its data, says what is wrong and recovers by itself. An idle page notices within about 15 seconds and is back within 5. |
| Known vulnerabilities in dependencies (`npm audit`, `pip-audit`) | None found |
| Independent code review of M1 to M3 | No critical, 6 important and 7 minor findings. All are fixed, with new tests. |
| CI workflow | **Never run**, because nothing has been pushed |

## Findings from the documentation review

Gaps and contradictions found while building M1 to M3. The requirements were not changed.

| ID | Finding | Handled by |
|---|---|---|
| F-01 | Demo scenarios promise alerts, buzzer and notifications, but the rule engine is planned for M5 and M8 | Scenarios load their records now. The promised alerts become tests in M5 and M8. |
| F-02 | A device has one status row, so an offline device would also look offline in all other demo sessions | P-07 |
| F-03 | The API uses codes such as `ALT-001`, but `alerts` had no column for them | P-03 |
| F-04 | Provenance includes the version of the source, but no column stored it per record | P-03 |
| F-05 | Repeated records must be recognised, but risk and technique had no unique key | P-04 |
| F-06 | It is not defined which limit applies when a metric has several, or which origin a changed limit gets | P-05, OQ-19 |
| F-07 | The thresholds table uses `RISK_SCORE`, which is not a `Metric` | A second enum, `ThresholdMetric` |
| F-08 | `fetch_readings(session_id)` cannot tell a demo provider which scenario to play | Providers receive a `SessionContext` with session, start time and scenario |
| F-09 | No milestone owns the content of the Overview page | P-15 |
| F-10 | The UI specification lists components that belong to later milestones | Each is built with its milestone, see [UI/UX Specification](docs/UI_UX_SPECIFICATION.md) |
| F-11 | No time limit says when a device counts as offline | OQ-20. In demo mode the scenario decides. |
| F-12 | The health check must fail and still say what is wrong | P-10 |
| F-13 | The documentation existed twice, in a nested folder | P-01, OQ-21 |
| F-14 | A test coverage target was to be proposed at M1 | [Testing Strategy](docs/TESTING_STRATEGY.md), OQ-22 |

## Provisional decisions

**None of these is approved.** They are low-risk defaults that kept the work moving, and each can still be changed. Please accept or change them.

| ID | Decision | Reason |
|---|---|---|
| P-01 | The maintained documents are in `docs/`, this file is in the root. `smart-inhaler-docs/` stays untouched. | Matches the planned repository layout |
| P-02 | Ports: web 3100, API 8000, PostgreSQL 5544, all bound to this computer | 3000 and 5432 are often taken |
| P-03 | Extra columns: `sessions.scenario_key`, `alerts.code`, and `source_version` on every data record | F-03, F-04 |
| P-04 | Risk and technique records are unique per session, source and measurement time | F-05 |
| P-05 | If several limits exist: `APPROVED` before `INITIAL` before `DEMO_PLACEHOLDER`. A placeholder is never applied to real data. | F-06. The second half is already a rule (C-04). |
| P-06 | `active_alerts` and `buzzer_on` are `null` until the rules exist | Zero would look like an all-clear |
| P-07 | The scenario `device_offline` uses its own demo device | F-02 |
| P-08 | A measurement time may be at most 5 minutes ahead of the server clock | "Not far in the future" had no number |
| P-09 | Risk `confidence` is required. Technique `distance` is `{value, unit}` or `null`. | The unit is still open (OQ-12) |
| P-10 | With the database down, `/system/health` answers 503 with its normal body instead of the error format | F-12 |
| P-11 | The scenario `poor_airflow` also has a wrong inhaler position | Otherwise it equals `cv_airflow_disagreement` |
| P-12 | `MIXED` looks as proposed in the UI specification: amber stripes, "includes simulated data" | OQ-14 is still open |
| P-13 | `consecutive_abnormal` is counted when it is read, and raises nothing | The alert rule is M5 |
| P-14 | The environment result is green only while its device is known to be online and at least one reading has a limit. Without any limit, `environment_out_of_range` is `null`. | Old or unjudged values are no all-clear |
| P-15 | Overview: four module summaries, session status, demo scenarios | F-09 |
| P-16 | Look of the dashboard: colours, spacing and the font Atkinson Hyperlegible Next. **Two differences from the drawn layout:** the header has two rows instead of one, and between 1024 and 1279 px the module cards use two columns instead of three to four. | The specification leaves the values to M2. Next to the sidebar, one row is too narrow for all required header fields, and four cards are too narrow below 1280 px. |
| P-17 | "Last synced" is the server time of the last successful load, not a measurement time | Not defined |

## Known limitations

- The session list in the header shows the 200 newest sessions of a patient. Older ones open through their address.
- Open the dashboard as `http://localhost:3100`. The API refuses other addresses, including `127.0.0.1:3100`.
- A demo device keeps the state its scenario gave it, so "Online" can stand next to an old last-seen time.
- While a selection list in the header is open, the accessibility scan reports four rules of the Radix component. Keyboard use is not affected.

## Conflicts and gaps found in the plan

All ten are **resolved**: the resolutions below were accepted on 2026-12-25 and are written into the other documents.

| ID | Problem | Accepted resolution |
|---|---|---|
| C-01 | Risk alert uses a "risk score" but the example response has only level and confidence | Add `risk_score`; do not use confidence; no score means no alert |
| C-02 | "Simulated" is listed beside Sent / Failed / Pending, but a simulated send can also fail | Separate delivery status from data mode |
| C-03 | Metric status is only OK / Out of Range, but six metrics have no threshold | Add `NOT_CONFIGURED` and `NO_DATA` |
| C-04 | PM2.5 breach is demonstrated but its threshold is undefined | Demo-only placeholder, never applied to real data |
| C-05 | Consecutive logic and buzzer are in M5; alert rules are in M8 | Build engine core in M5, extend in M8 |
| C-06 | Provider diagram implies pulling; ingestion endpoints imply pushing | One ingestion pipeline for both |
| C-07 | Mixed data "may be shown as SIMULATED/MIXED" | Distinct `MIXED` state, styled as not real |
| C-08 | "Configurable demo classification" vs "do not invent thresholds" | Rating written into each demo scenario |
| C-09 | Alert source ESP32 etc. while everything is simulated | Source is logical origin; data mode is separate |
| C-10 | Entity list has no place for configurable thresholds | Add `thresholds` table |

## Assumptions

| ID | Assumption |
|---|---|
| A-01 | Documentation is in English so all team members can use it as one contract |
| A-02 | The consecutive counter is per session and per metric |
| A-03 | One alert per abnormal episode |
| A-04 | Threshold limits are inclusive |
| A-05 | Late readings do not raise retroactive alerts |
| A-06 | Store UTC, display local time |
| A-07 | The local demo needs no user login |
| A-08 | Demo severity: risk Critical, environment Warning |
| A-09 | One session does not mix data modes within a domain |
| A-10 | WCAG 2.1 AA is the accessibility target |

## OPEN QUESTIONS AND PENDING DECISIONS

| ID | Owner | Question | Needed before |
|---|---|---|---|
| OQ-01 | ML | What is the risk score, what is the threshold, what does confidence mean? | M8 |
| OQ-02 | ML | Input features (including patient history such as smoking), model versioning, SHAP output format | M9 |
| OQ-03 | Airflow | Classification algorithm, thresholds and validation rules | Real integration |
| OQ-04 | Airflow | Confirm L/s (not L/min), sensor, sampling rate, calibration, inhalation detection, volume method | M6 |
| OQ-05 | Hardware | Which sensors exist; units for NO₂, SO₂, CO; reading interval | M5 |
| OQ-06 | Team, domain advisor | Limits for PM2.5, PM10, NO₂, SO₂, CO, AQI; AQI standard; validate temperature and humidity | Real integration |
| OQ-07 | Team | Does a missing reading or long time gap reset the counter? | M5 |
| OQ-08 | Team, Hardware | When does the buzzer turn off? Is manual acknowledgement needed? | M5 |
| OQ-09 | Team | How is severity assigned? | M8 |
| OQ-10 | Team | Do environment alerts notify? Recipients, channels, consent | M8 |
| OQ-11 | Airflow, CV | Should poor airflow or wrong technique raise alerts? | M8 |
| OQ-12 | CV | Frame transport and storage, distance unit, posture values, score scale | M7 |
| OQ-13 | CV, Airflow | Result for the undefined pairs; how are a frame and an inhalation matched in time? | M8 |
| OQ-14 | Team | Approve the `MIXED` wording and styling | M2 |
| OQ-15 | Hardware | HTTP or MQTT; how the buzzer command reaches the device; device authentication | M9 |
| OQ-16 | Team | Who uses the dashboard (patient, clinician, researcher) and with what roles? | M9 |
| OQ-17 | Team | Retention periods and applicable privacy and regulatory requirements | Real patient data |
| OQ-18 | Team | Who owns each module, and what is the timeline? | M1 |
| OQ-19 | Team | Which limit applies if a metric has several, and which origin does a changed limit get? (P-05) | M5 |
| OQ-20 | Hardware | After how long without data is a device offline? | M9 |
| OQ-21 | Team | Can the original package `smart-inhaler-docs/` be removed, now that `docs/` is maintained? | Any time |
| OQ-22 | Team | Accept the proposed coverage target? | M4 |

## Documentation review checklist

- [ ] All five modules documented
- [ ] `SIMULATED` and `REAL` separation is clear
- [ ] Architecture and provider interfaces defined
- [ ] Database relationships and API contracts consistent
- [ ] ESP32, ML, CV and Airflow integration requirements documented
- [ ] Alert and buzzer rules approved
- [ ] Unknown thresholds and pending decisions marked
- [ ] M0–M10 have acceptance criteria
- [x] Conflicts resolved
- [ ] Assumptions accepted or changed

## Next step

1. Review M1 to M3 and decide on P-01 to P-17.
2. Push the commit to GitHub.
3. Approve **M4, Patient Risk**. It needs no open question answered. The API already delivers everything it shows (`GET /risk/{session_id}`). To build: risk indicator, prediction, confidence, model, up to three factors labelled "Illustrative factors, not SHAP output" (BR-12), prediction time, and the states for missing and invalid data.
