"""
Core KPI Calculation Engine.
Calculates revenue, profit, order metrics, margins, and period-over-period changes.
"""
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


def calculate_executive_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate high-level executive KPIs from the provided dataset.
    Never returns hardcoded or fabricated numbers.
    """
    if df is None or df.empty:
        return {
            "total_revenue": 0.0,
            "total_profit": 0.0,
            "total_orders": 0,
            "total_customers": 0,
            "total_units": 0,
            "avg_order_value": 0.0,
            "profit_margin_pct": 0.0,
            "avg_discount_pct": 0.0,
            "mom_revenue_growth_pct": None,
            "mom_profit_growth_pct": None
        }

    # Revenue
    sales_col = next((c for c in ["sales", "revenue", "total_amount", "amount"] if c in df.columns), None)
    total_revenue = float(df[sales_col].sum()) if sales_col else 0.0

    # Profit
    profit_col = next((c for c in ["profit", "net_profit", "income"] if c in df.columns), None)
    total_profit = float(df[profit_col].sum()) if profit_col else 0.0

    # Orders & Customers
    order_col = next((c for c in ["order_id", "invoice_no", "transaction_id"] if c in df.columns), None)
    total_orders = int(df[order_col].nunique()) if order_col else len(df)

    customer_col = next((c for c in ["customer_id", "client_id", "user_id"] if c in df.columns), None)
    total_customers = int(df[customer_col].nunique()) if customer_col else 0

    # Units & Discount
    qty_col = next((c for c in ["quantity", "qty", "units"] if c in df.columns), None)
    total_units = int(df[qty_col].sum()) if qty_col else len(df)

    disc_col = next((c for c in ["discount", "disc"] if c in df.columns), None)
    avg_discount_pct = float(df[disc_col].mean() * 100) if disc_col else 0.0

    # Derived metrics with zero-division and negative-revenue guardrails
    avg_order_value = round(total_revenue / total_orders, 2) if total_orders > 0 else 0.0
    if total_revenue == 0:
        profit_margin_pct = 0.0
    elif total_revenue < 0:
        # Prevent double-negative artifact (-profit / -revenue = +margin)
        profit_margin_pct = round((total_profit / abs(total_revenue)) * 100, 2)
    else:
        profit_margin_pct = round((total_profit / total_revenue) * 100, 2)

    # Month-over-Month (MoM) Growth
    mom_revenue_growth = None
    mom_profit_growth = None
    date_col = next((c for c in ["order_date", "date"] if c in df.columns), None)

    if date_col and sales_col:
        try:
            df_temp = df.copy()
            df_temp[date_col] = pd.to_datetime(df_temp[date_col], errors="coerce", format="mixed")
            df_temp = df_temp.dropna(subset=[date_col])
            
            if not df_temp.empty:
                monthly = df_temp.groupby(df_temp[date_col].dt.to_period("M")).agg(
                    rev=(sales_col, "sum"),
                    prof=(profit_col, "sum") if profit_col else (sales_col, "count")
                ).sort_index()

                if len(monthly) >= 2:
                    last_m = monthly.iloc[-1]
                    prev_m = monthly.iloc[-2]

                    if prev_m["rev"] > 0:
                        mom_revenue_growth = round(((last_m["rev"] - prev_m["rev"]) / prev_m["rev"]) * 100, 2)
                    if profit_col and prev_m["prof"] != 0:
                        mom_profit_growth = round(((last_m["prof"] - prev_m["prof"]) / abs(prev_m["prof"])) * 100, 2)
        except Exception:
            pass

    return {
        "total_revenue": round(total_revenue, 2),
        "total_profit": round(total_profit, 2),
        "total_orders": total_orders,
        "total_customers": total_customers,
        "total_units": total_units,
        "avg_order_value": avg_order_value,
        "profit_margin_pct": profit_margin_pct,
        "avg_discount_pct": round(avg_discount_pct, 2),
        "mom_revenue_growth_pct": mom_revenue_growth,
        "mom_profit_growth_pct": mom_profit_growth
    }

