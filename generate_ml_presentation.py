import os, io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))

# ── Palette ────────────────────────────────────────────────────────────────
BG     = RGBColor(0x06, 0x0d, 0x1a)
SURF   = RGBColor(0x0d, 0x18, 0x29)
SURF2  = RGBColor(0x16, 0x28, 0x40)
ACCENT = RGBColor(0x4f, 0x8e, 0xf7)
TEAL   = RGBColor(0x22, 0xd3, 0xa5)
AMBER  = RGBColor(0xf0, 0xa8, 0x30)
RED    = RGBColor(0xf0, 0x53, 0x3a)
PURP   = RGBColor(0xa7, 0x8b, 0xfa)
WHITE  = RGBColor(0xff, 0xff, 0xff)
GREY   = RGBColor(0xcb, 0xd5, 0xe1)
DIM    = RGBColor(0x47, 0x60, 0x7a)

# Matplotlib colours
mBG    = "#060d1a"; mSURF = "#0d1829"; mSURF2 = "#162840"
mBLUE  = "#4f8ef7"; mTEAL = "#22d3a5"; mAMBER = "#f0a830"
mRED   = "#f0533a"; mPURP = "#a78bfa"; mGREY  = "#cbd5e1"; mDIM = "#475569"

# ── Data ───────────────────────────────────────────────────────────────────
MONTHS   = ["Jul'24","Aug'24","Sep'24","Oct'24","Nov'24","Dec'24",
            "Jan'25","Feb'25","Mar'25","Apr'25","May'25","Jun'25"]
REVENUE  = [44576.74,49082.12,54801.47,69105.66,83957.86,97138.60,
            55698.25,59410.83,74369.75,74904.37,78555.52,80435.87]
FORECAST = 76894.45
FCAST_LO = 58136.40
FCAST_HI = 95652.49

LR_MAE=27.70;  LR_RMSE=39.40;  LR_R2=0.9068
RF_MAE=0.25;   RF_RMSE=0.90;   RF_R2=1.0000

FEAT_NAMES = ["unit_price","quantity","category_enc","product_enc","day_of_week","month","quarter","year"]
FEAT_IMP   = [0.5874, 0.4124, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001]

# ── Helpers ────────────────────────────────────────────────────────────────
def fig_to_stream(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    buf.seek(0); plt.close(fig); return buf

def dark_ax(ax):
    ax.set_facecolor(mSURF)
    ax.tick_params(colors=mGREY, labelsize=8)
    for sp in ax.spines.values(): sp.set_edgecolor(mSURF2)

def add_text(slide, text, x, y, w, h, size=12, bold=False, color=WHITE, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return tb

def fill_shape(shape, color):
    shape.fill.solid(); shape.fill.fore_color.rgb = color

def set_slide_bg(slide, color):
    bg = slide.background; fill = bg.fill; fill.solid(); fill.fore_color.rgb = color

# ── Charts ─────────────────────────────────────────────────────────────────
def chart_monthly_forecast():
    fig, ax = plt.subplots(figsize=(9, 3.8))
    fig.patch.set_facecolor(mBG); dark_ax(ax)
    xs = list(range(len(MONTHS)))
    avg = sum(REVENUE) / len(REVENUE)
    colors = [mAMBER if v == max(REVENUE) else (mBLUE if v >= avg else "#2d4a6a") for v in REVENUE]
    ax.bar(xs, [v/1000 for v in REVENUE], color=colors, width=0.65, zorder=3)
    # Forecast bar
    ax.bar([len(MONTHS)], [FORECAST/1000], color=mTEAL, width=0.65, alpha=0.8, zorder=3,
           linestyle="--", edgecolor=mTEAL, linewidth=1.5)
    ax.errorbar([len(MONTHS)], [FORECAST/1000],
                yerr=[[(FORECAST-FCAST_LO)/1000], [(FCAST_HI-FORECAST)/1000]],
                fmt="none", color=mTEAL, linewidth=1.8, capsize=5)
    ax.axhline(avg/1000, color=mAMBER, linewidth=1.2, linestyle="--", alpha=0.7)
    ax.text(11.6, avg/1000+0.5, f"avg ${avg/1000:.0f}K", color=mAMBER, fontsize=8, ha="right")
    ax.set_xticks(list(range(len(MONTHS)+1)))
    ax.set_xticklabels(MONTHS + ["Jul'25▶"], rotation=35, ha="right", fontsize=8)
    for c in [mTEAL]: pass
    ax.set_ylabel("Revenue ($K)", color=mGREY, fontsize=9)
    ax.yaxis.grid(True, color=mSURF2, zorder=0); ax.set_axisbelow(True)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=mTEAL, label="Jul'25 Forecast"),
                        Patch(color=mBLUE, label="Actual")],
              fontsize=8, labelcolor=mGREY, facecolor=mSURF, edgecolor=mSURF2, loc="upper left")
    return fig_to_stream(fig)

