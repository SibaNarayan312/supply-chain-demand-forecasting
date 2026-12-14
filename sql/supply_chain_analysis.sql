-- Run after the pipeline creates data/processed/supply_chain.db.
-- SQLite CLI: sqlite3 data/processed/supply_chain.db ".read sql/supply_chain_analysis.sql"

-- Core demand KPIs
SELECT COUNT(*) AS days, SUM(demand) AS total_demand, ROUND(AVG(demand), 2) AS average_daily_demand,
       ROUND(AVG(orders), 2) AS average_daily_orders, ROUND(AVG(sales), 2) AS average_daily_sales
FROM daily_demand;

-- Monthly trend
SELECT substr(order_date, 1, 7) AS month, SUM(demand) AS total_demand,
       ROUND(AVG(demand), 2) AS average_daily_demand
FROM daily_demand GROUP BY month ORDER BY month;

-- Weekly demand, anchored to Monday
SELECT date(order_date, '-' || ((strftime('%w', order_date) + 6) % 7) || ' days') AS week_start,
       SUM(demand) AS total_demand
FROM daily_demand GROUP BY week_start ORDER BY week_start;

-- Highest and lowest single days, using ranking to retain ties.
WITH ranked AS (
  SELECT order_date, demand,
         DENSE_RANK() OVER (ORDER BY demand DESC) AS high_rank,
         DENSE_RANK() OVER (ORDER BY demand) AS low_rank
  FROM daily_demand
)
SELECT 'highest' AS period_type, order_date, demand FROM ranked WHERE high_rank = 1
UNION ALL
SELECT 'lowest', order_date, demand FROM ranked WHERE low_rank = 1;

-- Rolling seven-day demand and variability.
SELECT order_date, demand,
       ROUND(AVG(demand) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS rolling_7_day_mean,
       ROUND(AVG(demand * demand) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS rolling_7_day_mean_square
FROM daily_demand ORDER BY order_date;

-- Model performance and best forecast (lowest MAE).
SELECT model, MAE, RMSE, MAPE, sMAPE FROM model_results ORDER BY MAE;
