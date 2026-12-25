# Testing Strategy

Every milestone ships with its tests.

| Level | Tool | Verifies |
|---|---|---|
| Unit | Pytest, Vitest | Business rules, formatting, coordinate scaling |
| API | Pytest | Request and response contracts, errors |
| Database | Pytest with PostgreSQL | Relationships, constraints, persistence |
| Integration | API plus front end | Data reaches the screen correctly |
| Scenario | Demo scenarios | Expected result of each scenario |
| UI | Browser and manual checks | Responsive layout, states, accessibility |

## Critical cases

| Case | Expected |
|---|---|
| 3 abnormal readings | Exactly one alert |
| 2 abnormal, 1 normal, 1 abnormal | No alert |
| 6 abnormal in a row | Still one alert |
| Value equal to a limit | `OK` |
| Duplicate reading | Counted once |
| Out-of-order timestamps | Correct chart order, no retroactive alert |
| Missing sensor data | `NO_DATA`, no crash |
| Offline device | `OFFLINE` with last reading time |
| Invalid ML response | Rejected, module shows error or last valid result |
| CV confidence unavailable | "Unavailable" |
| Airflow unavailable | `CANNOT_VERIFY` |
| Notification failed | Alert kept, "Failed (simulated)" |
| Multiple sessions | No data crosses between sessions |
| Demo payload claiming `REAL` | Ignored or rejected |
| Derived alert from simulated input | `SIMULATED` |
| One real module among simulated | Dashboard `MIXED` |

## Rules

- Rule engine tests cover every `BR` rule it implements, and name it.
- Tests use fixed clocks and deterministic scenarios.
- Test data is synthetic.
- CI blocks a merge on failing tests or an out-of-date OpenAPI contract.

A coverage target is not set; propose one at M1.
