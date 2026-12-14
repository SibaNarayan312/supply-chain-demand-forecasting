"""Leakage-safe features derived only from information before each target day."""
import pandas as pd

FEATURE_COLUMNS = [
    "lag_1", "lag_7", "lag_14", "rolling_mean_7", "rolling_std_7",
    "day_of_week", "month", "quarter", "is_weekend",
]


def build_features(data: pd.DataFrame) -> pd.DataFrame:
    """Create calendar and strictly shifted demand-history features."""
    frame = data.copy().sort_values("order_date").reset_index(drop=True)
    date = frame["order_date"]
    frame["day_of_week"] = date.dt.dayofweek
    frame["month"] = date.dt.month
    frame["quarter"] = date.dt.quarter
    frame["is_weekend"] = (date.dt.dayofweek >= 5).astype(int)
    for lag in (1, 7, 14):
        frame[f"lag_{lag}"] = frame["demand"].shift(lag)
    history = frame["demand"].shift(1)
    frame["rolling_mean_7"] = history.rolling(7, min_periods=7).mean()
    frame["rolling_std_7"] = history.rolling(7, min_periods=7).std()
    return frame.dropna(subset=FEATURE_COLUMNS).reset_index(drop=True)


def chronological_split(data: pd.DataFrame, train_fraction=0.70, validation_fraction=0.15):
    """Split ordered data into non-overlapping train, validation, and test sets."""
    if not data["order_date"].is_monotonic_increasing:
        raise ValueError("Data must be chronological before splitting.")
    train_end = int(len(data) * train_fraction)
    validation_end = train_end + int(len(data) * validation_fraction)
    return data.iloc[:train_end].copy(), data.iloc[train_end:validation_end].copy(), data.iloc[validation_end:].copy()
