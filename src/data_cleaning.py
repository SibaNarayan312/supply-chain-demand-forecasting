"""Load, validate, and clean the daily demand extract."""
from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = {"order_date", "demand", "orders", "sales"}


def load_raw_data(path: str | Path) -> pd.DataFrame:
    """Read the immutable daily aggregate source data."""
    return pd.read_csv(path)


def validate_data(frame: pd.DataFrame) -> dict:
    """Return validation findings and raise for schema/value violations."""
    missing_columns = REQUIRED_COLUMNS - set(frame.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")
    parsed_dates = pd.to_datetime(frame["order_date"], errors="coerce")
    numeric = frame[["demand", "orders", "sales"]].apply(pd.to_numeric, errors="coerce")
    findings = {
        "rows_input": len(frame),
        "missing_by_column": frame.isna().sum().to_dict(),
        "invalid_dates": int(parsed_dates.isna().sum()),
        "invalid_numeric_values": int(numeric.isna().sum().sum()),
        "duplicate_rows": int(frame.duplicated().sum()),
        "duplicate_dates": int(parsed_dates.duplicated().sum()),
        "non_positive_demand": int((numeric["demand"] <= 0).sum()),
    }
    if findings["invalid_dates"] or findings["invalid_numeric_values"]:
        raise ValueError("Dates and demand measures must be parseable.")
    if findings["duplicate_dates"]:
        raise ValueError("One daily record per order_date is required.")
    if findings["non_positive_demand"]:
        raise ValueError("Demand must be positive.")
    return findings


def clean_data(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Standardize types, order time, and report daily continuity."""
    data = frame.copy()
    data["order_date"] = pd.to_datetime(data["order_date"], errors="raise")
    for column in ("demand", "orders", "sales"):
        data[column] = pd.to_numeric(data[column], errors="raise")
    data = data.drop_duplicates().sort_values("order_date").reset_index(drop=True)
    spacing = data["order_date"].diff().dt.days
    gaps = int((spacing.notna() & spacing.ne(1)).sum())
    report = {
        "rows_output": len(data),
        "date_min": data["order_date"].min().date().isoformat(),
        "date_max": data["order_date"].max().date().isoformat(),
        "date_continuity_gaps": gaps,
    }
    if gaps:
        raise ValueError("Daily continuity check failed; do not impute demand silently.")
    return data, report
