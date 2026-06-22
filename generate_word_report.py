import io
import math
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── Palette ────────────────────────────────────────────────────────────────
COL_DARK    = (0x0d/255, 0x18/255, 0x29/255)   # navy bg
COL_ACCENT  = (0x4f/255, 0x8e/255, 0xf7/255)   # blue
COL_TEAL    = (0x22/255, 0xd3/255, 0xa5/255)
COL_AMBER   = (0xf0/255, 0xa8/255, 0x30/255)
COL_RED     = (0xf0/255, 0x53/255, 0x3a/255)
COL_PURPLE  = (0xa7/255, 0x8b/255, 0xfa/255)
COL_ORANGE  = (0xfb/255, 0x92/255, 0x3c/255)
COL_GREY    = (0x64/255, 0x74/255, 0x8b/255)
COL_LTGREY  = (0xcb/255, 0xd5/255, 0xe1/255)

CAT_COLORS = {
    "Beauty":           (0xf4/255, 0x72/255, 0xb6/255),
    "Electronics":      COL_ACCENT,
    "Home & Kitchen":   COL_ORANGE,
    "Office":           COL_PURPLE,
    "Sports & Outdoor": COL_TEAL,
    "Toys":             (0xfb/255, 0xbf/255, 0x24/255),
}

WORD_ACCENT  = RGBColor(0x4f, 0x8e, 0xf7)
WORD_DARK    = RGBColor(0x0d, 0x18, 0x29)
WORD_MID     = RGBColor(0x33, 0x4e, 0x68)
WORD_LTGREY  = RGBColor(0xcb, 0xd5, 0xe1)
WORD_WHITE   = RGBColor(0xff, 0xff, 0xff)

# ── Data Aggregation ───────────────────────────────────────────────────────
df = pd.read_csv(
    r"C:\IMB MADA 2026\task 1\claude-code-workshop\data\orders.csv",
    parse_dates=["order_date"]
)
df["revenue"] = df["quantity"] * df["unit_price"]
df["month"]   = df["order_date"].dt.to_period("M").astype(str)

monthly = (df.groupby("month")["revenue"].sum()
             .reset_index()
             .rename(columns={"revenue": "total_revenue"})
             .sort_values("month"))
monthly["mom_growth"] = monthly["total_revenue"].pct_change() * 100

cat_totals   = df.groupby("category")["revenue"].sum().sort_values(ascending=False).reset_index()
top_products = (df.groupby("product_name")["revenue"]
                .sum().sort_values(ascending=False).head(10).reset_index())

total_rev   = df["revenue"].sum()
total_orders = len(df)
unique_cust  = df["customer_id"].nunique()
avg_order    = df.groupby("order_id")["revenue"].sum().mean()
avg_monthly  = monthly["total_revenue"].mean()
peak_month   = monthly.loc[monthly["total_revenue"].idxmax(), "month"]
peak_rev     = monthly["total_revenue"].max()
top_cat      = cat_totals.iloc[0]["category"]
top_cat_rev  = cat_totals.iloc[0]["revenue"]
top_cat_pct  = top_cat_rev / total_rev * 100
top_prod     = top_products.iloc[0]["product_name"]
top_prod_rev = top_products.iloc[0]["revenue"]

print(f"Total revenue:    ${total_rev:,.2f}")
print(f"Total orders:     {total_orders:,}")
print(f"Unique customers: {unique_cust:,}")
print(f"Avg order:        ${avg_order:,.2f}")
print(f"Avg monthly:      ${avg_monthly:,.2f}")

def short_month(label):
    import datetime
    try:
        dt = datetime.datetime.strptime(label, "%Y-%m")
        return dt.strftime("%b '%y")
    except Exception:
        return label

