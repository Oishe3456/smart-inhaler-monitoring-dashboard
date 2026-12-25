# UI/UX Specification

## Direction

Professional healthcare monitoring, light theme by default, readable dense data, restrained colour, minimal animation. No decorative gradients, no heavy glassmorphism, nothing that looks like a generic template. A dark theme is not in scope.

## Layout

```text
┌──────────┬───────────────────────────────────────────────────────┐
│          │ Name · Patient ▾ · Session ▾ · Synced · Online · MODE │
│ Sidebar  ├───────────────────────────────────────────────────────┤
│          │ Page title · time range · refresh                     │
│          │ Module content                                        │
└──────────┴───────────────────────────────────────────────────────┘
```

The header stays visible while scrolling.

**Sidebar:** Overview, Patient Risk, Environment, Airflow, Technique, Alerts & Notifications. Settings and System Health may come later.

## Data mode indicator

The most important element in the header.

| Mode | Treatment |
|---|---|
| `SIMULATED` | Large solid amber badge with text and icon |
| `MIXED` | Large amber striped badge, "MIXED – includes simulated data" |
| `REAL` | Neutral dark badge with text and icon |
| `NO_DATA` | Outline badge |

Each module card also shows its own badge. Simulated charts carry a "Simulated data" caption so screenshots keep the label.

## Pages

| Page | Content |
|---|---|
| Overview | Summary card per module, active alerts, buzzer state, Verification Summary |
| Patient Risk | Risk indicator, prediction, confidence, model, top three factors, updated time |
| Environment | Eight metric cards with trends, buzzer card |
| Airflow | Peak flow, duration, volume cards; flow vs time chart; rating |
| Technique | Frame with overlays and toggles, result, measurements, errors, recommendations, camera disclaimer |
| Alerts & Notifications | Filterable table, detail panel |

## Reusable components

`AppSidebar`, `AppHeader`, `PatientSessionSelector`, `DataModeBadge`, `ConnectionIndicator`, `MetricCard`, `StatusBadge`, `SeverityBadge`, `TrendSparkline`, `TimeSeriesChart`, `FrameOverlay`, `BuzzerCard`, `AlertTable`, `ModuleState` (loading, empty, error).

## States

| State | Behaviour |
|---|---|
| Loading | Skeleton matching the final layout |
| Empty | Say what is missing, for example "No airflow measurement for this session" |
| Error | Plain message and Retry, limited to the affected module |
| Offline | Keep last data, show its time and an offline banner |
| Partial | Missing fields show "Unavailable", never 0 |
| Not configured | "Limit not configured" instead of OK |

## Design tokens

Define once and reuse: type scale, spacing on a 4 px base, one card radius, and semantic colours (ok, warning, critical, info, neutral, simulated). Exact colour values are chosen in M2.

## Responsive behaviour

| Width | Sidebar | Cards | Tables |
|---|---|---|---|
| Desktop | Fixed | 3–4 columns | Full |
| Tablet | Collapsed icons | 2 columns | Horizontal scroll |
| Mobile | Drawer | 1 column | Stacked rows |

On mobile the data mode badge stays visible.

## Accessibility

WCAG 2.1 AA contrast (proposed target, A-10), keyboard operation, visible focus, status shown by text or icon as well as colour, chart units and legends, text alternative for the latest chart values.
