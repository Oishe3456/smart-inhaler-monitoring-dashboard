# Project Status

Last updated: 2026-12-25

## Current state

- Milestone: **M0, awaiting team review**.
- No existing repository or code was provided with the plan, so this documentation assumes a new, empty project.
- No application code, dependencies or infrastructure exist.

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

Build the first runnable dashboard with demo data. Assumptions and open questions are reviewed alongside.
