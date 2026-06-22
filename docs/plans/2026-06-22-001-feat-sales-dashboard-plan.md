---
title: "feat: Build sales management dashboard from orders.csv"
date: 2026-06-22
origin: docs/brainstorms/2026-06-22-sales-dashboard-requirements.md
status: implemented
---

# feat: Build Sales Management Dashboard

**Origin:** `docs/brainstorms/2026-06-22-sales-dashboard-requirements.md`
**Output:** `sales_dashboard.html`

---

## Summary

Build a self-contained, single-page HTML dashboard from `data/orders.csv` that serves as a polished workshop demo of Claude Code's end-to-end capability. All data is pre-aggregated with Python at generation time and embedded as inline JSON. Charts are drawn with the Canvas 2D API — no external libraries, no build step, no backend required.

---

## Problem Frame

The workshop's B2 block produces a static Quarto analysis report. This task extends that deliverable into an interactive-looking management dashboard that demonstrates what a non-technical person can produce with Claude Code. The audience is workshop facilitators and participants; polish matters, daily operational use does not.

---

## Key Technical Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Tech stack | Self-contained HTML + vanilla Canvas 2D | No external dependencies; works offline; fits the workshop's "zero infrastructure" context; CSP-compatible with Claude Artifacts |
| Data pipeline | Python/pandas pre-aggregation → inline JSON | Keeps the HTML file small and fast; avoids runtime CSV parsing in the browser |
| Chart rendering | Canvas 2D API (hand-written) | No CDN required; full control over visual style; consistent with the distinctive design system |
| Deployment | Claude Artifact + local `.html` file | Covers both shareability (Artifact URL) and offline use (local file) |
| Design system | Custom palette (periwinkle ground, amber accent, monospaced KPI numbers) | Distinctive enough to serve as a credible demo; avoids generic Bootstrap / Tailwind appearance |

---

## Scope Boundaries

### In scope
- Five charts: monthly revenue bars, MoM growth diverging bars, category donut, stacked category-by-month, top-10 products horizontal bar
- Five KPI cards
- One-shot generation: data aggregated once, embedded statically

### Deferred to Follow-Up Work
- Interactive date-range or category filters
- Live data refresh
- Automated regeneration (Block B6 loop/schedule territory)

### Outside this product's identity
- Multi-page reporting app
- Backend API or database connection

---

## Implementation Units

### U1. Data aggregation script

**Goal:** Produce the five aggregated datasets needed by the dashboard charts from `data/orders.csv`.

**Requirements:** R1–R6

**Dependencies:** none

**Files:**
- `data/orders.csv` (read-only input)
- Script run inline (not saved as a standalone file — aggregation happens at dashboard generation time)

**Approach:** Use pandas to compute monthly revenue totals, MoM growth rates, category totals, category-by-month pivot, and top-10 products by revenue. Round all monetary values to 2 decimal places. Output as a single JSON object embedded in the HTML.

**Test scenarios:**
- Monthly labels cover exactly 12 periods (2024-07 through 2025-06)
- Revenue values sum to $822,037.04 ± $0.01
- MoM growth for January 2025 is -42.7%
- Category totals sum to total revenue
- Top-10 products list has exactly 10 entries, sorted descending

**Verification:** JSON embedded in dashboard matches independent pandas computation.

---

### U2. Dashboard HTML shell and design system

**Goal:** Establish the page structure, CSS custom properties, typography, and KPI card layout.

**Requirements:** R7, R8, R9

**Dependencies:** U1

**Files:**
- `sales_dashboard.html` (create)

**Approach:** Single HTML file. CSS custom properties define the palette (ground `#eceff8`, text `#0d1b2e`, accent `#e8900a`, danger `#c8321a`, surface `#ffffff`). KPI numbers use `'Courier New', monospace` at ~2.2rem — the distinctive design choice that makes numbers read like a warehouse readout. Labels use system-ui. Five-column KPI strip; two-column chart rows below.

