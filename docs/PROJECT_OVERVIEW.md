# Project Overview

## Problem and purpose

Information about one inhaler usage session comes from different places: a risk model, environmental sensors, an airflow sensor and a camera. This dashboard shows them together, per patient and session, and raises software alerts from defined rules.

## Objectives

- Patient and session based monitoring
- Visualisation of sensor data, ML predictions, CV technique analysis and airflow performance
- Automated software alerts, with buzzer and notification event tracking
- Later replacement of demo sources with real hardware and models
- A clear, always-visible distinction between simulated and real data

**Project principle:** the dashboard must remain fully usable with demo resources, and its architecture must allow replacing them with real integrations.

## Scope

| In scope (M0–M10) | Out of scope for this plan |
|---|---|
| Web dashboard and REST API | Actual ML, CV, ESP32 or airflow integration |
| PostgreSQL storage | Real SMS, email or push delivery |
| Demo providers and scenarios | Native mobile app |
| Alert engine, simulated buzzer and notifications | Clinical validation or diagnosis |
| Ingestion endpoints, WebSocket, adapters (M9) | Use with real patient data |

Real integrations become separate milestones once the resources exist.

## Available resources today

None of the following is available: real back end, ML model, CV model, ESP32 hardware, sensors, airflow source. Each is represented by a demo provider (see [Demo Data Strategy](DEMO_DATA_STRATEGY.md)).

## Team roles

| Role | Delivers |
|---|---|
| ML developer | Risk prediction and SHAP output |
| CV developer | Frame, detections, landmarks, technique result |
| Hardware developer | ESP32, environment sensors, buzzer |
| Airflow developer | Flow samples, derived measurements, classification logic |
| Dashboard developer | Front end, back end, integrations |

Names and dates are not assigned yet (OQ-18).

## Glossary

| Term | Meaning |
|---|---|
| Session | One monitoring period for one patient |
| Provider | Back-end component that supplies or sends data for one domain |
| Data mode | Whether a record is `SIMULATED` or `REAL` |
| Provenance | Which source produced a record, when, and in which version |
| SHAP | Method that attributes a model prediction to its input features |
