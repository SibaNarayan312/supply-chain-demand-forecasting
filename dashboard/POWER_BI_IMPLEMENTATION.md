# Power BI Implementation Guide

This document is a step-by-step checklist for building the Supply Chain Demand Forecasting dashboard in Power BI Desktop manually. It extends `POWER_BI_GUIDE.md` with exact import steps, data types, DAX, and per-visual specifications.

Every number quoted below was computed directly from the project's own files:
- `dashboard/dashboard_data.csv`
- `reports/model_results.csv`
- `reports/inventory_metrics.csv`

Full-precision values, plus the exact DAX/source column each one comes from, are in [`dashboard/POWER_BI_REFERENCE_VALUES.csv`](POWER_BI_REFERENCE_VALUES.csv). Use that file to check what Power BI renders. Nothing in this guide introduces a field, dimension, or table that isn't already in those three CSVs.

**Dataset facts confirmed during verification** (see reference CSV rows "Row count" / "Nonblank prediction row count"):
- `dashboard_data.csv` has **1,004 rows**, one per calendar day, **2015-01-01 to 2017-09-30**, with **no missing or duplicate dates**.
- `prediction`/`actual` are populated for exactly **149 rows** (the test period, **2017-05-05 to 2017-09-30**); all other rows leave both blank.
- `actual` is identical to `demand` on every row where it is populated — it exists purely so forecast-error measures don't have to reference the full `demand` column and pick up unwanted blanks.
- `best_model` is `"Simple exponential smoothing"` on every row (it is a constant label, not a per-row varying dimension).
- `dashboard_data[prediction]` sums to **52038.2068454124**, and the guide's `Forecast MAE` measure evaluates to **29.9982844627933** — which matches `model_results.csv`'s "Simple exponential smoothing" MAE (29.998284462793297) almost to the last digit (floating-point rounding only). This cross-check confirms the fact table and the model-results table agree.
- `inventory_metrics.csv`'s `safety_stock` and `reorder_point` were re-derived independently and match the file exactly:
  - `safety_stock = service_level_z_assumption × forecast_error_std × √lead_time_days_assumption` = 1.645 × 38.17223644290604 × √7 = **166.1355323918168**
  - `reorder_point = average_daily_forecast × lead_time_days_assumption + safety_stock` = 349.249710371895 × 7 + 166.1355323918168 = **2610.8835049950817**

---

## A. Data import instructions

1. Open Power BI Desktop → **Get Data → Text/CSV**.
2. Import each file below as its own table. Use **Get Data → Text/CSV**, not a folder/wildcard import — there are exactly three files and each has a different schema.

| Import order | File | Full path (adjust drive/user if different) | Resulting table name |
|---|---|---|---|
| 1 | `dashboard_data.csv` | `...\Supply Chain Demand Prediction\dashboard\dashboard_data.csv` | `dashboard_data` |
| 2 | `model_results.csv` | `...\Supply Chain Demand Prediction\reports\model_results.csv` | `model_results` |
| 3 | `inventory_metrics.csv` | `...\Supply Chain Demand Prediction\reports\inventory_metrics.csv` | `inventory_metrics` |