def chart_model_compare():
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.2))
    fig.patch.set_facecolor(mBG)
    metrics = [("R²", [LR_R2, RF_R2]), ("MAE ($)", [LR_MAE, RF_MAE]), ("RMSE ($)", [LR_RMSE, RF_RMSE])]
    for ax, (name, vals) in zip(axes, metrics):
        dark_ax(ax)
        bars = ax.bar(["LR", "RF"], vals, color=[mBLUE, mTEAL], width=0.5, zorder=3)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()+0.01*max(vals),
                    f"{v:.2f}", ha="center", fontsize=9, color=mGREY)
        ax.set_title(name, color="white", fontsize=10); ax.set_facecolor(mSURF)
        ax.yaxis.grid(True, color=mSURF2, zorder=0)
    plt.tight_layout()
    return fig_to_stream(fig)

def chart_feat_imp():
    names = FEAT_NAMES[::-1]; vals = FEAT_IMP[::-1]
    fig, ax = plt.subplots(figsize=(8, 4))
    fig.patch.set_facecolor(mBG); dark_ax(ax)
    colors = [mBLUE if v > 0.01 else "#2d4a6a" for v in vals]
    bars = ax.barh(names, vals, color=colors, height=0.65, zorder=3)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_width()+0.005, bar.get_y()+bar.get_height()/2,
                f"{v:.4f}", va="center", color=mGREY, fontsize=9)
    ax.set_xlabel("Importance", color=mGREY, fontsize=9)
    ax.xaxis.grid(True, color=mSURF2, zorder=0); ax.set_axisbelow(True)
    return fig_to_stream(fig)

def chart_forecast_range():
    labels = ["Linear\nTrend","Quadratic\nTrend","Avg MoM","Ensemble","Jun'25\nActual"]
    vals   = [84677, 71422, 80057, 76894, 80436]
    colors = [mBLUE, mPURP, mAMBER, mTEAL, mDIM]

    fig, ax = plt.subplots(figsize=(7, 3.5))
    fig.patch.set_facecolor(mBG); dark_ax(ax)
    bars = ax.bar(labels, [v/1000 for v in vals], color=colors, width=0.55, zorder=3)
    # confidence on ensemble
    ax.errorbar([3], [76.894], yerr=[[(76.894-58.136)], [(95.652-76.894)]],
                fmt="none", color=mTEAL, linewidth=2, capsize=6)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3,
                f"${v/1000:.1f}K", ha="center", fontsize=9, color=mGREY)
    ax.set_ylabel("Revenue ($K)", color=mGREY, fontsize=9)
    ax.yaxis.grid(True, color=mSURF2, zorder=0); ax.set_axisbelow(True)
    return fig_to_stream(fig)

# ── Build Presentation ─────────────────────────────────────────────────────
prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

def accent_bar(slide, color=ACCENT):
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.12), Inches(7.5))
    fill_shape(bar, color)

def slide_title(slide, text, sub=None):
    add_text(slide, text, 0.25, 0.18, 12.8, 0.7, size=22, bold=True, color=WHITE)
    line = slide.shapes.add_shape(1, Inches(0.25), Inches(0.83), Inches(12.8), Inches(0.025))
    fill_shape(line, ACCENT)
    if sub:
        add_text(slide, sub, 0.25, 0.85, 12.8, 0.45, size=11, color=DIM)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 1 — Title
# ══════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank); set_slide_bg(sl, BG); accent_bar(sl)
add_text(sl, "ML Sales Prediction", 0.3, 2.2, 12.5, 1.0, size=40, bold=True, color=WHITE)
add_text(sl, "& July 2025 Revenue Forecast",     0.3, 3.1, 12.5, 0.8, size=28, color=ACCENT)
add_text(sl, "IMB MADA 2026  |  Claude Code Workshop  |  Jun 2026",
         0.3, 4.2, 12.5, 0.5, size=14, color=DIM)
