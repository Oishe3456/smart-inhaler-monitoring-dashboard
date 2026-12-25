# Implementation Roadmap

A milestone is complete only when its acceptance criteria and tests pass. No dates are set (OQ-18). Where the project stands: [Project Status](../PROJECT_STATUS.md#milestones).

```mermaid
flowchart LR
  M0 --> M1 --> M2 --> M3
  M1 --> M3
  M3 --> M4 & M5 & M6 & M7
  M4 & M5 & M6 & M7 --> M8 --> M9 --> M10
```

The alert engine core is built in M5, where it is first needed, and extended in M8 (C-05).

## M0 — Planning and Documentation
- **Objective:** agree what to build.
- **Scope:** documents only.
- **Tasks:** write and review documentation; decide conflicts and assumptions.
- **Depends on:** nothing.
- **Deliverables:** this documentation set.
- **Acceptance:** review checklist in Project Status is passed.
- **Testing:** cross-document consistency check.

## M1 — Project Foundation
- **Objective:** both applications run.
- **Scope:** skeletons and tooling.
- **Tasks:** repository, Next.js, FastAPI, PostgreSQL, Docker, environment config, health endpoint, linting, test runners, CI.
- **Depends on:** M0 approval.
- **Deliverables:** running front end and back end.
- **Acceptance:** one documented command starts everything; `/api/v1/system/health` reports API and database; no secrets in git.
- **Testing:** health endpoint test; one front-end smoke test.

## M2 — Design System and Global Layout
- **Objective:** complete dashboard shell.
- **Scope:** layout and shared components, with loading and empty states.
- **Tasks:** tokens, sidebar, header, selector, data mode badge, shared components.
- **Depends on:** M1.
- **Deliverables:** navigable shell.
- **Acceptance:** all six routes work on desktop, tablet and mobile; header shows all required fields, using "No data" where none exists.
- **Testing:** component tests; keyboard and responsive checks.

## M3 — Backend and Demo Infrastructure
- **Objective:** working demo API.
- **Scope:** schema, contracts, ingestion service, providers, scenarios, read endpoints.
- **Tasks:** models and migrations, Pydantic schemas, repositories, demo providers, scenario loader, patient and session endpoints, OpenAPI export and type generation.
- **Depends on:** M1; header wiring needs M2.
- **Deliverables:** demo API with synthetic patients.
- **Acceptance:** every scenario loads repeatably; all records carry provenance; the header shows patient, session and mode from the API.
- **Testing:** API, database constraint and determinism tests.

## M4 — Patient Risk
- **Objective:** functional risk module.
- **Scope:** display and validation; no alerting yet.
- **Tasks:** risk indicator, confidence, model info, top three factors, API integration.
- **Depends on:** M2, M3.
- **Deliverables:** risk page.
- **Acceptance:** all required fields shown; illustrative factors labelled; invalid response handled.
- **Testing:** validation unit tests; missing and invalid data UI tests.

## M5 — Environment
- **Objective:** functional environment module.
- **Scope:** eight metrics, thresholds, consecutive rule, simulated buzzer.
- **Tasks:** cards, trends, threshold config, rule engine core, alert and buzzer records, buzzer card.
- **Depends on:** M2, M3.
- **Deliverables:** environment page.
- **Acceptance:** BR-20 to BR-31 pass; unconfigured metrics show "Limit not configured".
- **Testing:** unit tests for reset, boundary, duplicate, out-of-order and episode cases.

## M6 — Airflow
- **Objective:** functional airflow module.
- **Scope:** measurements, chart, rating display.
- **Tasks:** three cards, flow vs time chart, rating with method label.
- **Depends on:** M2, M3.
- **Deliverables:** airflow page.
- **Acceptance:** chart has labelled axes and sample points; no threshold logic in code; null rating shows "Not rated".
- **Testing:** contract tests; empty and partial data.

## M7 — Technique
- **Objective:** CV demo interface.
- **Scope:** placeholder frame, overlays, results.
- **Tasks:** overlay component, boxes, landmarks, result, measurements, score, recommendations, disclaimer.
- **Depends on:** M2, M3.
- **Deliverables:** technique page.
- **Acceptance:** overlays stay aligned at any size; all four results render; disclaimer always visible.
- **Testing:** coordinate scaling unit tests; visual check.

## M8 — Alert and Verification Engine
- **Objective:** complete alert system.
- **Scope:** risk rule, history, notification simulation, buzzer history, verification.
- **Tasks:** extend rule engine, alert page, filters, detail view, demo notifier, verification service.
- **Depends on:** M4–M7.
- **Deliverables:** functional alert system.
- **Acceptance:** BR-13 and BR-60 to BR-64 pass; verification table fully covered; failures visibly simulated.
- **Testing:** rule and truth-table tests; scenario end-to-end tests.

## M9 — Real-time and Integration Readiness
- **Objective:** ready to receive real sources.
- **Scope:** infrastructure only; no real hardware or model.
- **Tasks:** WebSocket, ingest endpoints, source keys, provider switching, device status, validation, adapter stubs, error handling.
- **Depends on:** M8.
- **Deliverables:** integration-ready architecture and test client.
- **Acceptance:** a simulated external client can push each record type; missing real config fails at startup; reconnect recovers state.
- **Testing:** contract, idempotency, authentication and offline tests.

## M10 — QA and Handover
- **Objective:** release candidate.
- **Scope:** quality, security, documentation.
- **Tasks:** complete tests, responsive and security checks, update docs, handover session.
- **Depends on:** M9.
- **Deliverables:** release candidate and handover notes.
- **Acceptance:** all tests pass; a new developer can set up from the README; open issues listed.
- **Testing:** full regression over all scenarios.
