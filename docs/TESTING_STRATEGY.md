# Testing Strategy

Every milestone ships with its tests. Commands: [README](../README.md#checks). Latest results: [Project Status](../PROJECT_STATUS.md#test-results).

| Level | Tool | Verifies |
|---|---|---|
| Unit | Pytest, Vitest | Business rules, formatting, coordinate scaling |
| API | Pytest | Request and response contracts, errors |
| Database | Pytest with PostgreSQL | Relationships, constraints, persistence |
| Integration | API plus front end | Data reaches the screen correctly |
| Scenario | Demo scenarios | Expected result of each scenario |
| UI | Browser and manual checks | Responsive layout, states, accessibility |

## Critical cases

| Case | Expected | Tested |
|---|---|---|
| 3 abnormal readings | Exactly one alert | M5 |
| 2 abnormal, 1 normal, 1 abnormal | No alert | M5 |
| 6 abnormal in a row | Still one alert | M5 |
| Value equal to a limit | `OK` | Yes |
| Duplicate reading | Counted once | Stored once: yes. Counting: M5 |
| Out-of-order timestamps | Correct chart order, no retroactive alert | M5 |
| Missing sensor data | `NO_DATA`, no crash | Yes |
| Offline device | `OFFLINE` with last reading time | Yes |
| Invalid ML response | Rejected, module shows error or last valid result | Rejected: yes. Display: M4 |
| CV confidence unavailable | "Unavailable" | M7 |
| Airflow unavailable | `CANNOT_VERIFY` | M8 |
| Notification failed | Alert kept, "Failed (simulated)" | M8 |
| Multiple sessions | No data crosses between sessions | Yes |
| Demo payload claiming `REAL` | Ignored or rejected | Yes, rejected |
| Derived alert from simulated input | `SIMULATED` | M5 |
| One real module among simulated | Dashboard `MIXED` | Yes |
| API or database fails while the page is open | Last data stays, with its time; recovers by itself | Yes |

## Rules

- Rule engine tests cover every `BR` rule it implements, and name it.
- Tests use fixed clocks and deterministic scenarios.
- Test data is synthetic.
- CI blocks a merge on failing tests or an out-of-date OpenAPI contract.

## How the tests are built

- API tests use a real PostgreSQL database whose name must end in `_test`, never the demo database. Each test runs in a transaction that is rolled back. With `-n 4`, every worker has its own database.
- Python warnings count as failures.
- Web tests render real components. Only the network is replaced, by a stand-in API built from the generated contract types.
- Layout, keyboard use and contrast are checked in a browser by hand or by script. There are no automated end-to-end tests yet; they are planned for M8.

## Coverage target

**Proposed, not approved (OQ-22):** at least 90% for the API and 85% of lines for the web app. Measured after M3: 97% for the API (statements and branches) and 91.5% of lines for the web app. The rest is mostly command-line code and thin page files. CI does not enforce it.