**Test scenarios:**
- File opens in Chrome, Firefox, and Edge without errors
- KPI numbers render in monospace at readable size
- Page does not scroll horizontally at 1280px viewport width

**Verification:** Visual inspection in browser.

---

### U3. Monthly revenue and MoM growth charts

**Goal:** Render the two time-series charts using Canvas 2D API.

**Requirements:** R2, R3

**Dependencies:** U2

**Files:**
- `sales_dashboard.html` (modify — add `drawMonthly()` and `drawGrowth()` functions)

**Approach:**
- `drawMonthly()`: bar chart with gradient fills (amber gradient for peak, cobalt for above-average, steel for below); dashed average reference line; peak value label.
- `drawGrowth()`: diverging bars — jade (`#2dc88a`) for positive, vermilion (`#c8321a`) for negative; zero baseline; value labels on each bar.
- Both charts use DPR-aware canvas setup for sharp rendering on high-DPI screens.
- `ResizeObserver` / window resize listener redraws all charts on container width change.

**Test scenarios:**
- December 2024 bar is visually taller than all others
- January 2025 growth bar is the only red (negative) bar
- Average line sits between the July and December bars
- Charts redraw without distortion when browser window is resized

**Verification:** Visual inspection against known data values.

---

### U4. Category donut and stacked bar charts

**Goal:** Render the two category-breakdown charts.

**Requirements:** R4, R5

**Dependencies:** U2

**Files:**
- `sales_dashboard.html` (modify — add `drawDonut()` and `drawStacked()` functions)

**Approach:**
- `drawDonut()`: six segments with white separators; hollow center showing total revenue; auto-generated legend with percentage labels. Category colors drawn from goods semantics (Electronics = cobalt, Beauty = rose, Kitchen = amber, Office = plum, Sports = jade, Toys = tangerine).
- `drawStacked()`: 12 monthly stacked bars; same category color palette; y-axis gridlines; month labels.

**Test scenarios:**
- Donut segments sum to a full circle (no gap)
- Electronics segment is visually the largest (24.6% of total)
- December 2024 stacked bar is visually the tallest column
- Legend entries match segment colors exactly

**Verification:** Visual inspection; category legend matches chart segments.

---

### U5. Top products chart and deployment

**Goal:** Render the top-10 products horizontal bar chart; save and deploy the dashboard.

**Requirements:** R1, R6, R7, R8

**Dependencies:** U2, U3, U4

**Files:**
- `sales_dashboard.html` (modify — add `drawProducts()` function; finalize)

**Approach:**
- `drawProducts()`: horizontal bars rank-shaded from deep cobalt (rank 1) to pale cobalt (rank 10); product names truncated to 19 chars with ellipsis; revenue values in monospace to the right of each bar.
- Final file is self-contained: no `<link>` or `<script src>` referencing external URLs.
- Deploy as Claude Artifact via the `Artifact` tool.
- Copy to `sales_dashboard.html` in the workshop root.

**Test scenarios:**
- "Compact Mirror 042" is the top bar ($32,742)
- All 10 bars are visible without scrolling
- File size is under 150 KB
- File opens correctly when double-clicked from Windows Explorer (no server needed)
- Artifact URL is accessible from a browser

**Verification:** Open local file in browser; confirm Artifact URL loads.

---

## Risks and Dependencies

| Risk | Mitigation |
|------|-----------|
| Canvas DPR scaling causes blurry text on retina screens | Explicit `devicePixelRatio` scaling applied to every canvas setup call |
| Chart widths computed before layout settles | All draw functions called inside `requestAnimationFrame` after `DOMContentLoaded` |
| Python/pandas not available on participant machines | Aggregation runs at generation time (Claude Code session); participants receive the finished HTML |

---

## Sources and Research

- `data/orders.csv` — primary data source
- `monthly_sales_report.qmd` — existing analysis logic used as reference for revenue/growth calculations
- Canvas 2D API — standard browser API, no external docs required
