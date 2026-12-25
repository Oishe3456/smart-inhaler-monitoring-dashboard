# Smart Inhaler Monitoring Dashboard

A modular monitoring dashboard for inhaler usage sessions. It runs on simulated data first and is designed so that real ML, computer vision (CV), ESP32 and airflow sources can be plugged in later without redesigning the application.

> **Prototype only.** This is not a clinically validated medical device. It does not diagnose, and simulated values are not measurements.

**Current state:** M1 to M3 are built: the foundation, the dashboard shell and the demo API. Module pages show a summary and where the data comes from. Their full views (M4–M7), the alert rules (M5, M8) and real sources (M9 and later) do not exist yet. Details and open decisions: [Project Status](PROJECT_STATUS.md).

## Start

You need [Docker](https://docs.docker.com/get-started/get-docker/) (running) and Python 3.

```text
python scripts/start.py
```

Then open **http://localhost:3100**. The first start builds two images and takes a few minutes.

The script creates local `.env` files with a random database password, starts the database, the API and the web app, updates the schema, loads eight demo scenarios into an empty database, and waits until everything answers.

| What | Address |
|---|---|
| Dashboard | http://localhost:3100 |
| API documentation | http://localhost:8000/docs |
| PostgreSQL | `127.0.0.1:5544` |

Everything listens on this computer only. `docker compose down` stops it. `docker compose down --volumes` also deletes the database.

To see other data, open **Overview**, scroll to **Demo scenarios** and load one. Every load creates a new session.

## Develop

Use this setup to see code changes immediately. It needs Python 3.13 and Node.js 22 (22.22.2 or later). The database runs in Docker, the two applications run directly on the computer. They use the same ports as the containers, so stop those first with `docker compose stop api web`.

```text
python scripts/setup_env.py
docker compose up --detach --wait db
```

API, in `apps/api`:

```text
python -m venv .venv
.venv\Scripts\activate                 (macOS and Linux: source .venv/bin/activate)
pip install --require-hashes -r requirements-dev.lock
alembic upgrade head
python -m app.demo.maintenance seed
uvicorn --factory app.main:create_app --reload --port 8000
```

Web app, in `apps/web`:

```text
npm ci
npm run dev
```

### Checks

| In `apps/api` | Command |
|---|---|
| Tests (need the database) | `python -m pytest -n 4` |
| Lint and format | `ruff check .` and `ruff format --check .` |
| Types | `mypy` |
| Contract files are current | `python -m app.export_contracts --check` |

| In `apps/web` | Command |
|---|---|
| Tests | `npm test` |
| Lint | `npm run lint` |
| Types | `npm run typecheck` |
| API types match the contract | `npm run types:check` |
| Production build | `npm run build` |

`.github/workflows/ci.yml` runs all of them, and the one-command start, for every pull request.

### Common changes

- **API contract:** change the schemas in `apps/api/app/schemas`, run `python -m app.export_contracts` in `apps/api`, then `npm run types:generate` in `apps/web`. Commit the generated files with the code.
- **Database:** change the models, run `alembic revision --autogenerate -m "what changes"`, read the generated file, then run `alembic upgrade head`.
- **Demo data:** `python -m app.demo.maintenance reset` deletes all simulated records and loads every scenario again. `seed` loads them only into an empty database.
- **Ports:** change them in `.env`. `apps/api/.env` and `apps/web/.env` repeat the addresses for running outside Docker, so change them there too.

### Dependencies

All versions are exact and locked.

- **Web:** `npm install --save-exact <package>@<version>`
- **API:** edit `apps/api/pyproject.toml`, then rebuild both lock files in `apps/api` with [uv](https://docs.astral.sh/uv/):

```text
uv pip compile pyproject.toml --universal --generate-hashes --python-version 3.13 -o requirements.lock
uv pip compile pyproject.toml --extra dev --universal --generate-hashes --python-version 3.13 -o requirements-dev.lock
```

Look for known vulnerabilities after every change: `npm audit` in `apps/web`, and `uvx pip-audit --disable-pip --require-hashes -r requirements-dev.lock` in `apps/api`.

## Troubleshooting

| Problem | Reason and solution |
|---|---|
| `port is already allocated` | Another program uses that port. Choose a different one in `.env`. |
| The dashboard says Offline, but the API runs | Open it as `http://localhost:3100`, not `127.0.0.1`. The API accepts only that address. |
| An error message names a request, such as `req-1a2b3c4d5e6f` | Look for that ID in `docker compose logs api`. The line says which request failed, and with which error. |
| `password authentication failed` after `.env` was deleted | The database keeps the password it was created with. Restore the old `.env`, or delete the demo database with `docker compose down --volumes` and start again. |
| `PROVIDER_...=real, but no real ... adapter exists yet` | Intended: the API never falls back to demo data silently. Set it to `demo`. |

## Repository layout

```text
├── apps/
│   ├── api/           # FastAPI service
│   │   ├── app/       # api → services → repositories → models; integrations, demo
│   │   ├── migrations/
│   │   └── tests/     # unit, api, db
│   └── web/           # Next.js dashboard
│       ├── app/       # routes
│       ├── components/# ui, layout, status, shared
│       ├── features/  # session, overview; one folder per module from M4
│       └── lib/, hooks/, types/
├── contracts/         # generated: OpenAPI and ingest JSON Schemas
├── docs/              # project documentation
├── infrastructure/    # Dockerfiles, database initialisation
├── scripts/           # start.py, setup_env.py
└── PROJECT_STATUS.md
```

`smart-inhaler-docs/` is the original documentation package. It is unchanged; the maintained version is in `docs/`.

## Documentation map

| Read this | To learn |
|---|---|
| [Project Status](PROJECT_STATUS.md) | Progress, decisions, findings, open questions, test results |
| [Project Overview](docs/PROJECT_OVERVIEW.md) | What we are building and why |
| [Product Requirements](docs/PRODUCT_REQUIREMENTS.md) | Feature behaviour and business rules |
| [System Architecture](docs/SYSTEM_ARCHITECTURE.md) | Layers, data flow, providers, alert engine |
| [Tech Stack](docs/TECH_STACK.md) | Technology choices, reasons and versions |
| [Database Design](docs/DATABASE_DESIGN.md) | Tables, relationships, indexes |
| [API Specification](docs/API_SPECIFICATION.md) | Endpoints, their status, errors |
| [Data Contracts](docs/DATA_CONTRACTS.md) | Enums, units, payload shapes |
| [Demo Data Strategy](docs/DEMO_DATA_STRATEGY.md) | Demo providers and scenarios |
| [Integration Guide](docs/INTEGRATION_GUIDE.md) | How each team member connects real modules |
| [UI/UX Specification](docs/UI_UX_SPECIFICATION.md) | Layout, components, states, tokens |
| [Implementation Roadmap](docs/IMPLEMENTATION_ROADMAP.md) | Milestones M0–M10 |
| [Testing Strategy](docs/TESTING_STRATEGY.md) | What to test and how |
| [Security and Privacy](docs/SECURITY_AND_PRIVACY.md) | Protections and limits |

Each fact has one home, so that documents cannot contradict each other:

- Business rules (`BR-xx`): Product Requirements
- Enums, units, field names: Data Contracts
- Assumptions (`A-xx`), conflicts (`C-xx`), findings (`F-xx`), provisional decisions (`P-xx`), open questions (`OQ-xx`): Project Status

Change the home document first, then anything that refers to it.