ln = sl.shapes.add_shape(1, Inches(0.3), Inches(6.7), Inches(9), Inches(0.03))
fill_shape(ln, ACCENT)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 2 — ML Pipeline Overview
# ══════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank); set_slide_bg(sl, BG); accent_bar(sl)
slide_title(sl, "ML Pipeline — 11 Stages")

stages = [
    ("Stage 1",  "Load & Inspect",     "4,644 orders · 9 columns · Jul 2024–Jun 2025"),
    ("Stage 2",  "Missing Data",       "Zero nulls detected — dataset complete"),
    ("Stage 3",  "EDA",               "Revenue mean $177 · skew 1.12 · Electronics leads"),
    ("Stage 4",  "Feature Engineering","Temporal features + LabelEncoded categoricals"),
    ("Stage 5",  "Feature Selection",  "Dropped 2 low-correlation features (|r| < 0.01)"),
    ("Stage 6",  "Preprocessing",      "StandardScaler + MinMaxScaler · fit on train only"),
    ("Stage 7",  "Train/Test Split",   "Chronological 80/20 at 2025-04-25"),
    ("Stage 8",  "Model Training",     "Linear Regression + Random Forest (200 trees)"),
    ("Stage 9",  "Evaluation",         "MAE · RMSE · R² on 929 test orders"),
    ("Stage 10", "Feature Importance", "unit_price 58.7% · quantity 41.2%"),
    ("Stage 11", "Commentary",         "Model quality interpretation + improvement ideas"),
]

cols = [0.25, 1.35, 3.0, 7.2]
rows_per_col = 6
for i, (stage, name, desc) in enumerate(stages):
    col = i // rows_per_col
    row = i %  rows_per_col
    ox  = cols[col] if col < len(cols) else cols[-1]
    oy  = 1.2 + row * 0.93

    card = sl.shapes.add_shape(1, Inches(ox), Inches(oy), Inches(5.9), Inches(0.82))
    fill_shape(card, SURF2)
    card.line.color.rgb = RGBColor(0x1e, 0x34, 0x52)

    add_text(sl, stage, ox+0.1, oy+0.04, 0.9, 0.35, size=8, color=DIM, bold=False)
    add_text(sl, name,  ox+1.0, oy+0.04, 4.6, 0.35, size=11, bold=True, color=ACCENT)
    add_text(sl, desc,  ox+1.0, oy+0.40, 4.7, 0.35, size=9, color=GREY)

    dot = sl.shapes.add_shape(1, Inches(ox+0.12), Inches(oy+0.32), Inches(0.08), Inches(0.08))
    fill_shape(dot, ACCENT)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 3 — Model Metrics
# ══════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank); set_slide_bg(sl, BG); accent_bar(sl)
slide_title(sl, "Model Performance Metrics", "Test set: 929 orders (Apr 25 – Jun 25)")

stream = chart_model_compare()
sl.shapes.add_picture(stream, Inches(0.25), Inches(1.3), Inches(7.5))

