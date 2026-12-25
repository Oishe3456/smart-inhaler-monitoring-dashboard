# Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Front end | Next.js (App Router), React | Routing and layouts suit a multi-page dashboard |
| Language | TypeScript | Catches contract mismatches at build time |
| Styling | Tailwind CSS | One source of design tokens |
| Components | shadcn/ui | Accessible components whose code we own |
| Icons | Lucide React | Consistent icon set |
| Charts | Recharts | Declarative React charts for trends and flow curves |
| Back end | Python, FastAPI | Same language family as ML/CV work; generates OpenAPI |
| Validation | Pydantic | Typed request and response checks |
| Database | PostgreSQL | Relational integrity, JSON columns for variable payloads |
| ORM and migrations | SQLAlchemy, Alembic | Versioned schema changes |
| Communication | REST; WebSocket later | Simple first, live updates when real sources exist |
| Testing | Pytest, Vitest, API and integration tests | Covers both applications |
| Infrastructure | Docker, environment variables | Same setup for every developer |
| API documentation | OpenAPI | The integration contract |

## Versions

Chosen at M1 as the current stable releases that work together. The lock files are binding: `apps/web/package-lock.json`, `apps/api/requirements.lock` and `requirements-dev.lock` (with hashes).

| Part | Version |
|---|---|
| Python | 3.13 (container 3.13.12) |
| FastAPI, Uvicorn | 0.168.4, 0.58.0 |
| Pydantic, pydantic-settings | 2.14.4, 2.16.4 |
| SQLAlchemy (async), asyncpg, Alembic | 2.1.10, 0.32.0, 1.20.1 |
| PostgreSQL | 17 |
| Node.js | 22.22.2 |
| Next.js, React | 16.5.3, 19.3.1 |
| TypeScript, Tailwind CSS | 5.9.3, 4.3.3 |
| Radix UI (under the shadcn/ui components), Lucide | 1.9.1, 1.96.0 |
| Recharts | 3.11.3, installed for the charts of M5 and M6, not used yet |
| Pytest, Vitest, Testing Library | 9.2.0, 5.1.2, 16.3.3 |
| Ruff, mypy, ESLint | 0.17.8, 2.5.0, 10.17.0 |
| openapi-typescript | 7.13.0 |

How to update them: [README](../README.md#dependencies).

## Choices made in M1 to M3

- **Async database access.** The API mostly waits for the database, and WebSockets follow in M9.
- **No data-fetching library.** One hook covers loading, errors, outdated answers and reloading.
- **The browser calls the API directly.** Next.js only serves the pages. "Online" therefore really means browser to API, as the requirements define it.
- **The font is served by the application,** so no visitor's browser contacts a font service.

## Contract flow

FastAPI schemas → `contracts/openapi.json` → generated TypeScript types in `apps/web/types`. A contract change that is not regenerated fails two checks: `python -m app.export_contracts --check` and `npm run types:check`.

## Deliberately not chosen yet

Authentication library, hosting, message broker, MQTT, object storage for frames. Decide when a requirement needs them (OQ-12, OQ-15, OQ-16).
