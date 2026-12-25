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

## Version policy

The plan names no versions. At M1, choose current stable releases, pin them with lock files and record them here.

## Contract flow

FastAPI schemas → `contracts/openapi.json` → generated TypeScript types in `apps/web/types`. A contract change that is not regenerated should fail CI.

## Deliberately not chosen yet

Authentication library, hosting, message broker, MQTT, object storage for frames. Decide when a requirement needs them (OQ-12, OQ-15, OQ-16).
