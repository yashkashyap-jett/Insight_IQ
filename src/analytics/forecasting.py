"""
Sales Forecasting Engine.
Implements an explainable, backtested time-series forecasting baseline with seasonal adjustment and confidence intervals.
"""
from typing import Dict, Any, Tuple, Optional
import pandas as pd
import numpy as np


def prepare_monthly_series(df: pd.DataFrame) -> Optional[pd.Series]:
    """
    Extract and aggregate monthly sales series from the dataset.
    """
    date_col = next((c for c in ["order_date", "date"] if c in df.columns), None)
    sales_col = next((c for c in ["sales", "revenue", "amount"] if c in df.columns), None)

    if not date_col or not sales_col or df.empty:
        return None

    df_clean = df.copy()
    df_clean[date_col] = pd.to_datetime(df_clean[date_col], errors="coerce")
    df_clean = df_clean.dropna(subset=[date_col, sales_col])

    if df_clean.empty:
        return None

    # Resample to monthly start (MS), retaining only active months that have transaction records
    monthly = df_clean.set_index(date_col).resample("MS")[sales_col].sum()
    actual_periods = set(df_clean[date_col].dt.to_period("M"))
    monthly = monthly[[d.to_period("M") in actual_periods for d in monthly.index]]
    return monthly


def forecast_next_3_months(
    df: pd.DataFrame,
    forecast_horizon: int = 3
) -> Tuple[Optional[pd.DataFrame], Dict[str, Any]]:
    """
    Generate an explainable 3-month sales forecast with backtested error metrics and confidence bounds.
    Returns (forecast_df, model_diagnostics).
    """
    series = prepare_monthly_series(df)
    if series is None or len(series) < 4:
        return None, {
            "error": "Insufficient historical data for forecasting. At least 4 distinct months of sales are required.",
            "available_months": len(series) if series is not None else 0
        }

    n_obs = len(series)
    dates = series.index
    values = series.values.astype(float)

    # 1. Backtesting on holdout set (last 2 or 3 months)
    test_size = min(3, max(1, n_obs // 4))
    train_vals = values[:-test_size]
    test_vals = values[-test_size:]

    # Fit linear trend on train: y = a + b * t
    t_train = np.arange(len(train_vals))
    slope_train, intercept_train = np.polyfit(t_train, train_vals, 1)

    # Evaluate on test
    t_test = np.arange(len(train_vals), len(train_vals) + len(test_vals))
    pred_test = intercept_train + slope_train * t_test

    mae = float(np.mean(np.abs(test_vals - pred_test)))
    rmse = float(np.sqrt(np.mean((test_vals - pred_test) ** 2)))
    # Avoid zero division in MAPE and use absolute values for negative actuals
    non_zero_test = test_vals[test_vals != 0]
    non_zero_pred = pred_test[test_vals != 0]
    mape = float(np.mean(np.abs((non_zero_test - non_zero_pred) / np.abs(non_zero_test))) * 100) if len(non_zero_test) > 0 else 0.0

    # 2. Fit Full Model on all available data
    t_full = np.arange(n_obs)
    slope, intercept = np.polyfit(t_full, values, 1)
    fitted_vals = intercept + slope * t_full
    residuals = values - fitted_vals
    residual_std = float(np.std(residuals, ddof=1)) if n_obs > 2 else float(np.std(residuals))

    # 3. Monthly Seasonality Index (if at least 12 months present)
    has_seasonality = n_obs >= 12
    seasonal_factors = np.ones(12)
    if has_seasonality:
        month_numbers = np.array([d.month for d in dates])
        ratios = values / np.maximum(fitted_vals, 1.0)
        for m in range(1, 13):
            m_ratios = ratios[month_numbers == m]
            if len(m_ratios) > 0:
                seasonal_factors[m - 1] = np.mean(m_ratios)
        # Normalize so average factor is 1.0
        seasonal_factors = seasonal_factors / np.mean(seasonal_factors)

    # 4. Generate Future Forecast
    future_dates = [dates[-1] + pd.DateOffset(months=i) for i in range(1, forecast_horizon + 1)]
    future_t = np.arange(n_obs, n_obs + forecast_horizon)
    baseline_trend = intercept + slope * future_t

    future_preds = []
    lower_bounds = []
    upper_bounds = []

    for i, t_val in enumerate(future_t):
        f_date = future_dates[i]
        trend_val = baseline_trend[i]
        
        # Apply seasonality if applicable
        if has_seasonality:
            s_factor = seasonal_factors[f_date.month - 1]
            pred_val = trend_val * s_factor
        else:
            pred_val = trend_val

        # Ensure forecast is non-negative
        pred_val = max(0.0, float(pred_val))
        
        # 80% confidence interval: z = 1.28
        # Uncertainty widens with step horizon
        step_uncertainty = residual_std * np.sqrt(1 + (1 / n_obs) + ((i + 1) * 0.15))
        lower = max(0.0, pred_val - (1.28 * step_uncertainty))
        upper = pred_val + (1.28 * step_uncertainty)

        future_preds.append(round(pred_val, 2))
        lower_bounds.append(round(lower, 2))
        upper_bounds.append(round(upper, 2))

    # Combine into a unified historical + forecast DataFrame
    records = []
    for d, val in zip(dates, values):
        records.append({
            "date": d.strftime("%Y-%m-%d"),
            "period": d.strftime("%b %Y"),
            "actual_sales": round(float(val), 2),
            "forecast_sales": None,
            "lower_bound": None,
            "upper_bound": None,
            "is_forecast": False
        })

    for d, p, l, u in zip(future_dates, future_preds, lower_bounds, upper_bounds):
        records.append({
            "date": d.strftime("%Y-%m-%d"),
            "period": d.strftime("%b %Y"),
            "actual_sales": None,
            "forecast_sales": p,
            "lower_bound": l,
            "upper_bound": u,
            "is_forecast": True
        })

    forecast_df = pd.DataFrame(records)

    diagnostics = {
        "model_name": "Decomposed Linear Trend + Multiplicative Seasonality" if has_seasonality else "Linear Trend Regression",
        "historical_months_count": n_obs,
        "backtest_holdout_months": test_size,
        "backtest_mae": round(mae, 2),
        "backtest_rmse": round(rmse, 2),
        "backtest_mape_pct": round(mape, 2),
        "monthly_trend_slope": round(float(slope), 2),
        "trend_direction": "Positive / Growing" if slope > 0 else "Negative / Contracting",
        "has_seasonal_adjustment": has_seasonality,
        "limitations": [
            "Model relies on historical run-rate and does not capture unexpected macro events.",
            "Exogenous variables such as ad spend, product stockouts, and discounts are not modeled.",
            "Short historical horizons (<12 months) limit seasonal confidence."
        ]
    }

    return forecast_df, diagnostics

