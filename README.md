# Supply Chain Demand Forecasting & Analytics Pipeline

I built this project to explore how historical supply-chain demand data can be transformed into meaningful forecasts and inventory planning insights.

What started as a basic demand-prediction exercise, I developed into a structured, end-to-end analytics pipeline covering data validation, ETL, exploratory data analysis, time-series feature engineering, forecasting experiments, model evaluation, inventory analytics, SQL analysis, and Power BI-ready reporting.

My main focus was not just to train a forecasting model, but to build a reproducible workflow that connects data processing, machine learning, and business decision-making.

---

## Business Problem

In supply chain operations, estimating future demand is important for making inventory and replenishment decisions. Inaccurate demand estimates can contribute to stockouts or unnecessary excess inventory.

The objective of this project is to:

- Analyse historical daily demand patterns.
- Forecast future demand using time-series approaches.
- Compare forecasting models using appropriate evaluation metrics.
- Estimate safety stock and reorder points using configurable assumptions.
- Prepare structured outputs for SQL analysis and business intelligence reporting.

The project works with aggregate daily demand rather than individual products or warehouses. Therefore, it does not claim SKU-level, supplier-level, warehouse-level, or actual inventory-on-hand analysis.

## Dataset

I worked with daily aggregate demand data derived from the publicly available [DataCo Smart Supply Chain dataset](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis), originally accessed through Hugging Face (`alalfi/SupplyChainDataset`).

The raw project input is preserved at:

`data/raw/daily_demand.csv`

**Dataset characteristics:**

| Attribute | Details |
|---|---|
| Total observations | 1,004 |
| Start date | 2015-01-01 |
| End date | 2017-09-30 |
| Frequency | Daily |
| Target variable | `demand` |
| Other columns | `order_date`, `orders`, `sales` |

The initial data validation identified:

- 0 missing values
- 0 duplicate rows
- 0 duplicate dates
- 0 date continuity breaks
- 0 non-positive demand values

## Project Architecture

I organized the project as a modular pipeline so that each stage could be executed, maintained, and tested independently.

```text
                 Raw Demand Dataset
                         |
                         v
               Data Validation & Cleaning
                         |
                         v
                 Processed Data
                         |
                         v
                Exploratory Data Analysis
                         |
                         v
                Time-Series Preparation
                         |
                         v
                 Feature Engineering
                         |
                         v
              Chronological Data Splitting
                         |
                         v
                 Forecasting Models
                         |
                         v
                Model Evaluation
                         |
                         v
                 Model Comparison
                         |
                         v
                 Demand Forecasting
                         |
                         v
                 Inventory Analytics
                         |
              +----------+----------+
              |          |          |
              v          v          v
            SQLite     Reports   Power BI Data
```

## What I Implemented

I divided the implementation into reusable Python modules instead of keeping the complete workflow in a single notebook.

| Component | Implementation |
|---|---|
| Data cleaning | Built reusable functions for data loading, cleaning, and validation. |
| Feature engineering | Created historical lag and shifted rolling demand features. |
| Forecasting | Implemented four forecasting approaches and a common forecasting workflow. |
| Evaluation | Implemented MAE, RMSE, MAPE, and sMAPE calculations. |
| Inventory analytics | Developed safety-stock and reorder-point calculations. |
| Pipeline orchestration | Connected the individual modules into an executable end-to-end pipeline. |
| SQL integration | Created a SQLite database, schema, and analytical queries. |
| Testing | Added automated tests for data processing, features, evaluation, and pipeline outputs. |
| Reporting | Generated model results, inventory metrics, and Power BI-ready datasets. |

## Technology Stack

| Technology | How I used it |
|---|---|
| Python | Main programming language for the complete pipeline |
| Pandas & NumPy | Data manipulation, cleaning, and feature engineering |
| Scikit-learn | Ridge regression and machine learning evaluation utilities |
| Matplotlib | Exploratory data analysis and visualization |
| SQLite | Structured storage of processed data |
| SQL | Analytical queries, aggregations, and data exploration |
| Jupyter Notebook | EDA, experimentation, and methodology demonstrations |
| Power BI | Prepared datasets and reporting structure for dashboard development |
| Git & GitHub | Version control and project documentation |

## End-to-End Methodology

### 1. Data Cleaning and Validation

I implemented validation checks before using the data for analysis and forecasting.

The pipeline checks:

- Missing values and duplicate records.
- Duplicate dates.
- Date formatting and data types.
- Non-positive demand values.
- Missing dates in the daily time series.

