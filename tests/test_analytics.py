"""
Unit tests for InsightIQ Business Analytics, Forecasting, Database, and Power BI Exports.
"""
import pytest
import pandas as pd
import numpy as np
from src.ingestion.loader import generate_superstore_demo_data
from src.analytics.kpis import calculate_executive_kpis
from src.analytics.customer_analysis import compute_rfm_segmentation
from src.analytics.product_analysis import (
    compute_pareto_analysis,
    compute_discount_impact,
    compute_top_and_bottom_products
)
from src.analytics.forecasting import forecast_next_3_months
from src.database.db import save_dataframe_to_sqlite, execute_query
from src.database.queries import get_executive_summary_sql
from src.analytics.powerbi_export import generate_powerbi_star_schema
from pathlib import Path


@pytest.fixture
def demo_data():
    """Generate deterministic synthetic demo data for testing."""
    return generate_superstore_demo_data(num_records=250, random_seed=42)


def test_calculate_executive_kpis(demo_data):
    """Verify calculated metrics match dataset aggregates."""
    kpis = calculate_executive_kpis(demo_data)
    assert kpis["total_revenue"] > 0
    assert kpis["total_profit"] is not None
    assert kpis["total_orders"] == demo_data["order_id"].nunique()
    assert kpis["total_customers"] == demo_data["customer_id"].nunique()
    assert kpis["avg_order_value"] == round(kpis["total_revenue"] / kpis["total_orders"], 2)


def test_rfm_segmentation(demo_data):
    """Verify RFM calculation and customer segment assignment."""
    rfm_df, summary = compute_rfm_segmentation(demo_data)
    assert not rfm_df.empty
    assert "recency" in rfm_df.columns
    assert "frequency" in rfm_df.columns
    assert "monetary" in rfm_df.columns
    assert "customer_segment" in rfm_df.columns
    assert summary["total_analyzed_customers"] > 0
    assert summary["repeat_rate_pct"] >= 0.0


def test_pareto_analysis(demo_data):
    """Verify 80/20 product revenue calculation."""
    pareto_df, summary = compute_pareto_analysis(demo_data)
    assert not pareto_df.empty
    assert "cumulative_sales_pct" in pareto_df.columns
    assert summary["total_unique_products"] > 0
    assert 0 < summary["products_generating_80_pct"] <= summary["total_unique_products"]


def test_discount_impact(demo_data):
    """Verify discount sensitivity grouping."""
    impact = compute_discount_impact(demo_data)
    assert not impact.empty
    assert "discount_tier" in impact.columns
    assert "profit_margin_pct" in impact.columns


def test_forecasting(demo_data):
    """Verify 3-month forecast generation, confidence intervals, and diagnostics."""
    fc_df, diagnostics = forecast_next_3_months(demo_data, forecast_horizon=3)
    assert fc_df is not None
    assert diagnostics["historical_months_count"] >= 4
    assert diagnostics["backtest_mape_pct"] >= 0.0

    future = fc_df[fc_df["is_forecast"]]
    assert len(future) == 3
    assert not future["forecast_sales"].isna().any()
    assert not future["lower_bound"].isna().any()
    assert not future["upper_bound"].isna().any()
    # Check upper bound >= lower bound
    assert (future["upper_bound"] >= future["lower_bound"]).all()


def test_sqlite_integration(demo_data, tmp_path):
    """Verify SQLite persistence and analytical query execution."""
    test_db = str(tmp_path / "test_insightiq.db")
    saved = save_dataframe_to_sqlite(demo_data, table_name="sales_data", db_path=test_db)
    assert saved is True

    # Query back using execute_query
    df_read = execute_query("SELECT COUNT(*) AS cnt FROM sales_data;", db_path=test_db)
    assert df_read.iloc[0]["cnt"] == len(demo_data)

    # Executive summary query
    sql_kpis = get_executive_summary_sql(table_name="sales_data", db_path=test_db)
    assert sql_kpis["total_orders"] > 0


def test_powerbi_star_schema_export(demo_data, tmp_path):
    """Verify Star Schema CSV exports generation."""
    export_stats = generate_powerbi_star_schema(demo_data, output_dir=tmp_path)
    assert export_stats["fact_sales_rows"] == len(demo_data)
    assert export_stats["dim_customer_rows"] == demo_data["customer_id"].nunique()
    assert export_stats["dim_product_rows"] == demo_data["product_id"].nunique()
    assert (tmp_path / "fact_sales.csv").exists()
    assert (tmp_path / "dim_customer.csv").exists()
    assert (tmp_path / "dim_product.csv").exists()
    assert (tmp_path / "dim_date.csv").exists()
    assert (tmp_path / "dim_region.csv").exists()
