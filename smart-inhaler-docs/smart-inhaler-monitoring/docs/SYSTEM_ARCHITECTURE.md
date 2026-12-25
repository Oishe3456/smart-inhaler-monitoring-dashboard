# System Architecture

## Overview

One repository (monorepo) holds two independent applications that communicate only over the documented API.

```mermaid
flowchart LR
  U[User browser] --> W[apps/web - Next.js]
  W -- REST /api/v1 --> A[apps/api - FastAPI]
  A -. WebSocket, future .-> W
  A --> DB[(PostgreSQL)]
  D[Demo providers] --> A
  R[Real ML / CV / ESP32 / Airflow] -. future ingest .-> A
  A -- commands --> O[Buzzer and notification adapters]
```

## Back-end layers

```text
apps/api/app/
├── api/v1/          # patients, sessions, risk, environment, airflow, technique, alerts, notifications
├── core/            # config.py, database.py, security.py
├── models/          # database entities
├── schemas/         # request and response validation
├── repositories/    # database queries
├── services/        # business logic
├── integrations/    # ml/, cv/, esp32/, airflow/, notifications/
├── demo/            # providers/, scenarios/
└── main.py
```

Dependencies point one way: `api → services → repositories → models`. Services use `integrations` and `demo` only through provider interfaces.

## One data pipeline for demo and real

Real hardware and models will mostly **push** data to us, while a demo provider is something we **call**. If reads went to whichever provider is active, demo and real would follow different paths and the alert logic would be tested on only one. So both are designed to feed the same ingestion service (C-06):

```mermaid
flowchart TD
  DP[Demo provider] --> IS[Ingestion service]
  EP[POST /ingest - real sources] --> IS
  PA[Real pull adapter, if a source cannot push] --> IS
  IS --> V{Schema and range checks}
  V -- invalid --> X[Reject and log]
  V -- valid --> S[Assign data_mode from registered source]
  S --> DB[(Database)]
  DB --> RE[Rule engine]
  RE --> DB
  DB --> Q[Query services] --> API[GET endpoints] --> FE[Front end]
```

This keeps the intent of the original plan (service layer in front of swappable providers). Decision accepted (C-06).

## Provider interfaces

| Direction | Interface | Demo implementation | Future real implementation |
|---|---|---|---|
| Inbound | `RiskProvider` | `DemoRiskProvider` | ML model service |
| Inbound | `EnvironmentProvider` | `DemoEnvironmentProvider` | ESP32 |
| Inbound | `AirflowProvider` | `DemoAirflowProvider` | Airflow device or service |
| Inbound | `TechniqueProvider` | `DemoTechniqueProvider` | CV pipeline |
| Outbound | `BuzzerProvider` | `DemoBuzzerProvider` | ESP32 buzzer |
| Outbound | `NotificationProvider` | `DemoNotificationProvider` | Push / SMS / email |

Illustrative shape, not implementation:

```python
class EnvironmentProvider(Protocol):
    async def fetch_readings(self, session_id: str) -> list[EnvironmentReadingIn]: ...

class BuzzerProvider(Protocol):
    async def set_state(self, session_id: str, on: bool, reason: str) -> CommandResult: ...
```

```mermaid
classDiagram
  class EnvironmentProvider {
    <<interface>>
    fetch_readings(session_id)
  }
  EnvironmentProvider <|.. DemoEnvironmentProvider
  EnvironmentProvider <|.. Esp32EnvironmentProvider
  IngestionService --> EnvironmentProvider
```

## Alert workflow

```mermaid
flowchart TD
  E[New environment reading] --> T{Threshold configured?}
  T -- no --> N[Status NOT_CONFIGURED, no alert]
  T -- yes --> B{Out of range?}
  B -- no --> Z[Reset counter, clear episode]
  B -- yes --> C[Increment counter]
  C --> K{Counter at least 3 and no open episode?}
  K -- yes --> AL[Create environment alert]
  K -- no --> W[Wait]
  R[New risk prediction] --> RT{risk_score above threshold?}
  RT -- yes --> RA[Create risk alert]
  RA --> BZ[Buzzer ON]
  AL --> BZ
  RA --> NO[Notification event]
```

The rule engine runs in `services/`, never in the UI. Counter state is derived from stored readings, or kept in a table updated in the same transaction, so a restart does not lose it.

## Front-end structure

```text
apps/web/
├── app/            # layout.tsx, page.tsx, overview/, patient-risk/, environment/, airflow/, technique/, alerts/
├── components/     # layout/, ui/, charts/, status/, shared/
├── features/       # patient-risk/, environment/, airflow/, technique/, alerts/
├── lib/            # api/, utils/, constants/
├── hooks/
├── types/          # generated from the OpenAPI contract
└── config/
```

Rules: feature-based organisation, one typed API client, no business rules in components.

## Real time

Until M9 the front end refreshes by request (manual refresh and optional polling). From M9, `WS /api/v1/ws/sessions/{session_id}` sends change events. On reconnect the client re-reads through REST, so a missed event cannot leave stale data.

## Failure behaviour

| Failure | Behaviour |
|---|---|
| One module's API call fails | That module shows an error; others keep working |
| Source stops sending | Device shown `OFFLINE`; last values shown with their time |
| Real source fails | Never silently replaced by demo data |
| Notification fails | Event stored as `FAILED`; the alert remains |
