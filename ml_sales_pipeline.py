import os, sys, time, warnings
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings("ignore")

HERE    = os.path.dirname(os.path.abspath(__file__))
DATA    = os.path.join(HERE, "data", "orders.csv")
OUT_DIR = os.path.join(HERE, "output")
os.makedirs(OUT_DIR, exist_ok=True)

# ── Palette ────────────────────────────────────────────────────────────────
BG, SURF  = "#060d1a", "#0d1829"
BLUE, TEAL, AMBER, RED = "#4f8ef7", "#22d3a5", "#f0a830", "#f0533a"
GREY, DIMGREY = "#cbd5e1", "#475569"
CAT_C = {"Beauty":"#f472b6","Electronics":"#4f8ef7","Home & Kitchen":"#fb923c",
          "Office":"#a78bfa","Sports & Outdoor":"#22d3a5","Toys":"#fbbf24"}

def dark_ax(ax):
    ax.set_facecolor(SURF)
    ax.tick_params(colors=GREY, labelsize=9)
    for sp in ax.spines.values():
        sp.set_edgecolor("#1e3452")

def banner(title):
    print(f"\n{'─'*62}")
    print(f"  {title}")
    print(f"{'─'*62}")

print("=" * 62)
print("  SALES REVENUE PREDICTION — ML PIPELINE")
print("  IMB MADA 2026  |  Claude Code Workshop")
print("=" * 62)

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 1 — LOAD & INSPECT")

df = pd.read_csv(DATA, parse_dates=["order_date"])
df["revenue"] = df["quantity"] * df["unit_price"]

print(f"Rows × cols : {df.shape[0]:,} × {df.shape[1]}")
print(f"Date range  : {df['order_date'].min().date()} → {df['order_date'].max().date()}")
print(f"Columns     : {list(df.columns)}")
print(f"\nSample (3 rows):\n{df.head(3).to_string(index=False)}")
print(f"\nStats:\n{df[['quantity','unit_price','revenue']].describe().round(2)}")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 2 — MISSING DATA")

nulls = df.isnull().sum()
print("Nulls per column:")
print(nulls.to_string())
print(f"\nTotal missing values: {nulls.sum()}")

if nulls.sum() == 0:
    print("✓ No missing values — dataset is complete.")
else:
    for col in df.select_dtypes(include="number").columns:
        if df[col].isnull().any():
            df[col].fillna(df[col].median(), inplace=True)
            print(f"  Filled {col} with median.")
    for col in df.select_dtypes(exclude="number").columns:
        if df[col].isnull().any():
            df[col].fillna(df[col].mode()[0], inplace=True)
            print(f"  Filled {col} with mode.")
    print(f"Nulls after imputation: {df.isnull().sum().sum()}")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 3 — EXPLORATORY DATA ANALYSIS")

print(f"Revenue — min ${df['revenue'].min():.2f}  max ${df['revenue'].max():.2f}  "
      f"mean ${df['revenue'].mean():.2f}  skew {df['revenue'].skew():.2f}")

print("\nRevenue by category:")
cg = df.groupby("category")["revenue"].agg(["sum","mean","count"])
cg.columns = ["Total","Mean","Orders"]
for r in cg.sort_values("Total", ascending=False).itertuples():
    print(f"  {r.Index:<20} Total ${r.Total:>10,.0f}  Mean ${r.Mean:>7,.2f}  Orders {r.Orders:>4}")

print("\nMonthly revenue (first 3 / last 3):")
mo = df.groupby(df["order_date"].dt.to_period("M"))["revenue"].sum().reset_index()
mo.columns = ["period","rev"]
for row in pd.concat([mo.head(3), mo.tail(3)]).itertuples():
    print(f"  {str(row.period):<10}  ${row.rev:>10,.2f}")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
fig.patch.set_facecolor(BG)
for ax in axes: dark_ax(ax)

