"""Forecast metrics with safe handling of zero actual values."""
import numpy as np
import pandas as pd


def forecast_metrics(actual, predicted) -> dict:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    error = actual - predicted
    non_zero = actual != 0
    return {
        "MAE": float(np.mean(np.abs(error))),
        "RMSE": float(np.sqrt(np.mean(error ** 2))),
        "MAPE": float(np.mean(np.abs(error[non_zero] / actual[non_zero])) * 100) if non_zero.any() else np.nan,
        "sMAPE": float(np.mean(200 * np.abs(error) / (np.abs(actual) + np.abs(predicted))) ),
    }


def model_comparison(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for model, subset in predictions.groupby("model", sort=False):
        rows.append({"model": model, **forecast_metrics(subset["actual"], subset["prediction"]), "test_observations": len(subset)})
    return pd.DataFrame(rows).sort_values("MAE").reset_index(drop=True)
