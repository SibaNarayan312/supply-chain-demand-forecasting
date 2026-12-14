"""Configurable inventory calculations based on forecast and forecast residuals."""
import numpy as np
import pandas as pd


def inventory_metrics(predictions: pd.DataFrame, lead_time_days=7, service_level_z=1.645) -> pd.DataFrame:
    """Calculate safety stock and reorder point; assumptions are caller-configured."""
    frame = predictions.copy()
    residual_std = frame["actual"].sub(frame["prediction"]).std(ddof=1)
    average_daily_forecast = frame["prediction"].mean()
    safety_stock = service_level_z * residual_std * np.sqrt(lead_time_days)
    reorder_point = average_daily_forecast * lead_time_days + safety_stock
    cv = frame["actual"].std(ddof=1) / frame["actual"].mean()
    risk = "High" if cv >= 0.25 else "Medium" if cv >= 0.10 else "Low"
    return pd.DataFrame([{
        "lead_time_days_assumption": lead_time_days,
        "service_level_z_assumption": service_level_z,
        "average_daily_forecast": average_daily_forecast,
        "forecast_error_std": residual_std,
        "safety_stock": safety_stock,
        "reorder_point": reorder_point,
        "demand_coefficient_variation": cv,
        "inventory_risk": risk,
    }])