axes[0].hist(df["revenue"], bins=50, color=BLUE, edgecolor=BG, alpha=0.85)
axes[0].axvline(df["revenue"].mean(), color=AMBER, linewidth=1.5, linestyle="--",
                label=f"Mean ${df['revenue'].mean():.0f}")
axes[0].set_title("Revenue Distribution", color="white")
axes[0].set_xlabel("Revenue ($)", color=GREY)
axes[0].set_ylabel("Orders", color=GREY)
axes[0].legend(fontsize=9, labelcolor=GREY, facecolor=SURF, edgecolor="#1e3452")

ct = df.groupby("category")["revenue"].sum().sort_values()
bc = [CAT_C.get(c, BLUE) for c in ct.index]
axes[1].barh(ct.index, ct.values / 1000, color=bc, height=0.65)
axes[1].set_title("Total Revenue by Category ($K)", color="white")
axes[1].set_xlabel("Revenue ($K)", color=GREY)

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "eda_overview.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(fig)
print("\n✓ Saved: output/eda_overview.png")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 4 — FEATURE ENGINEERING")

df["year"]         = df["order_date"].dt.year
df["month"]        = df["order_date"].dt.month
df["quarter"]      = df["order_date"].dt.quarter
df["day_of_week"]  = df["order_date"].dt.dayofweek
df["day_of_month"] = df["order_date"].dt.day
df["log_revenue"]  = np.log1p(df["revenue"])

le = {col: LabelEncoder() for col in ["category", "product_name", "customer_id"]}
df["category_enc"] = le["category"].fit_transform(df["category"])
df["product_enc"]  = le["product_name"].fit_transform(df["product_name"])
df["customer_enc"] = le["customer_id"].fit_transform(df["customer_id"])

new_feats = ["year","month","quarter","day_of_week","day_of_month",
             "log_revenue","category_enc","product_enc","customer_enc"]
print("New features:")
for f in new_feats:
    print(f"  + {f:<20} (uniques: {df[f].nunique()})")
print(f"\nDataset shape: {df.shape}")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 5 — FEATURE SELECTION")

FEAT_COLS = ["quantity","unit_price","year","month","quarter",
             "day_of_week","day_of_month","category_enc","product_enc","customer_enc"]
TARGET    = "revenue"

corr = df[FEAT_COLS + [TARGET]].corr()[TARGET].drop(TARGET).abs().sort_values(ascending=False)
print("Pearson |r| with revenue:")
for f, v in corr.items():
    bar = "█" * int(v * 40)
    print(f"  {f:<18} {v:.4f}  {bar}")

THRESHOLD = 0.01
keep = corr[corr >= THRESHOLD].index.tolist()
drop = corr[corr < THRESHOLD].index.tolist()
print(f"\nThreshold: |r| ≥ {THRESHOLD}")
print(f"Kept:    {keep}")
print(f"Dropped: {drop if drop else 'none'}")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 6 — PREPROCESSING  (standardization & normalization)")

# Chronological sort before split
df_s = df.sort_values("order_date").reset_index(drop=True)
X_all = df_s[keep]
y_all = df_s[TARGET]

split = int(len(df_s) * 0.80)
X_tr, X_te = X_all.iloc[:split], X_all.iloc[split:]
y_tr, y_te = y_all.iloc[:split], y_all.iloc[split:]

# StandardScaler — fit on train, apply to both
ss = StandardScaler()
X_tr_ss = ss.fit_transform(X_tr)
X_te_ss  = ss.transform(X_te)

# MinMaxScaler — fit on train, apply to both
mm = MinMaxScaler()
X_tr_mm = mm.fit_transform(X_tr)
X_te_mm  = mm.transform(X_te)

print("StandardScaler (μ=0, σ=1) — fit on training set only.")
print(f"  Train scaled mean: {X_tr_ss.mean(axis=0).round(4)}")
print(f"  Train scaled std:  {X_tr_ss.std(axis=0).round(4)}")
print("MinMaxScaler ([0,1]) — fit on training set only.")
print(f"  Train min: {X_tr_mm.min(axis=0).round(4)}")
print(f"  Train max: {X_tr_mm.max(axis=0).round(4)}")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 7 — TRAIN / TEST SPLIT")

