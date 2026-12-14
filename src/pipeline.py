"""Command-line orchestration for the reproducible supply-chain pipeline."""
from pathlib import Path
import json
import sqlite3
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data_cleaning import load_raw_data, validate_data, clean_data
from src.feature_engineering import build_features, chronological_split
from src.forecasting import forecast_all
from src.evaluation import model_comparison
from src.inventory import inventory_metrics


def run_pipeline(root: Path = ROOT) -> dict:
    raw_path = root / "data" / "raw" / "daily_demand.csv"
    processed_path = root / "data" / "processed" / "daily_demand_processed.csv"
    dashboard_path = root / "dashboard" / "dashboard_data.csv"
    raw = load_raw_data(raw_path)
    validation = validate_data(raw)
    clean, cleaning = clean_data(raw)
    featured = build_features(clean)
    train, validation_set, test = chronological_split(featured)
    predictions, settings = forecast_all(train, validation_set, test)
    results = model_comparison(predictions)
    best_model = results.iloc[0]["model"]
    best_predictions = predictions.loc[predictions["model"] == best_model].copy()
    inventory = inventory_metrics(best_predictions)
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(processed_path, index=False)
    results.to_csv(root / "reports" / "model_results.csv", index=False)
    inventory.to_csv(root / "reports" / "inventory_metrics.csv", index=False)
    dashboard = clean.merge(best_predictions[["order_date", "actual", "prediction"]], on="order_date", how="left")
    dashboard["best_model"] = best_model
    dashboard["rolling_mean_30"] = dashboard["demand"].rolling(30, min_periods=1).mean()
    dashboard["month_start"] = dashboard["order_date"].dt.to_period("M").dt.to_timestamp()
    dashboard["week_start"] = dashboard["order_date"] - pd.to_timedelta(dashboard["order_date"].dt.dayofweek, unit="D")
    dashboard.to_csv(dashboard_path, index=False)
    with sqlite3.connect(root / "data" / "processed" / "supply_chain.db") as connection:
        for table in ("daily_demand", "forecast_predictions", "model_results", "inventory_metrics"):
            connection.execute(f"DROP TABLE IF EXISTS {table}")
        connection.executescript((root / "sql" / "schema.sql").read_text(encoding="utf-8"))
        database_demand = clean.copy()
        database_predictions = predictions.copy()
        for frame in (database_demand, database_predictions):
            frame["order_date"] = pd.to_datetime(frame["order_date"]).dt.strftime("%Y-%m-%d")
        database_demand.to_sql("daily_demand", connection, if_exists="append", index=False)
        database_predictions.to_sql("forecast_predictions", connection, if_exists="append", index=False)
        results.to_sql("model_results", connection, if_exists="append", index=False)
        inventory.to_sql("inventory_metrics", connection, if_exists="append", index=False)
    report = {**validation, **cleaning, **settings, "best_model": best_model, "feature_rows": len(featured), "test_rows": len(test)}
    (root / "reports" / "data_quality_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return {"results": results, "inventory": inventory, "report": report, "predictions": predictions}


if __name__ == "__main__":
    outcome = run_pipeline()
    print(outcome["results"].to_string(index=False))
