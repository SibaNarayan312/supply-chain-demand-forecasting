# Power BI guide

Load `dashboard_data.csv` as the fact table and set `order_date` to Date. The CSV has daily actual demand, orders, sales, a 30-day rolling mean, and out-of-sample forecast fields populated only for the test period. Load `../reports/model_results.csv` and `../reports/inventory_metrics.csv` as supporting tables.

Recommended measures:

```DAX
Total Demand = SUM(dashboard_data[demand])
Average Daily Demand = AVERAGE(dashboard_data[demand])
Forecast Demand = SUM(dashboard_data[prediction])
Forecast MAE = AVERAGEX(FILTER(dashboard_data, NOT ISBLANK(dashboard_data[prediction])), ABS(dashboard_data[actual] - dashboard_data[prediction]))
```

Build three pages:

1. **Executive Overview** — KPI cards for total/average demand, forecast demand, and forecast MAE; daily demand line with 30-day mean; actual-versus-forecast line filtered to nonblank forecasts.
2. **Demand Analysis** — month and week trends, weekday seasonality, demand distribution, and high/low daily demand table.
3. **Forecast & Inventory** — model-results table, actual-versus-forecast line, and inventory-metrics cards for safety stock, reorder point, and risk. These inventory figures use the documented seven-day lead-time and 95% service-level assumptions, not fields supplied by the source.

Keep the forecast visual filtered to rows where `prediction` is not blank. No product, warehouse, supplier, or SKU slicers are appropriate: the source is already one daily aggregate series.
