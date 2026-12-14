-- SQLite tables are materialized by `python -m src.pipeline`.
-- This schema documents the resulting analytical database.
CREATE TABLE daily_demand (
  order_date TEXT PRIMARY KEY,
  demand INTEGER NOT NULL CHECK (demand > 0),
  orders INTEGER NOT NULL,
  sales REAL NOT NULL
);
CREATE TABLE forecast_predictions (
  order_date TEXT NOT NULL,
  actual REAL NOT NULL,
  prediction REAL NOT NULL,
  model TEXT NOT NULL
);
CREATE TABLE model_results (
  model TEXT NOT NULL,
  MAE REAL NOT NULL, RMSE REAL NOT NULL, MAPE REAL NOT NULL, sMAPE REAL NOT NULL,
  test_observations INTEGER NOT NULL
);
CREATE TABLE inventory_metrics (
  lead_time_days_assumption INTEGER NOT NULL,
  service_level_z_assumption REAL NOT NULL,
  average_daily_forecast REAL NOT NULL,
  forecast_error_std REAL NOT NULL,
  safety_stock REAL NOT NULL,
  reorder_point REAL NOT NULL,
  demand_coefficient_variation REAL NOT NULL,
  inventory_risk TEXT NOT NULL
);
