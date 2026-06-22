import math
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE

# ── Palette ────────────────────────────────────────────────────────────────
BG        = RGBColor(0x06, 0x0d, 0x1a)
SURFACE   = RGBColor(0x0d, 0x18, 0x29)
SURFACE2  = RGBColor(0x16, 0x28, 0x40)
ACCENT    = RGBColor(0x4f, 0x8e, 0xf7)
TEAL      = RGBColor(0x22, 0xd3, 0xa5)
AMBER     = RGBColor(0xf0, 0xa8, 0x30)
RED       = RGBColor(0xf0, 0x53, 0x3a)
WHITE     = RGBColor(0xff, 0xff, 0xff)
GREY      = RGBColor(0xcb, 0xd5, 0xe1)
DIMGREY   = RGBColor(0x64, 0x74, 0x8b)
CAT_COLORS = {
    "Beauty":           RGBColor(0xf4, 0x72, 0xb6),
    "Electronics":      RGBColor(0x4f, 0x8e, 0xf7),
    "Home & Kitchen":   RGBColor(0xfb, 0x92, 0x3c),
    "Office":           RGBColor(0xa7, 0x8b, 0xfa),
    "Sports & Outdoor": RGBColor(0x22, 0xd3, 0xa5),
    "Toys":             RGBColor(0xfb, 0xbf, 0x24),
}

# ── Data Aggregation ───────────────────────────────────────────────────────
df = pd.read_csv(
    r"C:\IMB MADA 2026\task 1\claude-code-workshop\data\orders.csv",
    parse_dates=["order_date"]
)
df["revenue"] = df["quantity"] * df["unit_price"]
df["month"] = df["order_date"].dt.to_period("M").astype(str)

monthly = (df.groupby("month")["revenue"].sum()
             .reset_index()
             .rename(columns={"revenue": "total_revenue"})
             .sort_values("month"))
monthly["mom_growth"] = monthly["total_revenue"].pct_change() * 100

cat_totals = df.groupby("category")["revenue"].sum().sort_values(ascending=False).reset_index()
top_products = (df.groupby("product_name")["revenue"]
                .sum().sort_values(ascending=False).head(10).reset_index())

total_rev      = df["revenue"].sum()
total_orders   = len(df)
unique_cust    = df["customer_id"].nunique()
avg_order      = df.groupby("order_id")["revenue"].sum().mean()
avg_monthly    = monthly["total_revenue"].mean()
peak_month     = monthly.loc[monthly["total_revenue"].idxmax(), "month"]
peak_rev       = monthly["total_revenue"].max()
top_cat        = cat_totals.iloc[0]["category"]
top_cat_rev    = cat_totals.iloc[0]["revenue"]
top_cat_pct    = top_cat_rev / total_rev * 100
top_prod       = top_products.iloc[0]["product_name"]
top_prod_rev   = top_products.iloc[0]["revenue"]

# Verify totals
print(f"Total revenue:     ${total_rev:,.2f}")
print(f"Total orders:      {total_orders:,}")
print(f"Unique customers:  {unique_cust:,}")
print(f"Avg order value:   ${avg_order:,.2f}")
print(f"Avg monthly rev:   ${avg_monthly:,.2f}")
print(f"Peak month:        {peak_month} (${peak_rev:,.2f})")

# ── Helpers ────────────────────────────────────────────────────────────────
def inches(*args):
    return [Inches(a) for a in args]

def add_textbox(slide, text, x, y, w, h, size=14, bold=False,
                color=WHITE, align=PP_ALIGN.LEFT, wrap=True):
    txBox = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return txBox

def fill_shape(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color

def set_slide_bg(slide, prs, color):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def short_month(label):
    # "2024-07" → "Jul'24"
    try:
        import datetime
        dt = datetime.datetime.strptime(label, "%Y-%m")
        return dt.strftime("%b'%y")
    except Exception:
        return label

# ── Presentation Setup ─────────────────────────────────────────────────────
prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

blank_layout = prs.slide_layouts[6]  # completely blank

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 1 — Title
# ══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, prs, BG)

# Accent bar left edge
bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.15), Inches(7.5))
fill_shape(bar, ACCENT)

