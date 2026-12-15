"""
Product Profitability & Portfolio Analytics Engine.
Performs Pareto 80/20 analysis, discount sensitivity analysis, and category performance matrix.
"""
from typing import Dict, Any, Tuple
import pandas as pd
import numpy as np


def compute_pareto_analysis(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Perform 80/20 Pareto analysis on product revenue.
    Identifies the vital few products driving the majority of company revenue.
    """
    prod_col = next((c for c in ["product_name", "product_id", "item_name"] if c in df.columns), None)
    sales_col = next((c for c in ["sales", "revenue", "amount"] if c in df.columns), None)

    if not prod_col or not sales_col or df.empty:
        return pd.DataFrame(), {}

    grouped = df.groupby(prod_col)[sales_col].sum().reset_index()
    grouped = grouped.sort_values(by=sales_col, ascending=False).reset_index(drop=True)

    total_sales = grouped[sales_col].sum()
    if total_sales <= 0:
        return pd.DataFrame(), {}

    grouped["cumulative_sales"] = grouped[sales_col].cumsum()
    grouped["cumulative_sales_pct"] = (grouped["cumulative_sales"] / total_sales) * 100
    grouped["product_rank"] = grouped.index + 1
    grouped["cumulative_product_pct"] = (grouped["product_rank"] / len(grouped)) * 100

    # Count products generating 80% of sales
    pareto_80_count = int((grouped["cumulative_sales_pct"] <= 80.0).sum()) + 1
    pareto_80_pct = round((pareto_80_count / len(grouped)) * 100, 2) if len(grouped) > 0 else 0.0

    summary = {
        "total_unique_products": len(grouped),
        "products_generating_80_pct": pareto_80_count,
        "product_pct_generating_80_pct": pareto_80_pct,
        "top_product": str(grouped.iloc[0][prod_col]) if not grouped.empty else "N/A",
        "top_product_revenue": round(float(grouped.iloc[0][sales_col]), 2) if not grouped.empty else 0.0
    }

    return grouped, summary


def compute_discount_impact(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyze the relationship between discount depth and profit margins.
    Evaluates whether discounts erode margin or stimulate healthy volume.
    """
    disc_col = next((c for c in ["discount", "disc"] if c in df.columns), None)
    sales_col = next((c for c in ["sales", "revenue"] if c in df.columns), None)
    profit_col = next((c for c in ["profit", "net_profit"] if c in df.columns), None)

    if not disc_col or not sales_col or not profit_col or df.empty:
        return pd.DataFrame()

    df_clean = df.copy()
    bins = [-0.01, 0.0, 0.10, 0.20, 0.30, 1.0]
    labels = ["No Discount (0%)", "Low (1-10%)", "Moderate (11-20%)", "High (21-30%)", "Deep (>30%)"]

    df_clean["discount_tier"] = pd.cut(df_clean[disc_col], bins=bins, labels=labels)

    impact = df_clean.groupby("discount_tier", observed=False).agg(
        orders_count=(sales_col, "count"),
        total_revenue=(sales_col, "sum"),
        total_profit=(profit_col, "sum"),
        avg_discount=(disc_col, lambda x: round(x.mean() * 100, 1))
    ).reset_index()

    impact["profit_margin_pct"] = impact.apply(
        lambda r: round((r["total_profit"] / r["total_revenue"]) * 100, 2) if r["total_revenue"] != 0 else 0.0,
        axis=1
    )
    impact["total_revenue"] = impact["total_revenue"].round(2)
    impact["total_profit"] = impact["total_profit"].round(2)

    return impact


def compute_top_and_bottom_products(df: pd.DataFrame, n: int = 10) -> Dict[str, pd.DataFrame]:
    """
    Identify top 10 revenue leaders, top 10 profit generators, and bottom 10 loss makers.
    """
    prod_col = next((c for c in ["product_name", "product_id"] if c in df.columns), None)
    sales_col = next((c for c in ["sales", "revenue"] if c in df.columns), None)
    profit_col = next((c for c in ["profit", "net_profit"] if c in df.columns), None)

    if not prod_col or not sales_col or df.empty:
        return {"top_revenue": pd.DataFrame(), "top_profit": pd.DataFrame(), "bottom_profit": pd.DataFrame()}

    agg_dict = {"total_sales": (sales_col, "sum")}
    if profit_col:
        agg_dict["total_profit"] = (profit_col, "sum")
    
    grouped = df.groupby(prod_col).agg(**agg_dict).reset_index()
    grouped["total_sales"] = grouped["total_sales"].round(2)
    if profit_col:
        grouped["total_profit"] = grouped["total_profit"].round(2)
        grouped["margin_pct"] = grouped.apply(
            lambda r: round((r["total_profit"] / r["total_sales"]) * 100, 2) if r["total_sales"] != 0 else 0.0,
            axis=1
        )

    top_rev = grouped.sort_values(by="total_sales", ascending=False).head(n)
    
    top_prof = pd.DataFrame()
    bottom_prof = pd.DataFrame()
    if profit_col:
        top_prof = grouped.sort_values(by="total_profit", ascending=False).head(n)
        bottom_prof = grouped.sort_values(by="total_profit", ascending=True).head(n)

    return {
        "top_revenue": top_rev,
        "top_profit": top_prof,
        "bottom_profit": bottom_prof
    }

