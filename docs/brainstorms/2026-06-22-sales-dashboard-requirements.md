# Sales Management Dashboard — Requirements

**Date:** 2026-06-22
**Status:** Resolved

---

## Problem Frame

Participants in the IMB MADA 2026 Claude Code Workshop have produced a monthly sales analysis from `data/orders.csv` (Block B2). The deliverable for this task is a polished, self-contained management dashboard that demonstrates what a non-technical person can build with Claude Code in a single session — including data analysis, code generation, visual output, and deployment as a shareable artifact.

---

## Actors

- **A1 — Workshop facilitator:** Uses the dashboard as a live demo of Claude Code's end-to-end capability (CSV → working web artifact).
- **A2 — Workshop participant:** Sees the dashboard as evidence of what they themselves could produce by end of day.

---

## Success Criteria

1. The dashboard renders correctly in any modern browser with no server, no build step, and no internet connection required.
2. All five visualizations draw from the real `data/orders.csv` data — no placeholder values.
3. The dashboard is deployed as a shareable Claude Artifact and saved as a local HTML file in the workshop directory.
4. The visual design is polished enough to serve as a credible demo — not a generic template.
5. The full workflow (brainstorm → plan → implement → deploy) can be demonstrated as a workshop exercise.

---

## Key Flows

- **F1 — Data to dashboard in one session:** Facilitator opens `data/orders.csv`, invokes Claude Code, and receives a deployed dashboard artifact without writing any code manually.
- **F2 — Artifact sharing:** The dashboard is published as a Claude Artifact URL that can be opened by anyone with the link.

---

## Requirements

| ID | Requirement |
|----|-------------|
| R1 | Dashboard displays KPI cards: total revenue, total orders, unique customers, avg order value, avg monthly revenue. |
| R2 | Monthly revenue bar chart with peak highlighting and average reference line. |
| R3 | Month-over-month growth chart with positive/negative diverging bars. |
| R4 | Category revenue donut chart with legend and center total. |
| R5 | Stacked category-by-month bar chart showing seasonal category shifts. |
| R6 | Top 10 products by revenue horizontal bar chart. |
| R7 | Dashboard is fully self-contained (no external CDN, no backend). |
| R8 | Dashboard is responsive and readable on laptop screens. |
| R9 | Visual design is distinctive — not a generic Bootstrap template. |

---

## Scope Boundaries

### In scope
- Single-page static HTML dashboard
- All data pre-aggregated at build time from `data/orders.csv`
- Deployment as Claude Artifact + local file

### Deferred for later
- Interactive filtering (date range picker, category toggle)
- Live data refresh from a database or API
- User authentication

### Outside this product's identity
- A multi-page reporting application
- A scheduled reporting pipeline (that is Block B6's domain)

---

## Data Source

`data/orders.csv` — 4,644 orders, July 2024 – June 2025.

Columns: `order_id`, `order_date`, `customer_id`, `product_id`, `product_name`, `category`, `quantity`, `unit_price`.

Derived field: `revenue = quantity × unit_price`.

---

## Assumptions

- Python 3 with pandas is available for data pre-aggregation at build time.
- The dashboard does not need to update when new orders are added — it is a point-in-time snapshot.
- "Deployment" means a Claude Artifact URL plus a local `.html` file; no cloud hosting infrastructure is required.