3. For each file, in the preview dialog click **Transform Data** (not "Load") so you can fix column types before loading (see Section B) — this avoids Power BI's auto-detected types guessing wrong on the blank `actual`/`prediction` columns.
4. Confirm the delimiter is **Comma** and encoding is **65001: Unicode (UTF-8)** for all three files (this is what Power BI's auto-detect should already pick; just verify it in the import dialog).
5. In Power Query Editor, for each table: remove the auto-generated "Changed Type" step if its guessed types don't match Section B, then re-apply the exact types listed there. Click **Close & Apply**.
6. **Do not create relationships between `dashboard_data`, `model_results`, and `inventory_metrics`.** None of the three tables share a common key column — `model_results` has no date column, and `inventory_metrics` is a single summary row. They are independent supporting tables, exactly as `POWER_BI_GUIDE.md` describes them. Leave them unrelated in the Model view.

---

## B. Exact data types

### Table: `dashboard_data` (1,004 rows)

| Column | Power BI data type | Notes |
|---|---|---|
| `order_date` | **Date** | Primary date field for the whole report. |
| `demand` | **Whole Number** | |
| `orders` | **Whole Number** | |
| `sales` | **Fixed decimal number** (or Decimal Number) | Source does not label a currency; apply a currency symbol only if you know these are monetary values in your own currency — that is a display choice, not a data-type requirement. |
| `actual` | **Decimal Number** | Blank on 855 of 1,004 rows by design — leave blanks as blanks, do not replace with 0. |
| `prediction` | **Decimal Number** | Same blank pattern as `actual`. |
| `best_model` | **Text** | Constant value on every row; not a filterable dimension with real variation. |
| `rolling_mean_30` | **Decimal Number** | Populated on all 1,004 rows. |
| `month_start` | **Date** | First day of the month for each row's date; already a real Date column, not text. |
| `week_start` | **Date** | First day of the ISO week for each row's date. |

### Table: `model_results` (4 rows)

| Column | Power BI data type | Notes |
|---|---|---|
| `model` | **Text** | |
| `MAE` | **Decimal Number** | |
| `RMSE` | **Decimal Number** | |
| `MAPE` | **Decimal Number** — **do not** mark as Power BI "Percentage" type | Values are already expressed in percentage units (e.g. `8.508148984191491` means 8.51%). Power BI's Percentage format multiplies by 100, which would wrongly display ~851%. Format as a plain decimal number and append a literal `%` (see Section J). |
| `sMAPE` | **Decimal Number** — same caution as `MAPE` | |
| `test_observations` | **Whole Number** | Constant `149` on every row. |

### Table: `inventory_metrics` (1 row)

| Column | Power BI data type | Notes |
|---|---|---|
| `lead_time_days_assumption` | **Whole Number** | |
| `service_level_z_assumption` | **Decimal Number** | |
| `average_daily_forecast` | **Decimal Number** | |
| `forecast_error_std` | **Decimal Number** | |
| `safety_stock` | **Decimal Number** | |
| `reorder_point` | **Decimal Number** | |
| `demand_coefficient_variation` | **Decimal Number** — Power BI "Percentage" format **is** correct here | Unlike `MAPE`/`sMAPE`, this is a true ratio (`0.1048991282396498`). Applying Percentage formatting correctly turns it into "10.49%". |
| `inventory_risk` | **Text** | Single value: `"Medium"`. |

---

## C. Calendar / Date table

**A separate Calendar table is not needed.** Verification showed `dashboard_data[order_date]` already satisfies Power BI's requirements for a date table on its own: it has exactly one row per calendar day, every day from 2015-01-01 to 2017-09-30 is present, and there are no duplicate dates. Building a second synthetic calendar table would just be a disconnected duplicate of a column you already have.

Instead, mark `dashboard_data` itself as the date table:

1. Go to **Table view** (left rail).
2. Select the `dashboard_data` table.
3. Ribbon → **Table tools → Mark as date table → Mark as date table**.
4. In the dialog, set **Date column = `order_date`**, click OK.

This enables Power BI's built-in date hierarchy (Year/Quarter/Month/Day) on `order_date` and any time-intelligence functions you might add later, with no fabricated table.

Two small calculated columns are still needed **on `dashboard_data`** for weekday sorting (Section G) — add these in **Table view → dashboard_data → New column**:

```DAX
Weekday Name = FORMAT(dashboard_data[order_date], "dddd")
```

```DAX
Weekday Number = WEEKDAY(dashboard_data[order_date], 2)
```

`WEEKDAY(..., 2)` returns 1 for Monday through 7 for Sunday, which is what Section G's sort-by-column step needs.

Optional, only if you want cleaner axis labels on the Monthly Demand Trend visual (Page 2) — also a calculated column on `dashboard_data`, derived purely from the existing `month_start` field:

```DAX
Month Label = FORMAT(dashboard_data[month_start], "MMM YYYY")
```

---

## D. DAX measures

Create these as **measures** (Table view or Report view → right-click `dashboard_data` → **New measure**), not calculated columns, unless noted otherwise.

### Core measures (from `POWER_BI_GUIDE.md`, verbatim)

```DAX
Total Demand = SUM(dashboard_data[demand])
```
Expected value: **375,287** (verify against the reference CSV row "Total Demand").

```DAX
Average Daily Demand = AVERAGE(dashboard_data[demand])
```
Expected value: **373.79** (full precision 373.79183266932273).

```DAX
Forecast Demand = SUM(dashboard_data[prediction])
```
Expected value: **52,038.21**. `SUM` ignores blanks automatically, so this is already the sum over the 149 test-period rows only — it is **not** comparable to Total Demand, which covers all 1,004 days. Don't be alarmed that it's much smaller.

```DAX
Forecast MAE = AVERAGEX(
    FILTER(dashboard_data, NOT ISBLANK(dashboard_data[prediction])),
    ABS(dashboard_data[actual] - dashboard_data[prediction])
)
```
Expected value: **29.9983** (full precision 29.998284462793293). This should match `model_results[MAE]` for the "Simple exponential smoothing" row, since that's the `best_model` for every row in `dashboard_data`.

### Supporting measures (needed to build the specified visuals; each wraps an existing column, nothing fabricated)

```DAX
Rolling 30-Day Mean = AVERAGE(dashboard_data[rolling_mean_30])
```
Used for the 30-day mean line on Page 1's Daily Demand Trend. Since `rolling_mean_30` already holds one precomputed value per day, this returns that same value whenever the visual is at daily grain.

```DAX
Actual (Forecast Period) = SUM(dashboard_data[actual])
```
Used for the Actual vs Forecast line so both series come from measures with consistent blank-handling.

```DAX
Forecast Row Count = COUNTROWS(FILTER(dashboard_data, NOT ISBLANK(dashboard_data[prediction])))
```
Optional — useful as a tooltip or validation check; should equal 149.

```DAX
Safety Stock (Card) = SELECTEDVALUE(inventory_metrics[safety_stock])
```
Expected: **166.14** (full precision 166.1355323918168).

```DAX
Reorder Point (Card) = SELECTEDVALUE(inventory_metrics[reorder_point])
```
Expected: **2,610.88** (full precision 2610.8835049950817).

```DAX
Inventory Risk (Card) = SELECTEDVALUE(inventory_metrics[inventory_risk])
```
Expected: **"Medium"**.

`SELECTEDVALUE` is used instead of dragging the raw column onto the cards because `inventory_metrics` is a single, unrelated row — `SELECTEDVALUE` returns that one value cleanly in any filter context and returns blank (instead of an error) if the context is ever ambiguous.

The `model_results` table needs **no measures at all** — Page 3's Model Comparison table uses its five columns (`model`, `MAE`, `RMSE`, `MAPE`, `sMAPE`, `test_observations`) directly, unaggregated.

---

## E. Pages, visuals, and exact field mapping

General rules that apply to every page:
- Report canvas: 16:9 (1280×720), Power BI's default. All positions below are approximate x/y/width/height in that canvas.
- Every visual's **Field** column below names the exact source column or measure — nothing outside the three imported tables.

### PAGE 1 — Executive Overview

**Page-level filter:** none. Individual visual filters are called out per visual.

| # | Visual type | Table | Field(s) | X-axis | Y-axis / Values | Legend | Filters | Sort | Formatting |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Card | `dashboard_data` (measure) | `[Total Demand]` | — | `[Total Demand]` | — | none | — | Whole number, thousands separator. Title: "Total Demand". |
| 2 | Card | `dashboard_data` (measure) | `[Average Daily Demand]` | — | `[Average Daily Demand]` | — | none | — | 2 decimals. Title: "Average Daily Demand". |
| 3 | Card | `dashboard_data` (measure) | `[Forecast Demand]` | — | `[Forecast Demand]` | — | none | — | 2 decimals, thousands separator. Title: "Forecast Demand (Test Period)". |
| 4 | Card | `dashboard_data` (measure) | `[Forecast MAE]` | — | `[Forecast MAE]` | — | none | — | 2 decimals. Title: "Forecast MAE". |
| 5 | Line chart | `dashboard_data` | `order_date` (axis), `demand` (line 1), `[Rolling 30-Day Mean]` (line 2) | `order_date` (Date, continuous, daily — not the auto date hierarchy) | `demand` (Sum), `[Rolling 30-Day Mean]` | Two series via "Values" well (Demand, Rolling 30-Day Mean) | none | X-axis ascending by date | Title: "Daily Demand Trend". Y-axis label "Units". Use two distinct line colors/thicknesses so the raw daily line and the smoothed mean are visually distinguishable. |
| 6 | Line chart | `dashboard_data` | `order_date` (axis), `[Actual (Forecast Period)]` (line 1), `[Forecast Demand]`-style per-row `prediction` (line 2) | `order_date` (Date, continuous) | `actual` (Sum) and `prediction` (Sum) as two series | Two series (Actual, Forecast) | **Visual-level filter: `prediction` is not blank** (see Section F) | X-axis ascending by date | Title: "Actual vs Forecast (Test Period)". Different colors for Actual vs Forecast; consider a dashed line style for the Forecast series. |

Layout (top to bottom):
- Row 1 (y ≈ 20–140): four KPI cards side by side, each ~300×120, left-to-right in the order Total Demand → Average Daily Demand → Forecast Demand → Forecast MAE.
- Row 2 (y ≈ 160–430): Daily Demand Trend line chart, full width (≈1240×270).
- Row 3 (y ≈ 450–700): Actual vs Forecast line chart, full width (≈1240×250).

### PAGE 2 — Demand Analysis

| # | Visual type | Table | Field(s) | X-axis | Y-axis / Values | Legend | Filters | Sort | Formatting |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Line or column chart | `dashboard_data` | `month_start` (axis), `demand` (values) | `month_start` (Date, as-is — do not expand to the auto hierarchy, keep it a single continuous date level) | `demand` (Sum) | — | none | Ascending by `month_start` | Title: "Monthly Demand Trend". If using `Month Label` (Section C) for the axis label instead of raw dates, set **Sort by column → `month_start`** so labels stay chronological. |
| 2 | Line chart | `dashboard_data` | `week_start` (axis), `demand` (values) | `week_start` (Date, continuous) | `demand` (Sum) | — | none | Ascending by `week_start` | Title: "Weekly Demand Trend". |
| 3 | Column chart | `dashboard_data` | `Weekday Name` (axis), `demand` (values) | `Weekday Name` | `demand` (Average — weekday seasonality is about the typical day, not a cumulative total) | — | none | Sort by column `Weekday Number`, ascending (see Section G) | Title: "Weekday Seasonality (Average Demand)". |
| 4 | Column chart (binned/histogram) | `dashboard_data` | `demand` grouped into bins (axis), count of `demand` (values) | Binned `demand` — see steps below | Count of `demand` | — | none | Ascending by bin | Title: "Demand Distribution". |
| 5 | Table | `dashboard_data` | `order_date`, `demand` — two separate table visuals | — | — | — | Visual-level filter: **Top N**, N = 10, by `demand` — one visual descending (highest), one ascending (lowest) | By `demand` | Titles: "Top 10 Highest Demand Days" and "Top 10 Lowest Demand Days". |

**Steps for the Demand Distribution bins (visual #4):** In Report view, right-click the `demand` field in the `dashboard_data` table (Data pane) → **New group** → Group type **Bin**, Bin size **25** (produces readable ~10-unit-wide buckets across the 260–509 range confirmed in the data) → name it `Demand (bins)`. Use `Demand (bins)` on the X-axis of a column chart and `Count of demand` on Values.

**Steps for the High/Low table (visual #5):** Add a Table visual with columns `order_date`, `demand`. In the Filters pane, drag `demand` into **Filters on this visual**, set filter type to **Top N**, N = 10, "By value" = `demand` (Sum or the underlying value — since grain is one row per day this is equivalent), direction **Top** for the highest-demand table and **Bottom** for the lowest-demand table (build it as a second, separate table visual with the same fields and a Bottom-N filter).

Layout (top to bottom):
- Row 1 (y ≈ 20–260): Monthly Demand Trend (left half, ≈600×230) and Weekly Demand Trend (right half, ≈600×230), side by side.
- Row 2 (y ≈ 280–500): Weekday Seasonality (left half, ≈600×210) and Demand Distribution (right half, ≈600×210), side by side.
- Row 3 (y ≈ 520–700): Top 10 Highest Demand Days (left half, ≈600×170) and Top 10 Lowest Demand Days (right half, ≈600×170), side by side.

### PAGE 3 — Forecast & Inventory

| # | Visual type | Table | Field(s) | X-axis | Y-axis / Values | Legend | Filters | Sort | Formatting |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Table | `model_results` | `model`, `MAE`, `RMSE`, `MAPE`, `sMAPE`, `test_observations` (all as-is, unaggregated) | — | — | — | none | Ascending by `MAE` (best model first) | Title: "Model Comparison". Format `MAE`/`RMSE` to 2 decimals; format `MAPE`/`sMAPE` to 2 decimals with a literal `%` suffix (Section J) — **do not** use Power BI Percentage type on these two columns. |
| 2 | Line chart | `dashboard_data` | `order_date` (axis), `[Actual (Forecast Period)]`, `prediction` | `order_date` (Date, continuous) | `actual` and `prediction` (Sum), two series | Two series (Actual, Forecast) | **Visual-level filter: `prediction` is not blank** (Section F) | Ascending by date | Title: "Actual vs Forecast". Same series colors as Page 1's equivalent chart for visual consistency. |
| 3 | Card | `inventory_metrics` (measure) | `[Safety Stock (Card)]` | — | `[Safety Stock (Card)]` | — | none | — | 0–2 decimals (see Section J). Title: "Safety Stock". |
| 4 | Card | `inventory_metrics` (measure) | `[Reorder Point (Card)]` | — | `[Reorder Point (Card)]` | — | none | — | 0–2 decimals. Title: "Reorder Point". |
| 5 | Card | `inventory_metrics` (measure) | `[Inventory Risk (Card)]` | — | `[Inventory Risk (Card)]` | — | none | — | Text card. Title: "Inventory Risk". |

Layout (top to bottom):
- Row 1 (y ≈ 20–260): Model Comparison table, full width (≈1240×230).
- Row 2 (y ≈ 280–520): Actual vs Forecast line chart, full width (≈1240×230).
- Row 3 (y ≈ 540–700): three cards side by side (Safety Stock, Reorder Point, Inventory Risk), each ≈400×150.

Consider adding a small text box near the three inventory cards on this page with the assumption text from Section H, so the numbers are never read without their context.

---

## F. Forecast visuals must be filtered to non-blank `prediction`

`prediction` (and `actual`) are blank on 855 of the 1,004 rows — only the 149 test-period rows (2017-05-05 to 2017-09-30) carry values. Any line/area/scatter visual that plots `prediction` or the Actual-vs-Forecast comparison must have a **visual-level filter**: `prediction` **is not blank**. Without it, the line will show a long flat/blank stretch for 2015–early 2017 before the forecast series starts, which misrepresents the chart as "no forecast" rather than "forecast not applicable to this range."

To add it: select the visual → **Filters pane → Filters on this visual** → drag `prediction` in → filter type **Advanced filtering** → condition **is not blank** → Apply filter.

This applies to: Page 1 visual #6, Page 3 visual #2. It does **not** apply to the Daily Demand Trend (Page 1 visual #5), which is meant to show the full 1,004-day history of `demand` and `rolling_mean_30`.

---

## G. Sorting weekdays Monday → Sunday

Power BI sorts a text column (like a weekday name) alphabetically by default — that would order Friday, Monday, Saturday, Sunday, Thursday, Tuesday, Wednesday, which is wrong. Fix it with a "Sort by column":

1. Ensure both calculated columns from Section C exist on `dashboard_data`: `Weekday Name` (text, e.g. "Monday") and `Weekday Number` (whole number, 1 = Monday … 7 = Sunday, from `WEEKDAY(order_date, 2)`).
2. Go to **Table view**, select the `Weekday Name` column.
3. Ribbon → **Column tools → Sort by column → Weekday Number**.
4. Return to the Weekday Seasonality visual on Page 2 — it will now render Monday through Sunday in calendar order automatically, with no manual axis reordering needed.

Verified weekday averages (for your own sanity-check while building the visual; full precision not required in the dashboard, just confirming the ordering will look reasonable and not flat): Monday ≈372.85, Tuesday ≈371.52, Wednesday ≈372.22, Thursday ≈373.31, Friday ≈376.28, Saturday ≈374.65, Sunday ≈375.69.

---

## H. Inventory assumptions — planning inputs, not source-data fields

`inventory_metrics.csv` reports two input assumptions alongside its calculated outputs:

- **`lead_time_days_assumption = 7`** — a 7-day replenishment lead time.
- **`service_level_z_assumption = 1.645`** — the z-score corresponding to a **95% service level** under a normal-distribution assumption.

These two values are **planning inputs the project's inventory calculation was configured with**, not measurements pulled from a transactional source system (there is no supplier, warehouse, or lead-time log in this project — see Section L). `safety_stock` and `reorder_point` are *derived* from these assumptions plus the forecast-error statistics (`average_daily_forecast`, `forecast_error_std`), as verified at the top of this document:

- `safety_stock = z × forecast_error_std × √lead_time_days`
- `reorder_point = average_daily_forecast × lead_time_days + safety_stock`

When you present the Safety Stock / Reorder Point / Inventory Risk cards on Page 3, label them (or add a caption) stating: *"Based on a 7-day lead-time assumption and a 95% service level (z = 1.645); these are planning assumptions, not measured source data."* This keeps the dashboard from implying the 7-day lead time is an observed fact about a real supplier.

---

## I. Dashboard layout summary

All three pages use a consistent 1280×720 canvas, a single accent color for KPI/measure emphasis, and a neutral background so the line charts (the dashboard's main analytical content) stand out. Positions given in Section E per page; the intent in every case is:

- **Page 1**: KPIs on top (quick read), trends below (context), in decreasing "at a glance" priority top-to-bottom.
- **Page 2**: paired charts (monthly/weekly, weekday/distribution, high/low) side-by-side so related views are compared without scrolling.
- **Page 3**: the model comparison table first (establishes which model and why), then the forecast chart it explains, then the inventory cards it feeds into — telling the analytical story in reading order.

Use Power BI's **View → Gridlines** and **Snap to grid** while positioning visuals so the rows in Section E line up cleanly.

---

## J. Number formatting and titles

| Element | Format | Example |
|---|---|---|
| Total Demand | Whole number, thousands separator | 375,287 |
| Average Daily Demand | 2 decimals | 373.79 |
| Forecast Demand | 2 decimals, thousands separator | 52,038.21 |
| Forecast MAE | 2 decimals | 29.99 |
| `demand`, `orders` (axes/values) | Whole number, thousands separator | 355 / 168 |
| `sales` | 2 decimals, thousands separator (currency symbol optional — see Section B) | 29,379.70 |
| `MAE`, `RMSE` (model table) | 2 decimals | 29.99 / 38.17 |
| `MAPE`, `sMAPE` (model table) | 2 decimals + literal `%` suffix, **not** Percentage type | 8.51% |
| `test_observations` | Whole number | 149 |
| `demand_coefficient_variation` | Percentage type, 2 decimals | 10.49% |
| Safety Stock / Reorder Point | 0–2 decimals — these represent stock units; consider 0 decimals for an operational card ("166" / "2,611") while keeping full precision available in a tooltip | 166.14 / 2,610.88 |
| Inventory Risk | Text, no numeric formatting; consider bold, larger font | Medium |

Custom format string for `MAPE`/`sMAPE` (Format pane → Values → enter as custom format): `0.00"%"`

Page and visual titles to use verbatim (also listed inline in Section E):
- Page names: **Executive Overview**, **Demand Analysis**, **Forecast & Inventory**.
- Visual titles: Total Demand, Average Daily Demand, Forecast Demand (Test Period), Forecast MAE, Daily Demand Trend, Actual vs Forecast (Test Period) / Actual vs Forecast, Monthly Demand Trend, Weekly Demand Trend, Weekday Seasonality (Average Demand), Demand Distribution, Top 10 Highest Demand Days, Top 10 Lowest Demand Days, Model Comparison, Safety Stock, Reorder Point, Inventory Risk.

---

## K–M. Scope constraints (confirmed followed throughout this document)

- **K. No fabricated fields, values, dimensions, or metrics.** Every field named above exists verbatim in one of the three source CSVs, or is a calculated column/measure that is a direct DAX transformation of an existing column (`Weekday Name`/`Weekday Number` from `order_date`; `Demand (bins)` a native Power BI grouping of `demand`; all measures listed in Section D reference only real columns).
- **L. No fabricated product/SKU/warehouse/supplier/category slicers.** None of the three CSVs contain any such column — `dashboard_data` is a single daily aggregate series, `model_results` is one row per model, `inventory_metrics` is one summary row. No slicer of this kind appears anywhere in Section E.
- **M. Every reference value verified against the actual CSV files.** All figures in this document and in `POWER_BI_REFERENCE_VALUES.csv` were computed directly from `dashboard_data.csv`, `model_results.csv`, and `inventory_metrics.csv` with pandas, including two independent re-derivations (`Forecast MAE` against `model_results[MAE]`, and `safety_stock`/`reorder_point` against their component assumptions) that matched the source files to at least 10 significant figures.