The validation results confirmed that the 1,004 daily observations were continuous and contained no missing or duplicate records.

### 2. Exploratory Data Analysis

After validating the data, I explored the demand series to understand its behaviour.

My EDA included:

- Daily demand trends.
- Rolling demand averages.
- Historical demand variability.
- Lag relationships.
- Demand distribution.
- Weekly patterns.

The purpose was to understand the characteristics of the demand series before choosing forecasting approaches.

### 3. Time-Series Preparation

Since this is a time-series problem, I preserved the chronological order of observations instead of randomly shuffling the data.

I divided the dataset into three parts:

| Dataset | Observations |
|---|---:|
| Training | 693 |
| Validation | 148 |
| Testing | 149 |
| **Total** | **1,004** |

This allowed the models to learn from historical observations and be evaluated on later observations.

### 4. Feature Engineering

I created historical demand features to provide additional information to the forecasting models.

**Lag features:**

- Lag 1: Demand from the previous day.
- Lag 7: Demand from seven days earlier.
- Lag 14: Demand from fourteen days earlier.

**Rolling features:**

- Shifted rolling 7-day demand statistics.

An important part of my implementation was preventing data leakage. I shifted rolling calculations so that the features used only historical information available before the prediction date.

I also excluded `orders` and `sales` from the forecasting features because their future values could not be assumed to be available at prediction time.

### 5. Forecasting Model Experiments

I implemented and compared four forecasting approaches.

**Naive Forecast (Lag 1)**

Uses the previous day's demand as the next prediction. I used this as a simple baseline.

**Seasonal Naive Forecast (Lag 7)**

Uses demand from seven days earlier to evaluate whether a weekly repetition baseline could improve forecasting performance.

**Ridge Regression**

Uses historical lag and rolling features to predict demand. Ridge regression applies L2 regularization to help control model complexity.

**Simple Exponential Smoothing**

A classical time-series forecasting method that estimates the underlying demand level while assigning greater importance to recent observations.

I compared these approaches to understand whether a simple baseline, feature-based regression, or classical smoothing model performed better on this dataset.

### 6. Model Evaluation

I evaluated the models on the same held-out test period of 149 observations.

The evaluation metrics were:

- **MAE (Mean Absolute Error):** Measures the average absolute difference between actual and predicted demand.
- **RMSE (Root Mean Squared Error):** Penalizes larger prediction errors more heavily.
- **MAPE (Mean Absolute Percentage Error):** Measures average absolute percentage error.
- **sMAPE (Symmetric Mean Absolute Percentage Error):** Provides a symmetric percentage-based error measure.

### Held-Out Model Results

| Model | MAE | RMSE | MAPE | sMAPE |
|---|---:|---:|---:|---:|
| **Simple Exponential Smoothing** | **30.00** | **38.17** | **8.51%** | **8.51%** |
| Ridge Regression | 38.09 | 46.02 | 11.48% | 10.67% |
| Naive (Lag 1) | 40.34 | 52.63 | 11.53% | 11.40% |
| Seasonal Naive (Lag 7) | 42.87 | 53.94 | 12.34% | 12.12% |

Simple Exponential Smoothing achieved the lowest MAE among the four evaluated models.

Its validation-selected smoothing parameter (alpha) was 0.05.

Based on the experimental results, Simple Exponential Smoothing was the best-performing approach in this comparison.

An MAE of approximately 30 means that the forecast differed from actual demand by around 30 demand units on average during the test period.

## Inventory Analytics

After the forecasting experiments, I extended the project to inventory planning.

I implemented calculations for:

- Average forecast demand.
- Demand variability.
- Safety stock.
- Reorder point.
- Inventory risk classification.

Since the dataset does not provide actual operational lead-time or service-level information, I used configurable planning assumptions:

| Parameter | Assumption |
|---|---:|
| Lead time | 7 days |
| Service level | 95% |
| Service-level z-score | 1.645 |

**Illustrative inventory results:**

| Metric | Result |
|---|---:|
| Average forecast demand | 349.25 units/day |
| Safety stock | 166.14 units |
| Reorder point | 2,610.88 units |
| Demand coefficient of variation | 0.105 |
| Inventory risk classification | Medium |

These are planning estimates based on the stated assumptions, not actual inventory positions or company replenishment policies.

## SQL Analytics and Power BI

I integrated SQLite into the project to store processed data and support structured analytical queries.

I created:

