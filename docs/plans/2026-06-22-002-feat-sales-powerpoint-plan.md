---
title: "feat: Generate management PowerPoint presentation from orders.csv"
date: 2026-06-22
origin: docs/brainstorms/2026-06-22-sales-dashboard-requirements.md
status: draft
---

# feat: Generate Management PowerPoint Presentation

**Output:** `sales_presentation.pptx`

---

## Summary

Generate a polished `.pptx` management presentation from `data/orders.csv` using Python and `python-pptx`. The script aggregates sales data with pandas (same logic as the dashboard) and builds a 7-slide deck covering KPIs, monthly revenue trends, MoM growth, category breakdown, and top products. Output is a native Office file that can be opened in PowerPoint, Google Slides, or LibreOffice.

---

## Problem Frame

The workshop already produced a web dashboard and a Quarto report. A `.pptx` deliverable demonstrates a different output surface — one that management audiences are most familiar with — and extends the "CSV → polished artifact" narrative to a third format in the same session.

---

## Key Technical Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Output format | `.pptx` via `python-pptx` | Native PowerPoint file; opens everywhere; no web server needed |
| Data pipeline | pandas aggregation inline in script | Same pattern as dashboard; no separate pipeline file |
| Charts | `python-pptx` `ChartData` (bar, pie) | Built-in pptx charts render natively in PowerPoint; no image embedding needed |
| Design | Dark navy theme (`#0d1829` background, `#4f8ef7` accent) | Matches workshop dashboard palette; cohesive demo set |
| Slide count | 7 slides | Covers all KPI and chart content without padding |

---

## Scope Boundaries

### In scope
- 7-slide deck: title, KPIs, monthly revenue, MoM growth, category pie, top products, key takeaways
- All data from `data/orders.csv` — no placeholder values
- Corporate dark theme with accent colors from the dashboard palette
- Single Python script that produces the file end-to-end

### Deferred to follow-up
- Slide master / `.potx` template file
- Animated transitions
- Speaker notes
- Automated regeneration on data update

### Outside this deliverable's identity
- Interactive filtering (that is the dashboard's domain)
- PDF export (can be done from PowerPoint directly)

---

## Implementation Units

### U1. Data aggregation

**Goal:** Compute the five datasets needed by the presentation slides from `data/orders.csv`.

**Requirements:** All five KPIs and four chart datasets must match the dashboard values exactly.

**Dependencies:** none

**Files:**
- `data/orders.csv` (read-only input)
- `generate_presentation.py` (create — aggregation lives inside this script)

**Approach:** Inline pandas aggregation identical to the dashboard's `agg_data.py` pattern: monthly revenue + MoM growth, category totals, category-by-month pivot, top-10 products. Compute KPI scalars (total revenue, order count, unique customers, average order value, average monthly revenue).

**Test scenarios:**
- Monthly labels span exactly 12 periods (2024-07 to 2025-06)
- Revenue sum equals $822,037.04 ± $0.01
- MoM growth for 2024-08 is positive; for 2025-01 is negative (≈ −42.7%)
- Category totals sum to total revenue
- Top-10 products list has exactly 10 entries, sorted descending

**Verification:** Print computed totals to stdout before generating slides; compare against dashboard KPI cards.

---

### U2. Slide generation

**Goal:** Build all 7 slides with charts, KPI callouts, and corporate dark theme using `python-pptx`.

**Requirements:** All slides must render without errors in PowerPoint and Google Slides; charts must use real aggregated data.

**Dependencies:** U1

**Files:**
- `generate_presentation.py` (create)

**Approach:**

*Slide layout:*
1. **Title slide** — presentation title, subtitle "IMB MADA 2026 | Sales Performance Jul 2024–Jun 2025", date
2. **Executive KPIs** — five KPI tiles (total revenue, orders, customers, avg order value, avg monthly revenue) arranged in a 2×3 grid; large monospace numbers, colored accent boxes
3. **Monthly Revenue** — `BarChart` (12 bars, Jul 2024–Jun 2025); highlight December bar in amber; add average reference annotation in a text box
4. **Month-over-Month Growth** — `BarChart` with two series (positive values in teal `#22d3a5`, negative in red `#f0533a`); zero baseline; value labels on each bar
5. **Revenue by Category** — `PieChart` with six segments; legend with percentages; center annotation for total (via overlaid text box)
6. **Top 10 Products** — `BarChart` (horizontal orientation); product names as category axis labels; revenue values on bars
7. **Key Takeaways** — 4–5 bullet-point insights derived from the data (peak month, top category, top product, YoY-equivalent growth, etc.)

*Theme:*
- Slide background: `#0d1829` (dark navy)
- Title font: Calibri Bold, white, 36pt
- Body font: Calibri, light grey `#cbd5e1`, 18pt
- Accent color: `#4f8ef7` (blue) for chart fills, callout borders
- Category palette: Beauty `#f472b6`, Electronics `#4f8ef7`, Home & Kitchen `#fb923c`, Office `#a78bfa`, Sports `#22d3a5`, Toys `#fbbf24`

*python-pptx specifics:*
- Set slide dimensions to widescreen (13.33 × 7.5 inches) via `prs.slide_width/height`
- Use `RGB` for all colors; `Pt` for font sizes; `Inches` for positioning
- `ChartData` for bar and pie charts; `XL_CHART_TYPE.BAR_CLUSTERED` / `BAR_CLUSTERED` (horizontal) / `PIE`
- Dark chart background via `plot.series[n].format.fill.solid()` + `fore_color`
- Suppress chart border and legend border

**Test scenarios:**
- Script runs to completion with exit code 0 and no Python exceptions
- Output file `sales_presentation.pptx` is created in the workshop root
- File size is between 50 KB and 5 MB (sanity check — not empty, not bloated)
- Opening in PowerPoint or LibreOffice shows 7 slides in correct order
- Slide 2 KPI numbers match the dashboard's KPI cards
- Slide 3 bar chart has 12 bars; December bar is visually tallest
- Slide 6 has exactly 10 bars
- No slides show placeholder text (no "Click to add title" remnants)

**Verification:** Open `sales_presentation.pptx` in the OS default application and visually inspect each slide.

---

### U3. Execution and output

**Goal:** Run the script, produce `sales_presentation.pptx`, and open it for inspection.

**Requirements:** Deliverable file exists in the workshop root; can be shared or opened without modification.

**Dependencies:** U1, U2

**Files:**
- `sales_presentation.pptx` (generated output)

**Approach:**
- Check `python-pptx` is installed (`py -m pip show python-pptx`); install if missing (`py -m pip install python-pptx`)
- Run `py generate_presentation.py` from the workshop root
- Open the resulting file with the OS default application (`Start-Process`)

**Test scenarios:**
- `py -c "import pptx"` exits 0 before running the script
- Script completes in under 30 seconds
- `sales_presentation.pptx` exists and is non-zero bytes after run

**Verification:** File opens; all 7 slides visible; charts populated with real data.

---

## Risks and Dependencies

| Risk | Mitigation |
|------|-----------|
| `python-pptx` not installed | U3 installs it before running the script |
| Dark background makes chart text unreadable | Explicitly set all axis label and data label colors to white/light grey in the script |
| Horizontal bar chart label truncation | Truncate product names to 22 chars with ellipsis before passing to ChartData |
| `python-pptx` pie chart center text not natively supported | Overlay a transparent text box centered on the donut area |

---

## Sources and Research

- `data/orders.csv` — primary data source
- `docs/brainstorms/2026-06-22-sales-dashboard-requirements.md` — KPI definitions and category color palette
- `python-pptx` documentation — chart types, color API, slide sizing
