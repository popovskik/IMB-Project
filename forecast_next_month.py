import os, sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import PolynomialFeatures

HERE    = os.path.dirname(os.path.abspath(__file__))
DATA    = os.path.join(HERE, "data", "orders.csv")
OUT_DIR = os.path.join(HERE, "output")
os.makedirs(OUT_DIR, exist_ok=True)

BG, SURF = "#060d1a", "#0d1829"
BLUE, TEAL, AMBER, RED = "#4f8ef7", "#22d3a5", "#f0a830", "#f0533a"
GREY = "#cbd5e1"

# ── Load and aggregate monthly revenue ────────────────────────────────────
df = pd.read_csv(DATA, parse_dates=["order_date"])
df["revenue"] = df["quantity"] * df["unit_price"]
df["period"]  = df["order_date"].dt.to_period("M")

monthly = (df.groupby("period")["revenue"].sum()
             .reset_index()
             .rename(columns={"revenue": "actual"}))
monthly["t"] = range(len(monthly))           # time index 0–11

print("=" * 58)
print("  NEXT MONTH FORECAST  —  July 2025")
print("=" * 58)
print(f"\nHistorical monthly revenue:")
for _, row in monthly.iterrows():
    bar = "█" * int(row["actual"] / 5000)
    print(f"  {str(row['period']):<10}  ${row['actual']:>10,.2f}  {bar}")

# ── Fit models ─────────────────────────────────────────────────────────────
X = monthly[["t"]].values
y = monthly["actual"].values

# 1) Linear trend
lr = LinearRegression().fit(X, y)

# 2) Quadratic trend (captures acceleration)
poly = PolynomialFeatures(degree=2, include_bias=False)
X_poly = poly.fit_transform(X)
qr = LinearRegression().fit(X_poly, y)

# 3) MoM growth average (last 6 months)
mom_rates   = monthly["actual"].pct_change().dropna().values
avg_mom_6   = mom_rates[-6:].mean()
last_actual = monthly["actual"].iloc[-1]

# ── Predict t=12 (July 2025) ───────────────────────────────────────────────
t_next   = np.array([[12]])
pred_lr  = lr.predict(t_next)[0]
pred_qr  = qr.predict(poly.transform(t_next))[0]
pred_mom = last_actual * (1 + avg_mom_6)

# Ensemble: weighted average (quadratic gets more weight, tracks curve better)
ensemble = 0.25 * pred_lr + 0.50 * pred_qr + 0.25 * pred_mom

# Simple uncertainty band: ±1 std of residuals
resid_lr = y - lr.predict(X)
ci_half  = resid_lr.std() * 1.5
low, high = ensemble - ci_half, ensemble + ci_half

print(f"\n{'─'*58}")
print(f"  FORECASTS FOR JULY 2025")
print(f"{'─'*58}")
print(f"  Linear trend        : ${pred_lr:>10,.2f}")
print(f"  Quadratic trend     : ${pred_qr:>10,.2f}")
print(f"  Avg MoM ×1 month    : ${pred_mom:>10,.2f}  (6-mo avg growth {avg_mom_6*100:.1f}%)")
print(f"  {'─'*35}")
print(f"  Ensemble forecast   : ${ensemble:>10,.2f}")
print(f"  Confidence range    : ${low:>10,.2f} – ${high:,.2f}")
print(f"\n  June 2025 actual    : ${last_actual:>10,.2f}")
print(f"  Expected change     : {(ensemble/last_actual - 1)*100:+.1f}%")

# ── Chart ─────────────────────────────────────────────────────────────────
t_plot   = np.linspace(0, 13, 200).reshape(-1, 1)
y_lr     = lr.predict(t_plot)
y_qr     = qr.predict(poly.transform(t_plot))

fig, ax = plt.subplots(figsize=(10, 4.5))
fig.patch.set_facecolor(BG)
ax.set_facecolor(SURF)
ax.tick_params(colors=GREY, labelsize=9)
for sp in ax.spines.values():
    sp.set_edgecolor("#1e3452")

labels = [str(p) for p in monthly["period"]] + ["Jul'25"]
x_ticks = list(range(13))

ax.plot(monthly["t"], monthly["actual"] / 1000, "o-",
        color=BLUE, linewidth=2.0, markersize=6, label="Actual", zorder=4)
ax.plot(t_plot.flatten(), y_qr / 1000, "--",
        color=AMBER, linewidth=1.5, alpha=0.7, label="Quadratic trend")
ax.plot(t_plot.flatten(), y_lr / 1000, ":",
        color=GREY, linewidth=1.2, alpha=0.5, label="Linear trend")

# Forecast point
ax.scatter([12], [ensemble / 1000], s=120, color=TEAL, zorder=6, label=f"Forecast ${ensemble/1000:.1f}K")
ax.fill_between([11.5, 12.5], [low / 1000, low / 1000], [high / 1000, high / 1000],
                color=TEAL, alpha=0.15)
ax.errorbar([12], [ensemble / 1000],
            yerr=[[( ensemble - low) / 1000], [(high - ensemble) / 1000]],
            fmt="none", color=TEAL, linewidth=2, capsize=6, capthick=1.5)

ax.axvline(11.5, color=GREY, linewidth=0.8, linestyle="--", alpha=0.4)
ax.text(11.55, ax.get_ylim()[0] + 1, "forecast →", color=GREY, fontsize=8, alpha=0.7)

ax.set_xticks(x_ticks)
ax.set_xticklabels(labels, rotation=35, ha="right", fontsize=8)
ax.set_ylabel("Revenue ($K)", color=GREY)
ax.set_title("Monthly Revenue — History + July 2025 Forecast", color="white", fontsize=12)
ax.yaxis.grid(True, color="#1e3452", zorder=0)
ax.legend(fontsize=9, labelcolor=GREY, facecolor=SURF, edgecolor="#1e3452", loc="upper left")

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "forecast_july2025.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(fig)

print(f"\n  Chart saved → output/forecast_july2025.png")

print(f"""
{'─'*58}
  INTERPRETATION
{'─'*58}
  The model blends three signals:
    • Linear trend    (steady upward slope since Jul 2024)
    • Quadratic trend (captures the accelerating growth curve)
    • Avg MoM growth  ({avg_mom_6*100:.1f}% per month over the last 6 months)

  Ensemble forecast: ${ensemble:,.0f}  (range ${low:,.0f}–${high:,.0f})

  This represents a {(ensemble/last_actual-1)*100:+.1f}% change from June 2025's
  ${last_actual:,.0f}. The business has shown consistent month-on-month
  growth since February 2025, supporting an optimistic forecast.

  CAVEATS
  ─────────────────────────────────────────────────────
  • 12 data points is a small sample for time-series forecasting.
  • July may show a seasonal plateau after the Jun ramp-up.
  • For a production forecast, use Prophet or ARIMA with
    explicit seasonality and confidence intervals.
""")
print("=" * 58)