# Metric cards
kpis = [
    ("Linear Reg.", "R²", "0.9068", ACCENT),
    ("Linear Reg.", "MAE", "$27.70", TEAL),
    ("Random Forest", "R²", "1.0000", AMBER),
    ("Random Forest", "MAE", "$0.25",  PURP),
]
for i, (model, metric, val, color) in enumerate(kpis):
    x = 8.1 + (i % 2) * 2.5
    y = 1.6 + (i // 2) * 1.9
    card = sl.shapes.add_shape(1, Inches(x), Inches(y), Inches(2.3), Inches(1.6))
    fill_shape(card, SURF2); card.line.color.rgb = color
    add_text(sl, metric, x+0.12, y+0.12, 2.1, 0.45, size=11, bold=True, color=color)
    add_text(sl, val,    x+0.12, y+0.55, 2.1, 0.65, size=26, bold=True, color=WHITE)
    add_text(sl, model,  x+0.12, y+1.2,  2.1, 0.35, size=9, color=DIM)

add_text(sl, "⚠ RF R²=1.00 reflects indirect data leakage (revenue = qty × price). "
             "Use Linear Regression R²=0.9068 as the honest benchmark.",
         0.25, 6.6, 12.8, 0.55, size=9, color=AMBER)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 4 — Monthly Revenue + Forecast
# ══════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank); set_slide_bg(sl, BG); accent_bar(sl)
slide_title(sl, "Monthly Revenue + July 2025 Forecast")

stream = chart_monthly_forecast()
sl.shapes.add_picture(stream, Inches(0.25), Inches(1.25), Inches(9.5))

# Side panel
add_text(sl, "July 2025", 10.1, 1.6, 3.0, 0.5, size=14, bold=True, color=WHITE)
add_text(sl, "Ensemble Forecast", 10.1, 2.0, 3.0, 0.4, size=10, color=DIM)

fc_items = [
    ("Forecast",   f"${FORECAST/1000:.1f}K", TEAL),
    ("Range Low",  f"${FCAST_LO/1000:.1f}K", DIM),
    ("Range High", f"${FCAST_HI/1000:.1f}K", DIM),
    ("vs Jun'25",  "−4.4%", RED),
]
for i, (lbl, val, c) in enumerate(fc_items):
    y = 2.6 + i * 0.85
    add_text(sl, lbl, 10.1, y,      2.0, 0.38, size=9, color=DIM)
    add_text(sl, val, 10.1, y+0.32, 2.5, 0.45, size=18, bold=True, color=c)

stream2 = chart_forecast_range()
sl.shapes.add_picture(stream2, Inches(0.25), Inches(5.0), Inches(9.5), Inches(2.2))

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 5 — Feature Importance
# ══════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank); set_slide_bg(sl, BG); accent_bar(sl)
slide_title(sl, "Feature Importance — Random Forest")

stream = chart_feat_imp()
sl.shapes.add_picture(stream, Inches(0.25), Inches(1.3), Inches(7.8))

add_text(sl, "Top Features", 8.5, 1.6, 4.5, 0.45, size=13, bold=True, color=WHITE)
top_feats = [
    ("unit_price",    "0.5874", "Price of the product — single strongest predictor", ACCENT),
    ("quantity",      "0.4124", "Number of units ordered", TEAL),
    ("category_enc",  "0.0001", "Product category (minimal signal)", DIM),
]
for i, (name, imp, desc, c) in enumerate(top_feats):
    y = 2.2 + i * 1.5
    dot = sl.shapes.add_shape(1, Inches(8.5), Inches(y+0.15), Inches(0.12), Inches(0.12))
    fill_shape(dot, c)
    add_text(sl, name, 8.7, y+0.06, 2.0, 0.38, size=12, bold=True, color=c)
    add_text(sl, imp,  10.7, y+0.06, 1.5, 0.38, size=12, bold=True, color=c, align=PP_ALIGN.RIGHT)
    add_text(sl, desc, 8.7, y+0.45, 3.5, 0.55, size=9, color=GREY)

add_text(sl, "Interpretation: the model primarily learns revenue = quantity × unit_price. "
             "Remove these features for a model that genuinely discovers business patterns.",
         0.25, 6.55, 12.8, 0.65, size=9, color=AMBER)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 6 — Key Insights
# ══════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank); set_slide_bg(sl, BG); accent_bar(sl)
slide_title(sl, "Key Insights & Next Steps")

insights = [
    (ACCENT, "Full-year revenue $822K",
             "4,644 orders from 1,093 customers · avg order $177 · Dec 2024 peak at $97K"),
    (TEAL,   "Linear Regression R² = 0.9068",
             "Explains 90.7% of order revenue variance · MAE $27.70 per order"),
    (AMBER,  "July 2025 ensemble forecast: $76,894",
             "Confidence range $58K–$96K · −4.4% vs June · quadratic trend shows growth plateauing"),
    (PURP,   "Dominant features: price and quantity",
             "Together account for 99.9% of RF importance — seasonality signal is weak"),
    (RED,    "Next steps",
             "Remove qty/price → retrain on category/date/customer · add Prophet for monthly forecasting · tune RF with GridSearchCV"),
]
for i, (c, headline, detail) in enumerate(insights):
    y = 1.25 + i * 1.05
    dot = sl.shapes.add_shape(1, Inches(0.25), Inches(y+0.14), Inches(0.12), Inches(0.12))
    fill_shape(dot, c)
    add_text(sl, headline, 0.48, y,       12.5, 0.42, size=14, bold=True, color=c)
    add_text(sl, detail,   0.48, y+0.42,  12.5, 0.52, size=10, color=GREY)

# ── Save ───────────────────────────────────────────────────────────────────
out = os.path.join(HERE, "ml_forecast_presentation.pptx")
prs.save(out)
print(f"Saved: {out}")