# Title text
add_textbox(slide, "Sales Performance Overview",
            0.4, 2.5, 12.0, 1.2, size=44, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
add_textbox(slide, "Jul 2024 – Jun 2025",
            0.4, 3.7, 10.0, 0.7, size=22, bold=False, color=ACCENT, align=PP_ALIGN.LEFT)
add_textbox(slide, "IMB MADA 2026  |  Management Report",
            0.4, 4.5, 10.0, 0.5, size=16, bold=False, color=DIMGREY, align=PP_ALIGN.LEFT)

# Bottom accent line
line = slide.shapes.add_shape(1, Inches(0.4), Inches(6.8), Inches(8.0), Inches(0.03))
fill_shape(line, ACCENT)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 2 — Executive KPIs
# ══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, prs, BG)

add_textbox(slide, "Executive Summary", 0.4, 0.2, 12.0, 0.7, size=26, bold=True, color=WHITE)
line = slide.shapes.add_shape(1, Inches(0.4), Inches(0.85), Inches(12.4), Inches(0.03))
fill_shape(line, ACCENT)

kpis = [
    ("Total Revenue",     f"${total_rev/1_000_000:.2f}M",  ACCENT),
    ("Total Orders",      f"{total_orders:,}",              TEAL),
    ("Unique Customers",  f"{unique_cust:,}",               AMBER),
    ("Avg Order Value",   f"${avg_order:,.0f}",             RGBColor(0xa7, 0x8b, 0xfa)),
    ("Avg Monthly Rev",   f"${avg_monthly/1000:.1f}K",      RGBColor(0xfb, 0x92, 0x3c)),
]

cols = 5
card_w = 2.4
card_h = 2.8
start_x = 0.35
start_y = 1.1

for i, (label, value, color) in enumerate(kpis):
    x = start_x + i * (card_w + 0.1)
    y = start_y
    # card background
    card = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(card_w), Inches(card_h))
    fill_shape(card, SURFACE)
    card.line.color.rgb = color
    card.line.width = Pt(1.5)
    # value
    add_textbox(slide, value, x + 0.15, y + 0.35, card_w - 0.3, 1.1,
                size=32, bold=True, color=color, align=PP_ALIGN.CENTER)
    # label
    add_textbox(slide, label, x + 0.15, y + 1.5, card_w - 0.3, 0.8,
                size=13, bold=False, color=GREY, align=PP_ALIGN.CENTER)
    # color accent bottom bar
    accent_bar = slide.shapes.add_shape(1, Inches(x + 0.15), Inches(y + card_h - 0.12),
                                         Inches(card_w - 0.3), Inches(0.06))
    fill_shape(accent_bar, color)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 3 — Monthly Revenue
# ══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, prs, BG)

add_textbox(slide, "Monthly Revenue Trend", 0.4, 0.2, 12.0, 0.7, size=26, bold=True, color=WHITE)
add_textbox(slide, "Jul 2024 – Jun 2025", 0.4, 0.85, 6.0, 0.5, size=14, color=DIMGREY)

cd = ChartData()
cd.categories = [short_month(m) for m in monthly["month"].tolist()]
cd.add_series("Revenue ($)", [round(v, 2) for v in monthly["total_revenue"].tolist()])

chart = slide.shapes.add_chart(
    XL_CHART_TYPE.COLUMN_CLUSTERED,
    Inches(0.4), Inches(1.4), Inches(12.4), Inches(5.7), cd
).chart

chart.has_legend = False
chart.has_title = False
plot = chart.plots[0]
plot.gap_width = 60

ser = chart.series[0]
ser.format.fill.solid()
ser.format.fill.fore_color.rgb = ACCENT

# Style axes
va = chart.value_axis
va.tick_labels.font.color.rgb = GREY
va.tick_labels.font.size = Pt(10)
va.major_gridlines.format.line.color.rgb = SURFACE2

ca = chart.category_axis
ca.tick_labels.font.color.rgb = GREY
ca.tick_labels.font.size = Pt(10)

# Avg line annotation
avg_val = monthly["total_revenue"].mean()
add_textbox(slide, f"Avg: ${avg_val/1000:.0f}K/mo", 10.5, 1.4, 2.3, 0.5,
            size=12, color=AMBER, align=PP_ALIGN.RIGHT)