- A SQLite database.
- SQL schema definitions.
- Analytical SQL queries.
- Power BI-ready reporting datasets.

The reporting dataset supports analysis of:

- Daily actual demand.
- Rolling demand averages.
- Actual versus forecast demand.
- Model evaluation results.
- Inventory planning metrics.

**Power BI resources:**

- [Dashboard Data](dashboard/dashboard_data.csv)
- [Power BI Guide](dashboard/POWER_BI_GUIDE.md)
- [Implementation Guide](dashboard/POWER_BI_IMPLEMENTATION.md)

The Power BI dataset and documentation are prepared for dashboard development.

## Project Structure

```text
supply-chain-demand-forecasting/
│
├── data/
│   ├── raw/
│   │   └── daily_demand.csv
│   └── processed/
│       ├── daily_demand_processed.csv
│       └── supply_chain.db
│
├── src/
│   ├── __init__.py
│   ├── data_cleaning.py
│   ├── feature_engineering.py
│   ├── forecasting.py
│   ├── evaluation.py
│   ├── inventory.py
│   └── pipeline.py
│
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_feature_engineering.ipynb
│   └── 03_demand_forecasting.ipynb
│
├── sql/
│   ├── schema.sql
│   └── supply_chain_analysis.sql
│
├── dashboard/
│   ├── dashboard_data.csv
│   ├── POWER_BI_GUIDE.md
│   ├── POWER_BI_IMPLEMENTATION.md
│   └── POWER_BI_REFERENCE_VALUES.csv
│
├── reports/
│   ├── data_quality_report.json
│   ├── model_results.csv
│   └── inventory_metrics.csv
│
├── tests/
│   └── test_pipeline.py
│
├── requirements.txt
├── README.md
└── LICENSE
```

## Setup and Execution

### 1. Clone the repository

```bash
git clone https://github.com/SibaNarayan312/supply-chain-demand-forecasting.git

cd supply-chain-demand-forecasting
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the complete pipeline

```bash
python -m src.pipeline
```

### 6. Run automated tests

```bash
python -m unittest discover -s tests -v
```

The project passed all 6 automated tests during local validation.

### 7. Explore the notebooks

```bash
jupyter notebook notebooks/01_eda.ipynb
```

### 8. Query the SQLite database

Run the pipeline first to generate the database, then execute:

```bash
sqlite3 data/processed/supply_chain.db ".read sql/supply_chain_analysis.sql"
```

## Challenges and Learnings

While developing this project, I worked through several important challenges:

- **Preventing data leakage:** Ensuring rolling statistics and lag features used only historical information available at prediction time.
- **Time-series evaluation:** Understanding why random train-test splitting is inappropriate for forecasting and implementing chronological splitting.
- **Model selection:** Comparing simple baselines with regression and exponential smoothing instead of assuming that a more complex model would perform better.
- **Business interpretation:** Connecting forecast errors to inventory planning calculations while clearly documenting assumptions.
- **Reproducible development:** Moving from notebook-based experimentation to modular Python code with automated tests.

This project helped me understand that forecasting is not just about achieving a low prediction error. Data quality, evaluation methodology, reproducibility, and business interpretation are equally important.

## Limitations and Future Improvements

The current implementation has a few limitations:

- The dataset contains aggregate daily demand rather than product- or warehouse-level demand.
- Actual inventory-on-hand, stockout, supplier, promotion, and lead-time data are unavailable.
- Inventory calculations rely on configurable assumptions.
- Forecast evaluation uses one-step-ahead backtesting rather than a deployed multi-step production forecasting service.

For future improvements, I would like to:

- Extend the analysis to SKU- and warehouse-level forecasting.
- Incorporate actual lead-time and inventory-position data.
- Add external demand drivers such as promotions and relevant seasonal variables.
- Evaluate additional forecasting algorithms.
- Implement rolling-origin cross-validation.
- Complete and publish an interactive Power BI dashboard.

## Attribution

This repository began as a public beginner-level demand-prediction project built using DataCo Smart Supply Chain data.

Original dataset: [DataCo Smart Supply Chain for Big Data Analysis](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)

The original source attribution is preserved. I rebuilt and extended the engineering workflow, data validation, feature engineering, forecasting experiments, evaluation, inventory analytics, SQL integration, testing, and documentation for this portfolio version.

---

**Built by Siba Narayan Sahoo**

[GitHub](https://github.com/SibaNarayan312) | [LinkedIn](https://www.linkedin.com/in/siba-narayan-sahoo-40793828b)