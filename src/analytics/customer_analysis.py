"""
Customer Analytics & Segmentation Engine.
Calculates RFM (Recency, Frequency, Monetary) metrics, segment tiers, and customer lifetime distributions.
"""
from typing import Dict, Any, Tuple
import pandas as pd
import numpy as np


def compute_rfm_segmentation(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Compute RFM scores and customer segment labels.
    - Recency: Days since last order relative to the dataset snapshot date.
    - Frequency: Total distinct orders placed by the customer.
    - Monetary: Total net spend by the customer.
    Returns (rfm_df, segment_summary).
    """
    if df is None or df.empty:
        return pd.DataFrame(), {}

    cust_col = next((c for c in ["customer_id", "customer_name", "client_id"] if c in df.columns), None)
    date_col = next((c for c in ["order_date", "date"] if c in df.columns), None)
    order_col = next((c for c in ["order_id", "invoice_no"] if c in df.columns), None)
    sales_col = next((c for c in ["sales", "revenue", "amount"] if c in df.columns), None)

    if not cust_col or not sales_col:
        return pd.DataFrame(), {}

    df_clean = df.copy()
    if date_col:
        df_clean[date_col] = pd.to_datetime(df_clean[date_col], errors="coerce", format="mixed")
        max_date = df_clean[date_col].max()
        if pd.isna(max_date):
            max_date = pd.Timestamp.now()
    else:
        max_date = pd.Timestamp.now()
        df_clean["dummy_date"] = max_date
        date_col = "dummy_date"

    # Aggregate per customer
    rfm = df_clean.groupby(cust_col).agg(
        recency=(date_col, lambda x: (max_date - x.max()).days if pd.notna(x.max()) else 999),
        frequency=(order_col, "nunique") if order_col else (sales_col, "count"),
        monetary=(sales_col, "sum")
    ).reset_index()

    rfm["monetary"] = rfm["monetary"].round(2)

    # Calculate quintile/quartile rank (1 to 4 or 1 to 5)
    num_customers = len(rfm)
    if num_customers >= 5:
        # Recency: lower days = better score (5 is best)
        rfm["r_score"] = pd.qcut(rfm["recency"].rank(method="first"), q=min(4, num_customers), labels=False)
        rfm["r_score"] = 4 - rfm["r_score"] # Invert so recent = higher
        
        # Frequency: higher count = better score
        rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=min(4, num_customers), labels=False) + 1
        
        # Monetary: higher spend = better score
        rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), q=min(4, num_customers), labels=False) + 1
    else:
        rfm["r_score"] = 3
        rfm["f_score"] = 3
        rfm["m_score"] = 3

    # Composite RFM Score
    rfm["rfm_score"] = rfm["r_score"].astype(str) + rfm["f_score"].astype(str) + rfm["m_score"].astype(str)

    # Assign Segment Tier based on business logic
    def assign_segment(row):
        r = row["r_score"]
        f = row["f_score"]
        m = row["m_score"]

        if r >= 3 and f >= 3 and m >= 3:
            return "Champions"
        elif f >= 3 and m >= 2:
            return "Loyal Customers"
        elif r >= 3 and f <= 2:
            return "Promising / Recent"
        elif r <= 2 and (f >= 3 or m >= 3):
            return "At Risk"
        elif r <= 1 and f <= 2:
            return "Lost / Dormant"
        else:
            return "Standard / Potential"

    rfm["customer_segment"] = rfm.apply(assign_segment, axis=1)

    # Summary distribution
    segment_counts = rfm["customer_segment"].value_counts().to_dict()
    segment_revenue = rfm.groupby("customer_segment")["monetary"].sum().round(2).to_dict()

    summary = {
        "total_analyzed_customers": num_customers,
        "segment_counts": segment_counts,
        "segment_revenue": segment_revenue,
        "repeat_customers": int((rfm["frequency"] > 1).sum()),
        "repeat_rate_pct": round(((rfm["frequency"] > 1).sum() / num_customers) * 100, 2) if num_customers > 0 else 0.0,
        "avg_clv": round(float(rfm["monetary"].mean()), 2) if num_customers > 0 else 0.0
    }

    return rfm, summary