add_textbox(slide, f"Peak: {peak_month}  ${peak_rev/1000:.0f}K", 0.4, 1.4, 4.0, 0.5,
            size=12, color=TEAL, align=PP_ALIGN.LEFT)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 4 — Month-over-Month Growth
# ══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, prs, BG)

add_textbox(slide, "Month-over-Month Growth (%)", 0.4, 0.2, 12.0, 0.7, size=26, bold=True, color=WHITE)
add_textbox(slide, "Positive = growth vs. prior month", 0.4, 0.85, 8.0, 0.5, size=14, color=DIMGREY)

growth_labels = monthly["month"].tolist()[1:]  # skip first (no prior month)
growth_vals   = [round(v, 1) for v in monthly["mom_growth"].tolist()[1:]]

pos_vals = [v if v > 0 else 0 for v in growth_vals]
neg_vals = [v if v < 0 else 0 for v in growth_vals]

cd = ChartData()
cd.categories = [short_month(m) for m in growth_labels]
cd.add_series("Growth (%)", growth_vals)

chart = slide.shapes.add_chart(
    XL_CHART_TYPE.COLUMN_CLUSTERED,
    Inches(0.4), Inches(1.4), Inches(12.4), Inches(5.7), cd
).chart

chart.has_legend = False
chart.has_title = False

ser = chart.series[0]
ser.format.fill.solid()
ser.format.fill.fore_color.rgb = TEAL  # default; negative bars will be same color due to API limits

va = chart.value_axis
va.tick_labels.font.color.rgb = GREY
va.tick_labels.font.size = Pt(10)
va.major_gridlines.format.line.color.rgb = SURFACE2
va.crosses = 4  # XL_AXIS_CROSSES.MINIMUM

ca = chart.category_axis
ca.tick_labels.font.color.rgb = GREY
ca.tick_labels.font.size = Pt(10)

# Add data labels
chart.plots[0].has_data_labels = True
dl = chart.plots[0].data_labels
dl.font.size = Pt(9)
dl.font.color.rgb = WHITE
dl.number_format = '+0.0%;-0.0%;0%'

# Annotation for worst month
worst_idx = growth_vals.index(min(growth_vals))
worst_label = short_month(growth_labels[worst_idx])
add_textbox(slide, f"Largest drop: {worst_label} ({min(growth_vals):.1f}%)",
            0.4, 1.4, 6.0, 0.5, size=12, color=RED)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 5 — Revenue by Category
# ══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, prs, BG)

add_textbox(slide, "Revenue by Category", 0.4, 0.2, 12.0, 0.7, size=26, bold=True, color=WHITE)

cd = ChartData()
cd.categories = cat_totals["category"].tolist()
cd.add_series("Revenue", [round(v, 2) for v in cat_totals["revenue"].tolist()])

chart = slide.shapes.add_chart(
    XL_CHART_TYPE.PIE,
    Inches(0.4), Inches(1.0), Inches(6.5), Inches(6.0), cd
).chart

chart.has_legend = True
chart.has_title = False
chart.plots[0].has_data_labels = True
dl = chart.plots[0].data_labels
dl.number_format = '0.0%'
dl.font.size = Pt(11)
dl.font.color.rgb = WHITE

# Color each slice
for i, (_, row) in enumerate(cat_totals.iterrows()):
    cat = row["category"]
    pt = chart.series[0].points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = CAT_COLORS.get(cat, ACCENT)

# Legend style
chart.legend.font.size = Pt(11)
chart.legend.font.color.rgb = GREY

# Category breakdown table on right
add_textbox(slide, "Category Breakdown", 7.3, 1.0, 5.6, 0.5, size=15, bold=True, color=WHITE)
for i, (_, row) in enumerate(cat_totals.iterrows()):
    cat = row["category"]
    pct = row["revenue"] / total_rev * 100
    color = CAT_COLORS.get(cat, ACCENT)
    # color dot
    dot = slide.shapes.add_shape(1, Inches(7.3), Inches(1.65 + i * 0.72),
                                  Inches(0.18), Inches(0.18))
    fill_shape(dot, color)
    add_textbox(slide, f"{cat}", 7.6, 1.58 + i * 0.72, 3.0, 0.4, size=13, color=GREY)
    add_textbox(slide, f"${row['revenue']/1000:.0f}K  ({pct:.1f}%)",
                10.5, 1.58 + i * 0.72, 2.4, 0.4, size=13, color=color, align=PP_ALIGN.RIGHT)