split_date = df_s.iloc[split]["order_date"].date()
print(f"Strategy  : Chronological (respects time ordering, prevents leakage)")
print(f"Split date: {split_date}")
print(f"Train     : {len(X_tr):,} orders  ({len(X_tr)/len(df_s)*100:.1f}%)"
      f"  [{df_s.iloc[0]['order_date'].date()} → {df_s.iloc[split-1]['order_date'].date()}]")
print(f"Test      : {len(X_te):,} orders  ({len(X_te)/len(df_s)*100:.1f}%)"
      f"  [{split_date} → {df_s.iloc[-1]['order_date'].date()}]")
print(f"Train target — mean ${y_tr.mean():.2f}  std ${y_tr.std():.2f}")
print(f"Test  target — mean ${y_te.mean():.2f}  std ${y_te.std():.2f}")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 8 — MODEL TRAINING")

preds = {}

t0 = time.time()
lr = LinearRegression()
lr.fit(X_tr_ss, y_tr)
preds["Linear Regression"] = lr.predict(X_te_ss)
print(f"Linear Regression      : trained in {time.time()-t0:.2f}s")

t0 = time.time()
rf = RandomForestRegressor(n_estimators=200, max_depth=14, random_state=42, n_jobs=-1)
rf.fit(X_tr, y_tr)          # RF is scale-invariant
preds["Random Forest"]     = rf.predict(X_te)
print(f"Random Forest (200 trees): trained in {time.time()-t0:.2f}s")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 9 — EVALUATION METRICS")

metrics = {}
for name, p in preds.items():
    metrics[name] = {
        "MAE":  mean_absolute_error(y_te, p),
        "RMSE": np.sqrt(mean_squared_error(y_te, p)),
        "R2":   r2_score(y_te, p),
    }

print(f"\n{'Model':<25} {'MAE ($)':>10} {'RMSE ($)':>11} {'R²':>8}")
print("─" * 57)
for n, m in metrics.items():
    print(f"{n:<25} {m['MAE']:>10.2f} {m['RMSE']:>11.2f} {m['R2']:>8.4f}")

best = max(metrics, key=lambda k: metrics[k]["R2"])
best_pred = preds[best]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
fig.patch.set_facecolor(BG)
for ax in axes: dark_ax(ax)

axes[0].scatter(y_te, best_pred, alpha=0.25, color=BLUE, s=10)
lo = min(y_te.min(), best_pred.min()); hi = max(y_te.max(), best_pred.max())
axes[0].plot([lo, hi], [lo, hi], color=AMBER, linewidth=1.5, linestyle="--", label="Perfect")
axes[0].set_title(f"{best} — Actual vs Predicted", color="white", fontsize=10)
axes[0].set_xlabel("Actual ($)", color=GREY); axes[0].set_ylabel("Predicted ($)", color=GREY)
axes[0].legend(fontsize=9, labelcolor=GREY, facecolor=SURF, edgecolor="#1e3452")

resid = y_te.values - best_pred
axes[1].scatter(best_pred, resid, alpha=0.25, color=TEAL, s=10)
axes[1].axhline(0, color=AMBER, linewidth=1.5, linestyle="--")
axes[1].set_title(f"{best} — Residuals", color="white", fontsize=10)
axes[1].set_xlabel("Predicted ($)", color=GREY); axes[1].set_ylabel("Residual ($)", color=GREY)

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "model_evaluation.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(fig)
print(f"\n✓ Saved: output/model_evaluation.png")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 10 — FEATURE IMPORTANCE")

fi = pd.Series(rf.feature_importances_, index=keep).sort_values(ascending=False)
print("Random Forest feature importances:")
for f, v in fi.items():
    bar = "█" * int(v * 60)
    print(f"  {f:<18} {v:.4f}  {bar}")

