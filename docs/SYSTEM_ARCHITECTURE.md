# System Architecture

**Status after M3:** both applications, the ingestion pipeline, the provider interfaces and all demo providers exist. Still to come: the rule engine (M5, extended in M8), the `/ingest` endpoints, WebSocket and source authentication (M9), and real adapters.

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
├── api/v1/          # system, sessions, modules, events, demo
├── core/            # config, database, errors, logging, middleware (request ID)
├── models/          # database entities
├── schemas/         # enums, ingest payloads, responses
├── repositories/    # database queries
├── services/        # ingestion, limits, data mode, reading
├── integrations/    # provider interfaces, and the registry that selects them
├── demo/            # providers/, scenarios/, seed and reset
├── export_contracts.py
└── main.py
```

Dependencies point one way: `api → services → repositories → models`. Services use `integrations` and `demo` only through provider interfaces. Each real adapter gets its own folder in `integrations/` when its resource exists. `core/security.py` follows with M9.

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

What the ingestion service guarantees, for every source:

- **Provenance comes from the server.** Mode and type are copied from the registered source. A payload with its own `data_mode` is refused.
- **Repeats are harmless.** The same record again returns the existing one. Different content for the same key is a conflict.
- **No blending.** One session holds either simulated or real records per domain (A-09).
- **All or nothing.** The caller commits, so a scenario is loaded completely or not at all.
- **Refusals leave a trace.** The log names the record and the reason, but none of its values (BR-10).

## Provider interfaces

| Direction | Interface | Demo implementation | Future real implementation |
|---|---|---|---|
| Inbound | `RiskProvider` | `DemoRiskProvider` | ML model service |
| Inbound | `EnvironmentProvider` | `DemoEnvironmentProvider` | ESP32 |
| Inbound | `AirflowProvider` | `DemoAirflowProvider` | Airflow device or service |
| Inbound | `TechniqueProvider` | `DemoTechniqueProvider` | CV pipeline |
| Outbound | `BuzzerProvider` | `DemoBuzzerProvider` | ESP32 buzzer |
| Outbound | `NotificationProvider` | `DemoNotificationProvider` | Push / SMS / email |

Two of the six, from `integrations/interfaces.py`:

```python
@dataclass(frozen=True)
class SessionContext:
    session_id: str
    started_at: datetime
    scenario_key: str | None = None  # only demo providers read this

class EnvironmentProvider(Protocol):
    async def fetch_readings(self, session: SessionContext) -> Sequence[EnvironmentReadingIn]: ...

class BuzzerProvider(Protocol):
    async def set_state(self, session: SessionContext, *, on: bool, reason: str) -> CommandResult: ...
```

`integrations/registry.py` selects one provider per domain from the `PROVIDER_*` settings. `real` without an adapter stops the start.

```mermaid
classDiagram
  class EnvironmentProvider {
    <<interface>>
    fetch_readings(session)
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
├── app/            # layout.tsx, (dashboard)/ with one folder per page
├── components/     # ui/, layout/, status/, shared/
├── features/       # session/, overview/; one folder per module from M4
├── lib/            # api/, constants/, format.ts
├── hooks/          # useApiResource, useConnection
├── types/          # generated from the OpenAPI contract
├── config/         # environment variables
└── test/           # test setup and a stand-in for the API
```

Rules: feature-based organisation, one typed API client, no business rules in components.

How data reaches the screen:

- **The address holds the selection:** `?patient=PAT-001&session=SES-008`. Reloading or sharing it opens the same session. `SessionProvider` fills in the newest session if none is named, and corrects a patient that does not match.
- **The latest choice of the user wins.** A scenario that finishes loading after the user has opened another session or page does not replace it.
- **`useApiResource`** loads one endpoint. When another one is opened, it drops the old answer and ignores a late one. It keeps the last data when a reload fails.
- **`useConnection`** asks for the API health every 15 seconds, and every 5 seconds during an outage. Any request that fails as in an outage (no answer, or `503`) triggers a check at once. After a recovery everything is loaded again.
- **`lib/api/endpoints.ts`** ties each path to its generated response type, so a wrong path or field is a compile error.

## Real time

Until M9 the front end refreshes by request (Refresh button, and automatically after an outage). From M9, `WS /api/v1/ws/sessions/{session_id}` sends change events. On reconnect the client re-reads through REST, so a missed event cannot leave stale data.

## Failure behaviour

| Failure | Behaviour |
|---|---|
| API or database not reachable | Banner with the reason. The last data stays, with its time. Recovers without a reload. |
| Database accepts no work | The API stops waiting after 5 seconds and answers `503`. The browser waits 10 seconds, so the banner still names the right cause. |
| Device state cannot be loaded, or an outage | The device is shown as "Unknown", and the environment card gives no all-clear |
| A list for the patient or session selection fails | A message above the page names it and offers another attempt. The open session stays. |
| One module's API call fails | That module shows an error; others keep working |
| Source stops sending | Device shown `OFFLINE`; last values shown with their time |
| Real source fails | Never silently replaced by demo data |
| Notification fails | Event stored as `FAILED`; the alert remains |