# Total in center of pie area
add_textbox(slide, f"Total\n${total_rev/1_000_000:.2f}M",
            2.2, 3.3, 2.5, 1.0, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 6 — Top 10 Products
# ══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, prs, BG)

add_textbox(slide, "Top 10 Products by Revenue", 0.4, 0.2, 12.0, 0.7, size=26, bold=True, color=WHITE)

# Truncate product names
prod_names = [n[:22] + "…" if len(n) > 22 else n for n in top_products["product_name"].tolist()]
prod_revs  = [round(v, 2) for v in top_products["revenue"].tolist()]

cd = ChartData()
cd.categories = prod_names
cd.add_series("Revenue ($)", prod_revs)

chart = slide.shapes.add_chart(
    XL_CHART_TYPE.BAR_CLUSTERED,
    Inches(0.4), Inches(1.0), Inches(12.4), Inches(6.1), cd
).chart

chart.has_legend = False
chart.has_title = False

ser = chart.series[0]
ser.format.fill.solid()
ser.format.fill.fore_color.rgb = ACCENT

chart.plots[0].has_data_labels = True
dl = chart.plots[0].data_labels
dl.number_format = '"$"#,##0'
dl.font.size = Pt(10)
dl.font.color.rgb = WHITE

va = chart.value_axis
va.tick_labels.font.color.rgb = GREY
va.tick_labels.font.size = Pt(10)
va.major_gridlines.format.line.color.rgb = SURFACE2

ca = chart.category_axis
ca.tick_labels.font.color.rgb = GREY
ca.tick_labels.font.size = Pt(10)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 7 — Key Takeaways
# ══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, prs, BG)

add_textbox(slide, "Key Takeaways", 0.4, 0.2, 12.0, 0.7, size=26, bold=True, color=WHITE)
line = slide.shapes.add_shape(1, Inches(0.4), Inches(0.85), Inches(12.4), Inches(0.03))
fill_shape(line, ACCENT)

takeaways = [
    (ACCENT,  "Strong full-year performance",
               f"Total revenue reached ${total_rev/1_000_000:.2f}M across {total_orders:,} orders from {unique_cust:,} unique customers."),
    (AMBER,   f"Peak month: {peak_month}",
               f"Highest monthly revenue at ${peak_rev/1000:.0f}K — likely driven by holiday season demand."),
    (RED,     "January dip to watch",
               f"Sharpest month-over-month decline in January 2025 ({monthly[monthly['month']=='2025-01']['mom_growth'].values[0]:.1f}%) — typical post-holiday correction."),
    (CAT_COLORS[top_cat], f"{top_cat} leads by revenue share",
               f"Accounts for {top_cat_pct:.1f}% of total revenue (${top_cat_rev/1000:.0f}K), ahead of all other categories."),
    (TEAL,    f"Top product: {top_prod[:28]}",
               f"Generated ${top_prod_rev/1000:.0f}K — single-product focus opportunity for upsell programs."),
]

for i, (color, headline, detail) in enumerate(takeaways):
    y = 1.1 + i * 1.1
    # bullet dot
    dot = slide.shapes.add_shape(1, Inches(0.4), Inches(y + 0.12),
                                  Inches(0.12), Inches(0.12))
    fill_shape(dot, color)
    add_textbox(slide, headline, 0.65, y, 12.0, 0.4, size=15, bold=True, color=color)
    add_textbox(slide, detail, 0.65, y + 0.38, 12.0, 0.55, size=13, color=GREY)

# ── Save ───────────────────────────────────────────────────────────────────
out_path = r"C:\IMB MADA 2026\task 1\claude-code-workshop\sales_presentation.pptx"
prs.save(out_path)
print(f"\nSaved: {out_path}")