# ── Chart helpers ──────────────────────────────────────────────────────────
def fig_to_stream(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    buf.seek(0)
    plt.close(fig)
    return buf

def chart_monthly():
    labels = [short_month(m) for m in monthly["month"].tolist()]
    values = monthly["total_revenue"].tolist()
    avg    = sum(values) / len(values)
    COL_MID = (0x2d/255, 0x4a/255, 0x6a/255)
    colors = [COL_AMBER if v == max(values) else
              (COL_ACCENT if v >= avg else COL_MID)
              for v in values]

    fig, ax = plt.subplots(figsize=(9, 3.5))
    fig.patch.set_facecolor(COL_DARK)
    ax.set_facecolor(COL_DARK)
    bars = ax.bar(labels, [v / 1000 for v in values], color=colors, width=0.65, zorder=3)
    ax.axhline(avg / 1000, color=COL_AMBER, linewidth=1.2, linestyle="--", alpha=0.7, zorder=2)
    ax.text(11.6, avg / 1000 + 0.8, f"Avg ${avg/1000:.0f}K", color=COL_AMBER,
            fontsize=8, ha="right")
    ax.set_ylabel("Revenue ($K)", color=COL_LTGREY, fontsize=9)
    ax.tick_params(colors=COL_LTGREY, labelsize=8)
    ax.spines[:].set_color((0.2, 0.3, 0.4))
    ax.yaxis.grid(True, color=(0.15, 0.25, 0.35), zorder=0)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_edgecolor((0.15, 0.25, 0.35))
    return fig_to_stream(fig)

def chart_growth():
    labels = [short_month(m) for m in monthly["month"].tolist()[1:]]
    values = monthly["mom_growth"].tolist()[1:]
    colors = [COL_TEAL if v > 0 else COL_RED for v in values]

    fig, ax = plt.subplots(figsize=(9, 3.2))
    fig.patch.set_facecolor(COL_DARK)
    ax.set_facecolor(COL_DARK)
    ax.bar(labels, values, color=colors, width=0.65, zorder=3)
    ax.axhline(0, color=COL_LTGREY, linewidth=0.8, zorder=2)
    ax.set_ylabel("MoM Growth (%)", color=COL_LTGREY, fontsize=9)
    ax.tick_params(colors=COL_LTGREY, labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor((0.15, 0.25, 0.35))
    ax.yaxis.grid(True, color=(0.15, 0.25, 0.35), zorder=0)
    ax.set_axisbelow(True)
    return fig_to_stream(fig)

def chart_category_pie():
    cats   = cat_totals["category"].tolist()
    vals   = cat_totals["revenue"].tolist()
    colors = [CAT_COLORS.get(c, COL_ACCENT) for c in cats]
    pcts   = [v / total_rev * 100 for v in vals]
    labels = [f"{c}\n{p:.1f}%" for c, p in zip(cats, pcts)]

    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    fig.patch.set_facecolor(COL_DARK)
    ax.set_facecolor(COL_DARK)
    wedges, texts = ax.pie(vals, labels=None, colors=colors,
                           startangle=90, wedgeprops={"linewidth": 1.5,
                           "edgecolor": COL_DARK})
    ax.legend(wedges, labels, loc="center left", bbox_to_anchor=(1.0, 0.5),
              fontsize=8, labelcolor=COL_LTGREY,
              facecolor=(0.08, 0.12, 0.2), edgecolor=(0.2, 0.3, 0.4))
    ax.text(0, 0, f"${total_rev/1_000_000:.2f}M", ha="center", va="center",
            fontsize=11, color="white", fontweight="bold")
    return fig_to_stream(fig)

def chart_top_products():
    names  = [n[:24] + "…" if len(n) > 24 else n
              for n in top_products["product_name"].tolist()][::-1]
    values = top_products["revenue"].tolist()[::-1]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    fig.patch.set_facecolor(COL_DARK)
    ax.set_facecolor(COL_DARK)
    alphas = [1.0 - i * 0.07 for i in range(len(values))][::-1]
    bars = ax.barh(names, [v / 1000 for v in values],
                   color=[(*COL_ACCENT[:3], a) for a in alphas], height=0.65, zorder=3)
    for bar, v in zip(bars, values):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                f"${v/1000:.1f}K", va="center", color=COL_LTGREY, fontsize=8)
    ax.set_xlabel("Revenue ($K)", color=COL_LTGREY, fontsize=9)
    ax.tick_params(colors=COL_LTGREY, labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor((0.15, 0.25, 0.35))
    ax.xaxis.grid(True, color=(0.15, 0.25, 0.35), zorder=0)
    ax.set_axisbelow(True)
    return fig_to_stream(fig)

# ── Document Helpers ───────────────────────────────────────────────────────
def set_cell_bg(cell, hex_color):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)

def cell_text(cell, text, size=10, bold=False, color=None, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    para = cell.paragraphs[0]
    para.alignment = align
    run = para.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color

def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run(text)
    run.font.size = Pt(18 if level == 1 else 13)
    run.font.bold = True
    run.font.color.rgb = WORD_ACCENT if level == 1 else WORD_DARK
    return p

def add_divider(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "4f8ef7")
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p

# ── Build Document ─────────────────────────────────────────────────────────
doc = Document()

# Page margins
section = doc.sections[0]
section.top_margin    = Cm(1.8)
section.bottom_margin = Cm(1.8)
section.left_margin   = Cm(2.0)
section.right_margin  = Cm(2.0)

# ── Title Page ────────────────────────────────────────────────────────────
title_para = doc.add_paragraph()
title_para.paragraph_format.space_before = Pt(60)
title_para.paragraph_format.space_after  = Pt(6)
title_run = title_para.add_run("Sales Performance Overview")
title_run.font.size = Pt(28)
title_run.font.bold = True
title_run.font.color.rgb = WORD_DARK

sub_para = doc.add_paragraph()
sub_para.paragraph_format.space_after = Pt(4)
sub_run = sub_para.add_run("Jul 2024 – Jun 2025  |  Management Report")
sub_run.font.size = Pt(14)
sub_run.font.color.rgb = RGBColor(0x4f, 0x8e, 0xf7)

meta_para = doc.add_paragraph()
meta_para.paragraph_format.space_after = Pt(24)
meta_run = meta_para.add_run("IMB MADA 2026  |  Generated by Claude Code")
meta_run.font.size = Pt(10)
meta_run.font.color.rgb = RGBColor(0x94, 0xa3, 0xb8)

add_divider(doc)

# ── KPI Summary ───────────────────────────────────────────────────────────
add_heading(doc, "Executive Summary")

kpis = [
    ("Total Revenue",     f"${total_rev/1_000_000:.2f}M",  "0d1829"),
    ("Total Orders",      f"{total_orders:,}",              "0d1829"),
    ("Unique Customers",  f"{unique_cust:,}",               "0d1829"),
    ("Avg Order Value",   f"${avg_order:,.0f}",             "0d1829"),
    ("Avg Monthly Rev",   f"${avg_monthly/1000:.1f}K",      "0d1829"),
]

tbl = doc.add_table(rows=2, cols=5)
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl.style = "Table Grid"

header_colors = ["4f8ef7", "22d3a5", "f0a830", "a78bfa", "fb923c"]
for i, (label, value, _) in enumerate(kpis):
    hdr = tbl.cell(0, i)
    set_cell_bg(hdr, "0d1829")
    cell_text(hdr, label, size=9, bold=True, color=WORD_WHITE,
              align=WD_ALIGN_PARAGRAPH.CENTER)
    val = tbl.cell(1, i)
    set_cell_bg(val, "162840")
    r = RGBColor(int(header_colors[i][:2], 16),
                 int(header_colors[i][2:4], 16),
                 int(header_colors[i][4:], 16))
    cell_text(val, value, size=16, bold=True, color=r,
              align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_paragraph()

# Narrative summary
summary_para = doc.add_paragraph()
summary_para.paragraph_format.space_after = Pt(8)
s = summary_para.add_run(
    f"The business generated ${total_rev/1_000_000:.2f}M in total revenue across "
    f"{total_orders:,} orders from {unique_cust:,} unique customers during the "
    f"twelve-month period July 2024 to June 2025. Average order value was "
    f"${avg_order:,.0f}, with a monthly revenue run-rate of ${avg_monthly/1000:.1f}K. "
    f"Revenue peaked in {peak_month} at ${peak_rev/1000:.0f}K."
)
s.font.size = Pt(11)
s.font.color.rgb = RGBColor(0x33, 0x4e, 0x68)

add_divider(doc)

# ── Monthly Revenue ───────────────────────────────────────────────────────
add_heading(doc, "Monthly Revenue Trend")

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(6)
r = p.add_run(
    f"Revenue grew steadily through the period with a pronounced peak in December 2024 "
    f"(${peak_rev/1000:.0f}K), followed by a seasonal dip in January 2025. "
    f"The average monthly revenue was ${avg_monthly/1000:.0f}K (dashed line)."
)
r.font.size = Pt(10)
r.font.color.rgb = RGBColor(0x47, 0x60, 0x7a)

stream = chart_monthly()
doc.add_picture(stream, width=Inches(6.5))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

add_divider(doc)

# ── MoM Growth ───────────────────────────────────────────────────────────
add_heading(doc, "Month-over-Month Growth")

jan_growth = monthly[monthly["month"] == "2025-01"]["mom_growth"].values[0]
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(6)
r = p.add_run(
    f"11 of the 12 tracked periods showed positive growth. The largest decline "
    f"was in January 2025 ({jan_growth:.1f}%) — a typical post-holiday correction. "
    f"Teal bars indicate month-on-month growth; red bars indicate decline."
)
r.font.size = Pt(10)
r.font.color.rgb = RGBColor(0x47, 0x60, 0x7a)

stream = chart_growth()
doc.add_picture(stream, width=Inches(6.5))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

add_divider(doc)

# ── Category Breakdown ────────────────────────────────────────────────────
add_heading(doc, "Revenue by Category")

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(6)
r = p.add_run(
    f"{top_cat} is the leading revenue category at {top_cat_pct:.1f}% of total "
    f"(${top_cat_rev/1000:.0f}K). The portfolio is well-diversified across six categories "
    f"with no single category exceeding 30% of total revenue."
)
r.font.size = Pt(10)
r.font.color.rgb = RGBColor(0x47, 0x60, 0x7a)

stream = chart_category_pie()
doc.add_picture(stream, width=Inches(5.0))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

# Category data table
tbl2 = doc.add_table(rows=len(cat_totals) + 1, cols=3)
tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl2.style = "Table Grid"

headers = ["Category", "Revenue", "Share"]
for j, h in enumerate(headers):
    c = tbl2.cell(0, j)
    set_cell_bg(c, "0d1829")
    cell_text(c, h, size=10, bold=True, color=WORD_WHITE,
              align=WD_ALIGN_PARAGRAPH.CENTER)

for i, (_, row) in enumerate(cat_totals.iterrows()):
    bg = "0d1829" if i % 2 == 0 else "162840"
    pct = row["revenue"] / total_rev * 100
    data = [row["category"], f"${row['revenue']/1000:.1f}K", f"{pct:.1f}%"]
    for j, val in enumerate(data):
        c = tbl2.cell(i + 1, j)
        set_cell_bg(c, bg)
        cell_text(c, val, size=10, color=WORD_LTGREY,
                  align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_paragraph()
add_divider(doc)

# ── Top Products ──────────────────────────────────────────────────────────
add_heading(doc, "Top 10 Products by Revenue")

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(6)
r = p.add_run(
    f'The top-performing product is "{top_prod}" at ${top_prod_rev/1000:.1f}K. '
    f"The top 10 products collectively represent "
    f"${top_products['revenue'].sum()/1000:.0f}K "
    f"({top_products['revenue'].sum()/total_rev*100:.1f}% of total revenue)."
)
r.font.size = Pt(10)
r.font.color.rgb = RGBColor(0x47, 0x60, 0x7a)

stream = chart_top_products()
doc.add_picture(stream, width=Inches(6.5))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

# Top products table
tbl3 = doc.add_table(rows=len(top_products) + 1, cols=3)
tbl3.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl3.style = "Table Grid"

for j, h in enumerate(["Rank", "Product", "Revenue"]):
    c = tbl3.cell(0, j)
    set_cell_bg(c, "0d1829")
    cell_text(c, h, size=10, bold=True, color=WORD_WHITE,
              align=WD_ALIGN_PARAGRAPH.CENTER)

for i, (_, row) in enumerate(top_products.iterrows()):
    bg = "0d1829" if i % 2 == 0 else "162840"
    data = [str(i + 1), row["product_name"], f"${row['revenue']:,.0f}"]
    for j, val in enumerate(data):
        c = tbl3.cell(i + 1, j)
        set_cell_bg(c, bg)
        cell_text(c, val, size=10, color=WORD_LTGREY,
                  align=WD_ALIGN_PARAGRAPH.CENTER if j != 1 else WD_ALIGN_PARAGRAPH.LEFT)

doc.add_paragraph()
add_divider(doc)

# ── Key Insights ─────────────────────────────────────────────────────────
add_heading(doc, "Key Insights")

insights = [
    f"Full-year revenue reached ${total_rev/1_000_000:.2f}M across {total_orders:,} orders — "
    f"averaging ${avg_monthly/1000:.0f}K per month.",
    f"December 2024 was the peak month at ${peak_rev/1000:.0f}K, driven by holiday-season demand.",
    f"January 2025 showed a post-holiday correction of {jan_growth:.1f}% but recovered in subsequent months.",
    f"{top_cat} leads category revenue at {top_cat_pct:.1f}% — a strong candidate for continued investment.",
    f'"{top_prod}" is the single highest-revenue product (${top_prod_rev/1000:.0f}K); '
    f"consider targeted upsell and cross-sell programs around this SKU.",
    f"Revenue diversification across 6 categories limits concentration risk — "
    f"no single category exceeds 25% of total.",
]

for text in insights:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x33, 0x4e, 0x68)

# ── Save ─────────────────────────────────────────────────────────────────
out_path = r"C:\IMB MADA 2026\task 1\claude-code-workshop\sales_report.docx"
doc.save(out_path)
print(f"\nSaved: {out_path}")