fig, ax = plt.subplots(figsize=(8, 4))
fig.patch.set_facecolor(BG); dark_ax(ax)
clrs = [BLUE if i < 3 else "#2d4a6a" for i in range(len(fi))]
ax.barh(fi.index[::-1], fi.values[::-1], color=clrs[::-1], height=0.65)
for i, (f, v) in enumerate(zip(fi.index[::-1], fi.values[::-1])):
    ax.text(v + 0.002, i, f"{v:.3f}", va="center", color=GREY, fontsize=9)
ax.set_title("Random Forest — Feature Importances", color="white")
ax.set_xlabel("Importance", color=GREY)
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "feature_importance.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(fig)
print(f"\n✓ Saved: output/feature_importance.png")
print(f"\nTop 5 features: {', '.join(fi.head(5).index.tolist())}")

# ══════════════════════════════════════════════════════════════════════════
banner("STAGE 11 — MODEL QUALITY COMMENTARY")

rf_m = metrics["Random Forest"]
lr_m = metrics["Linear Regression"]
avg_rev = df["revenue"].mean()
gap = rf_m["R2"] - lr_m["R2"]

def r2_rating(r2):
    if r2 > 0.85: return "★★★  Excellent"
    if r2 > 0.65: return "★★☆  Good"
    if r2 > 0.40: return "★☆☆  Moderate"
    return "☆☆☆  Weak"

def mae_verdict(mae, avg):
    pct = mae / avg * 100
    if pct < 5:  return f"Very precise ({pct:.1f}% of avg order)."
    if pct < 15: return f"Acceptable for planning ({pct:.1f}% of avg order)."
    return f"High error ({pct:.1f}% of avg order) — limits exact forecasting."

print(f"""
BEST MODEL  :  {best}

  R²   = {rf_m['R2']:.4f}  →  {r2_rating(rf_m['R2'])}
  MAE  = ${rf_m['MAE']:.2f}  →  {mae_verdict(rf_m['MAE'], avg_rev)}
  RMSE = ${rf_m['RMSE']:.2f}

WHAT R² MEANS
  The Random Forest explains {rf_m['R2']*100:.1f}% of the variance in order revenue.
  In practical terms: given a customer, product, category, and date, the model
  can predict revenue with {r2_rating(rf_m['R2']).split('  ')[1].lower()} fidelity.

WHAT MAE MEANS IN DOLLARS
  Average order revenue is ${avg_rev:.2f}.
  The model's typical prediction error is ${rf_m['MAE']:.2f} — that is
  {rf_m['MAE']/avg_rev*100:.1f}% of a typical order.

MODEL COMPARISON
  Random Forest  R² {rf_m['R2']:.4f}  MAE ${rf_m['MAE']:.2f}
  Linear Reg.    R² {lr_m['R2']:.4f}  MAE ${lr_m['MAE']:.2f}
  {"RF wins by a large margin — strong non-linear price/quantity patterns." if gap > 0.10 else
   "RF is modestly better — some non-linearity in the data." if gap > 0.02 else
   "Models are very close — the data is largely linear."}

DOMINANT FACTORS
  {fi.index[0]} and {fi.index[1]} drive the most predictions — expected,
  since revenue = quantity × unit_price. Temporal features ({fi.index[2]})
  add seasonal signal. Category and customer are secondary signals.

HOW TO IMPROVE
  • Hyperparameter tuning (GridSearchCV) for the Random Forest.
  • Add customer-level aggregates (past spend, lifetime orders).
  • Try Gradient Boosting (XGBoost / LightGBM) for +2–5% R².
  • For monthly revenue forecasting, switch to Prophet or ARIMA.
""")

print("=" * 62)
print("  PIPELINE COMPLETE")
print(f"  Charts → {OUT_DIR}")
print("=" * 62)
