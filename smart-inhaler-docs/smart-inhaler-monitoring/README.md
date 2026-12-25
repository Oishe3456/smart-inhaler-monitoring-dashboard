# Smart Inhaler Monitoring Dashboard

A modular monitoring dashboard for inhaler usage sessions. It runs on simulated data first and is designed so that real ML, computer vision (CV), ESP32 and airflow sources can be plugged in later without redesigning the application.

> **Prototype only.** This is not a clinically validated medical device. It does not diagnose, and simulated values are not measurements.

**Current state:** documentation only (milestone M0). No application code exists yet. See [Project Status](docs/PROJECT_STATUS.md).

## Modules

1. Patient Risk
2. Environment
3. Airflow
4. Inhaler Technique
5. Alerts and Notifications

Plus an optional **Verification Summary** that compares the CV result with the airflow result.

## Planned stack

Next.js (App Router) + TypeScript + Tailwind CSS on the front end; FastAPI + SQLAlchemy on PostgreSQL on the back end. See [Tech Stack](docs/TECH_STACK.md).

## Planned repository layout

```text
smart-inhaler-monitoring/
├── apps/web/          # Next.js dashboard
├── apps/api/          # FastAPI service
├── contracts/         # OpenAPI and JSON Schemas
├── docs/              # This documentation
├── infrastructure/    # Docker and deployment config
├── scripts/           # Development scripts
└── README.md
```

## Documentation map

| Read this | To learn |
|---|---|
| [Project Overview](docs/PROJECT_OVERVIEW.md) | What we are building and why |
| [Product Requirements](docs/PRODUCT_REQUIREMENTS.md) | Feature behaviour and business rules |
| [System Architecture](docs/SYSTEM_ARCHITECTURE.md) | Layers, data flow, providers, alert engine |
| [Tech Stack](docs/TECH_STACK.md) | Technology choices and reasons |
| [Database Design](docs/DATABASE_DESIGN.md) | Tables, relationships, indexes |
| [API Specification](docs/API_SPECIFICATION.md) | Endpoints and errors |
| [Data Contracts](docs/DATA_CONTRACTS.md) | Enums, units, payload shapes |
| [Demo Data Strategy](docs/DEMO_DATA_STRATEGY.md) | Demo providers and scenarios |
| [Integration Guide](docs/INTEGRATION_GUIDE.md) | How each team member connects real modules |
| [UI/UX Specification](docs/UI_UX_SPECIFICATION.md) | Layout, components, states |
| [Implementation Roadmap](docs/IMPLEMENTATION_ROADMAP.md) | Milestones M0–M10 |
| [Testing Strategy](docs/TESTING_STRATEGY.md) | What to test and how |
| [Security and Privacy](docs/SECURITY_AND_PRIVACY.md) | Protections and limits |
| [Project Status](docs/PROJECT_STATUS.md) | Progress, assumptions, conflicts, open questions |

## Where each rule lives

To avoid contradictions, each fact has one home:

- Business rules (`BR-xx`): Product Requirements
- Enums, units, field names: Data Contracts
- Assumptions (`A-xx`), conflicts (`C-xx`), open questions (`OQ-xx`): Project Status

Change the home document first, then anything that refers to it.
