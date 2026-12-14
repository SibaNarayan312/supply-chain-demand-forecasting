"""Chronological baseline, exponential-smoothing, and ridge forecasting models."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from .feature_engineering import FEATURE_COLUMNS


def _exp_smoothing_predictions(actual, alpha, initial_level):
    level = float(initial_level)
    predictions = []
    for value in actual:
        predictions.append(level)
        level = alpha * float(value) + (1 - alpha) * level
    return np.asarray(predictions)


def choose_alpha(train: pd.DataFrame, validation: pd.DataFrame) -> float:
    """Pick SES alpha on validation MAE only, retaining the test set untouched."""
    best_alpha, best_mae = None, float("inf")
    for alpha in np.arange(0.05, 1.0, 0.05):
        pred = _exp_smoothing_predictions(validation["demand"], alpha, train["demand"].iloc[-1])
        mae = np.mean(np.abs(validation["demand"].to_numpy() - pred))
        if mae < best_mae:
            best_alpha, best_mae = float(alpha), float(mae)
    return best_alpha


def forecast_all(train: pd.DataFrame, validation: pd.DataFrame, test: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Fit without test-target access; emit one-step-ahead test forecasts."""
    alpha = choose_alpha(train, validation)
    fit_data = pd.concat([train, validation], ignore_index=True)
    model = Ridge(alpha=10.0).fit(fit_data[FEATURE_COLUMNS], fit_data["demand"])
    actual = test["demand"].to_numpy()
    methods = {
        "Naive (lag 1)": test["lag_1"].to_numpy(),
        "Seasonal naive (lag 7)": test["lag_7"].to_numpy(),
        "Simple exponential smoothing": _exp_smoothing_predictions(actual, alpha, fit_data["demand"].iloc[-1]),
        "Ridge regression": model.predict(test[FEATURE_COLUMNS]),
    }
    rows = []
    for name, prediction in methods.items():
        rows.append(pd.DataFrame({"order_date": test["order_date"].to_numpy(), "actual": actual, "prediction": prediction, "model": name}))
    return pd.concat(rows, ignore_index=True), {"ses_alpha": alpha}
