# UI/UX Specification

**Status after M3:** the shell, the design tokens, the shared components and the Overview are built. Each module page shows its data source and names the milestone that adds the full view.

## Direction

Professional healthcare monitoring, light theme by default, readable dense data, restrained colour, minimal animation. No decorative gradients, no heavy glassmorphism, nothing that looks like a generic template. A dark theme is not in scope.

## Layout

```text
┌──────────┬───────────────────────────────────────────────────────┐
│          │ Name                               Online  [  MODE  ] │
│ Sidebar  │ Patient ▾  Session ▾                      Last synced │
│          ├───────────────────────────────────────────────────────┤
│          │ Page title · time range · refresh                     │
│          │ Module content                                        │
└──────────┴───────────────────────────────────────────────────────┘
```

The header has two rows (provisional, P-16): what this is and how far to trust it, then whose data is shown. It stays visible while scrolling. On phones only the first row stays, with the data mode across the full width. The time range arrives with the charts (M5, M6).

**Sidebar:** Overview, Patient Risk, Environment, Airflow, Technique, Alerts & Notifications. Settings and System Health may come later.

## Data mode indicator

The most important element in the header.

| Mode | Treatment |
|---|---|
| `SIMULATED` | Large solid amber badge with text and icon |
| `MIXED` | Large amber striped badge, "MIXED – includes simulated data" |
| `REAL` | Neutral dark badge with text and icon |
| `NO_DATA` | Outline badge |

While the answer is still loading, a placeholder is shown. If it cannot be loaded, the text is "Data mode unknown". Amber is used for simulated data and nothing else, so it can never be confused with a warning.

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

| Component | Available |
|---|---|
| `AppSidebar`, `AppHeader`, `PatientSessionSelector`, `DataModeBadge`, `ConnectionIndicator`, `StatusBadge`, `ModuleState` | Built |
| `Card`, `Facts`, `Timestamp`, `PageHeader`, `ProvenanceCard`, `SessionBoundary` (loading, empty, error and offline states around content), `LoadFailure` (what is missing, and another attempt), `OutageBanner` | Built, added in M2 |
| `MetricCard`, `TrendSparkline`, `TimeSeriesChart`, `BuzzerCard` | M5 |
| `FrameOverlay` | M7 |
| `SeverityBadge`, `AlertTable` | M8 |

## States

| State | Behaviour |
|---|---|
| Loading | Skeleton matching the final layout |
| Empty | Say what is missing, for example "No airflow measurement for this session" |
| Error | Plain message and Retry, limited to the affected module |
| Offline | Keep last data, show its time and an offline banner |
| Partial | Missing fields show "Unavailable", never 0 |
| Not configured | "Limit not configured" instead of OK. The Overview says "Limits not configured" if no reading can be judged. |
| Device not known | "Unknown" and no green all-clear, for example during an outage |

Times of today are shown without a date, all others with it. This stays right when the page is open past midnight.

## Design tokens

Define once and reuse: type scale, spacing on a 4 px base, one card radius, and semantic colours (ok, warning, critical, info, neutral, simulated).

The values live in one place, `apps/web/app/globals.css` (provisional, P-16):

| Token | Choice |
|---|---|
| Primary | Petrol blue. Buttons, current page, links |
| Ok, warning, critical, info | Green, rust, red, blue. Each has a pale surface colour, and always comes with an icon or a word |
| Simulated | Amber. `MIXED` adds stripes |
| Font | Atkinson Hyperlegible Next. Made for legibility: 0 and O, or 1, l and I, cannot be confused |
| Radius | 10 px for cards and controls, 6 px for parts inside them |
| Motion | Only short feedback on press, menus and the drawer. No movement if the system asks for less |

Tailwind's own colours are switched off. A colour can therefore only be used by the name of its meaning.

Texts use sentence case.

## Responsive behaviour

| Width | Sidebar | Cards | Tables |
|---|---|---|---|
| Desktop, from 1024 px | Fixed, with labels | 2 columns, 4 from 1280 px (provisional, P-16) | Full |
| Tablet, from 768 px | Icons with tooltips | 2 columns | Horizontal scroll |
| Mobile | Drawer | 1 column | Stacked rows |

On mobile the data mode badge stays visible.

## Accessibility

WCAG 2.1 AA contrast (proposed target, A-10), keyboard operation, visible focus, status shown by text or icon as well as colour, chart units and legends, text alternative for the latest chart values.

Built so far: a link that skips to the content, one focus style everywhere that is never hidden under the header, names for all controls, and announcements for loading, errors and outages.
