"""
Pre-built analytical SQL queries and view generators for SQLite.
Provides verifiable database-backed business intelligence aggregations.
"""
from typing import Dict, Any, List, Optional
import pandas as pd
from src.database.db import execute_query


def get_executive_summary_sql(table_name: str = "sales_data", db_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Query executive summary KPIs directly using SQL.
    """
    sql = f"""
    SELECT 
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_id) AS total_customers,
        ROUND(SUM(sales), 2) AS total_revenue,
        ROUND(SUM(profit), 2) AS total_profit,
        ROUND(AVG(sales), 2) AS avg_order_value,
        ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2) AS profit_margin_pct,
        ROUND(AVG(discount) * 100, 2) AS avg_discount_pct,
        SUM(quantity) AS total_units_sold
    FROM {table_name};
    """
    df = execute_query(sql, db_path=db_path)
    if df.empty:
        return {}
    return df.iloc[0].to_dict()


def get_monthly_sales_trend_sql(table_name: str = "sales_data", db_path: Optional[str] = None) -> pd.DataFrame:
    """
    Query monthly sales, profit, and order volume using SQL strftime.
    """
    sql = f"""
    SELECT 
        SUBSTR(order_date, 1, 7) AS year_month,
        ROUND(SUM(sales), 2) AS monthly_revenue,
        ROUND(SUM(profit), 2) AS monthly_profit,
        COUNT(DISTINCT order_id) AS orders_count,
        ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2) AS profit_margin_pct
    FROM {table_name}
    WHERE order_date IS NOT NULL AND order_date != ''
    GROUP BY year_month
    ORDER BY year_month ASC;
    """
    return execute_query(sql, db_path=db_path)


def get_category_performance_sql(table_name: str = "sales_data", db_path: Optional[str] = None) -> pd.DataFrame:
    """
    Query revenue, profit, and margin broken down by category and sub-category.
    """
    sql = f"""
    SELECT 
        category,
        sub_category,
        ROUND(SUM(sales), 2) AS total_sales,
        ROUND(SUM(profit), 2) AS total_profit,
        SUM(quantity) AS units_sold,
        ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2) AS profit_margin_pct
    FROM {table_name}
    GROUP BY category, sub_category
    ORDER BY total_sales DESC;
    """
    return execute_query(sql, db_path=db_path)


def get_regional_performance_sql(table_name: str = "sales_data", db_path: Optional[str] = None) -> pd.DataFrame:
    """
    Query regional distribution of sales, profits, and customer reach.
    """
    sql = f"""
    SELECT 
        region,
        ROUND(SUM(sales), 2) AS regional_sales,
        ROUND(SUM(profit), 2) AS regional_profit,
        COUNT(DISTINCT order_id) AS order_volume,
        COUNT(DISTINCT customer_id) AS customer_count,
        ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2) AS profit_margin_pct
    FROM {table_name}
    GROUP BY region
    ORDER BY regional_sales DESC;
    """
    return execute_query(sql, db_path=db_path)


def get_top_products_sql(table_name: str = "sales_data", limit: int = 10, db_path: Optional[str] = None) -> pd.DataFrame:
    """
    Query top-selling and most profitable products.
    """
    sql = f"""
    SELECT 
        product_name,
        category,
        sub_category,
        ROUND(SUM(sales), 2) AS total_revenue,
        ROUND(SUM(profit), 2) AS total_profit,
        SUM(quantity) AS total_quantity,
        ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2) AS margin_pct
    FROM {table_name}
    GROUP BY product_name, category, sub_category
    ORDER BY total_revenue DESC
    LIMIT {limit};
    """
    return execute_query(sql, db_path=db_path)
