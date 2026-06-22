# ML Sales Prediction Pipeline — Requirements

**Date:** 2026-06-22
**Status:** Resolved

---

## Problem Frame

Participants in the IMB MADA 2026 Claude Code Workshop have produced a sales dashboard, a PowerPoint, and a Word report from `data/orders.csv`. This task adds a predictive layer: a Python machine learning pipeline that trains a regression model to predict order-level revenue, walking through every standard ML step. The deliverable demonstrates that Claude Code can go beyond descriptive analytics into predictive modeling — all from the same CSV, in the same session.

---

## Actors

- **A1 — Workshop facilitator:** Runs the pipeline live to show participants the end-to-end ML workflow.
- **A2 — Workshop participant:** Uses the pipeline as a template for building their own ML models.

---

## Target Variable

**Revenue per order** (`quantity × unit_price`) — a continuous numeric target, making this a **regression** problem. The pipeline predicts what a given order's revenue will be based on the available features.

---

## Success Criteria

1. The pipeline runs end-to-end from `data/orders.csv` to printed evaluation metrics with a single `py` command.
2. Every named ML stage is present and clearly labeled in the script output.
3. At least two models are compared (e.g., Linear Regression and Random Forest Regressor).
4. The final section prints metric values and a plain-language commentary on model quality.
5. No external data beyond `data/orders.csv` is required.

---

## Pipeline Stages

The pipeline must implement the following stages in order, with printed section headers so the workshop audience can follow along:

| Stage | What it covers |
|-------|---------------|
| **1. Load & Inspect** | Shape, dtypes, sample rows, basic `.describe()` |
| **2. Missing Data** | Detect nulls per column; handle (impute or drop); report what was done |
| **3. Exploratory Data Analysis** | Revenue distribution, order count by category, monthly revenue trend, top products — printed summary stats and at least one saved chart |
| **4. Feature Engineering** | Extract year, month, day-of-week, quarter from `order_date`; compute log-revenue as an optional target transform; encode `category` and `product_name` |
| **5. Feature Selection** | Compute correlation matrix and feature importances (from a tree model or mutual information); drop low-signal features; print which features were kept and why |
| **6. Preprocessing** | Apply StandardScaler / MinMaxScaler to numerical features; OneHotEncoder or LabelEncoder for categoricals; fit on train, transform both splits |
| **7. Train/Test Split** | 80/20 split stratified by month (to avoid data leakage from temporal ordering); print split sizes |
| **8. Model Training** | Train at least two models; print training time per model |
| **9. Evaluation** | Compute MAE, RMSE, R² on the test set for each model; print a comparison table |
| **10. Interpretation** | Feature importance plot for the best model; print top-5 most predictive features |
| **11. Model Commentary** | Print a plain-language assessment: is R² acceptable? What does MAE mean in dollar terms? Where does the model struggle? |

---

## Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Prediction target | Order-level revenue (`quantity × unit_price`) | Uses all available features; continuous target suits regression; clearest ML demo |
| Models | Linear Regression + Random Forest Regressor | Contrasts a simple parametric model with a non-linear ensemble; both are fast on this dataset |
| Temporal split strategy | Sort by `order_date`, 80/20 chronological | Prevents leakage — model must not see future orders during training |
| Output format | Console + optional saved PNG charts | Zero infrastructure; readable in terminal; charts saved to `output/` dir |
| Script structure | Single file `ml_sales_pipeline.py` | Consistent with workshop pattern (one script = one deliverable) |

---

## Requirements

| ID | Requirement |
|----|-------------|
| R1 | Script reads `data/orders.csv` and requires no manual preprocessing step. |
| R2 | Missing data stage detects and reports nulls before any other transformation. |
| R3 | EDA stage prints summary statistics and saves at least one chart to `output/`. |
| R4 | Feature engineering extracts temporal features from `order_date`. |
| R5 | Feature selection step explicitly drops or retains features based on a measurable criterion (correlation, importance, or mutual information). |
| R6 | Preprocessing fits scaler and encoder on training data only; applies the fitted transformer to test data. |
| R7 | Train/test split is chronological (not random) to respect temporal ordering. |
| R8 | At least two models are trained and compared. |
| R9 | Evaluation prints MAE, RMSE, and R² for each model in a formatted table. |
| R10 | Script ends with a plain-language model quality commentary (not just numbers). |

---

## Scope Boundaries

### In scope
- Regression on order-level revenue
- All 10 pipeline stages listed above
- Saved charts to `output/` directory
- Plain-language metrics commentary

### Deferred for later
- Hyperparameter tuning (GridSearchCV / RandomizedSearchCV)
- Cross-validation (K-fold)
- Time-series forecasting (ARIMA, Prophet) for monthly revenue prediction
- Model persistence (`joblib.dump`)

### Outside this deliverable's identity
- A web API serving predictions
- Real-time scoring pipeline
- Deep learning / neural network approaches

---

## Data Source

`data/orders.csv` — 4,644 orders, July 2024 – June 2025.

Columns: `order_id`, `order_date`, `customer_id`, `product_id`, `product_name`, `category`, `quantity`, `unit_price`.

Derived target: `revenue = quantity × unit_price`.

---

## Assumptions

- `data/orders.csv` has no missing values (based on prior dashboard work), but the missing-data stage runs regardless as a validation step.
- All required libraries (`scikit-learn`, `pandas`, `matplotlib`, `numpy`) are available or installable via `pip`.
- "Predicting sales" means predicting revenue of individual orders, not forecasting future time periods.
