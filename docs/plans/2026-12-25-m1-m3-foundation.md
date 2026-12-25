# M1–M3 Implementation Plan

**Goal:** a runnable shell and demo API whose data path is the same one real sources will use.
**Spec:** the documents in `docs/`. Decisions made here are listed as provisional (`P-xx`) in `PROJECT_STATUS.md`.
**Stops before:** M4–M7 module views, the rule engine (M5), risk alerting, verification (M8), ingest endpoints and WebSocket (M9).

## Constraints

- `api → services → repositories → models`; providers are reached only through interfaces.
- The UI gets everything from `/api/v1`. No bundled data.
- `data_mode` is copied from the registered source by the server (BR-02) and never read from a payload.
- Every demo record: `SIMULATED`, `source_type=DEMO`, `UNVALIDATED`.

## Tasks

1. **M1 foundation.** Compose (db, api, web), settings, error envelope, `/system/health`, lint, type checks, test runners, CI file. *Proof:* health is 200 with the database and 503 without it.
2. **M3 schema.** SQLAlchemy models and first Alembic migration with CHECK, UNIQUE and partial unique constraints. *Proof:* upgrade, downgrade, upgrade, no autogenerate drift; constraint tests on PostgreSQL.
3. **M3 contracts.** Pydantic enums, ingest schemas, read schemas. *Proof:* rejection tests (range, unit, order, a payload claiming `REAL`).
4. **M3 ingestion.** `IngestionService` accepts provider or (later) HTTP input, assigns provenance, is idempotent. *Proof:* repeat returns the same record; changed content conflicts; no mode mixing within a domain.
5. **M3 providers and scenarios.** Six protocols, six demo implementations, eight scenarios, a fail-fast registry. *Proof:* each scenario activated twice gives identical values and offsets.
6. **M3 read API.** Endpoints from `API_SPECIFICATION.md` that need no rule engine. *Proof:* API tests, OpenAPI export, generated TypeScript types.
7. **M2 shell.** Tokens, sidebar, header, selectors, mode badge, shared components, six routes. *Proof:* component tests and browser checks at three widths plus keyboard.
8. **Verification.** Full suites, compose start from a clean build, documentation sync.

## Review focus

- API down, or going down after data has loaded: keep the last data, show its time, say offline.
- Unknown session in the URL: a clear message and a way back, not a crash.
- A scenario is activated twice at the same time: codes stay unique.
- No sessions at all: the header says "No data".
- Late responses after switching session must not overwrite the newer selection.
