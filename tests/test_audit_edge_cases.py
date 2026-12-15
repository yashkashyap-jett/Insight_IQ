"""
Comprehensive QA Audit Test Suite for InsightIQ.
Tests all Phase 2 and Phase 3 edge-case datasets against the entire analytics and ingestion pipeline.
"""
import pytest
import io
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from src.ingestion.loader import (
    load_file,
    standardize_columns,
    inspect_dataset,
    validate_dataset,
    generate_superstore_demo_data
)
from src.cleaning.cleaner import detect_quality_issues, clean_dataset
from src.analytics.kpis import calculate_executive_kpis
from src.analytics.customer_analysis import compute_rfm_segmentation
from src.analytics.product_analysis import (
    compute_pareto_analysis,
    compute_discount_impact,
    compute_top_and_bottom_products
)
from src.analytics.forecasting import forecast_next_3_months
from src.analytics.powerbi_export import generate_powerbi_star_schema
from src.database.db import save_dataframe_to_sqlite, execute_query
from src.ai.analyst import prepare_analytical_context


# ---------------------------------------------------------------------------
# FIXTURES FOR THE 8 AUDIT DATASETS
# ---------------------------------------------------------------------------

@pytest.fixture
def dataset_1_superstore():
    """1. Built-in Superstore demo dataset."""
    return generate_superstore_demo_data(500, random_seed=101)


@pytest.fixture
def dataset_2_different_csv():
    """2. A different valid e-commerce CSV with alternative column names."""
    data = {
        "invoice_no": [f"INV-{1000+i}" for i in range(100)],
        "client_id": [f"CL-{i%15}" for i in range(100)],
        "client_name": [f"Client {i%15}" for i in range(100)],
        "transaction_date": pd.date_range("2023-01-01", periods=100, freq="D").strftime("%Y/%m/%d"),
        "revenue": np.random.uniform(20.0, 500.0, 100).round(2),
        "earnings": np.random.uniform(-30.0, 120.0, 100).round(2),
        "qty": np.random.randint(1, 10, 100),
        "disc": np.random.choice([0.0, 0.1, 0.25], 100),
        "item_name": [f"SKU-{i%20}" for i in range(100)],
        "department": [f"Dept {i%3}" for i in range(100)],
        "territory": [f"Zone {i%4}" for i in range(100)]
    }
    df = pd.DataFrame(data)
    std_df, _ = standardize_columns(df)
    return std_df


@pytest.fixture
def dataset_3_excel_bytes():
    """3. Excel dataset in binary buffer."""
    df = pd.DataFrame({
        "order_id": ["ORD-1", "ORD-2", "ORD-3", "ORD-4", "ORD-5"],
        "order_date": ["2024-01-01", "2024-02-01", "2024-03-01", "2024-04-01", "2024-05-01"],
        "customer_id": ["C1", "C2", "C1", "C3", "C2"],
        "sales": [150.0, 250.0, 80.0, 320.0, 110.0],
        "profit": [30.0, 50.0, 10.0, -20.0, 25.0],
        "category": ["A", "B", "A", "C", "B"]
    })
    buf = io.BytesIO()
    df.to_excel(buf, index=False)
    buf.seek(0)
    return buf


@pytest.fixture
def dataset_4_missing_values():
    """4. Dataset with extensive nulls."""
    return pd.DataFrame({
        "order_id": ["O1", "O2", "O3", "O4", None, "O6"],
        "order_date": ["2023-01-01", None, "2023-03-01", "2023-04-01", "2023-05-01", "2023-06-01"],
        "customer_id": ["C1", "C2", None, "C1", "C3", "C2"],
        "sales": [100.0, np.nan, 300.0, 200.0, np.nan, 500.0],
        "profit": [20.0, -10.0, np.nan, 40.0, 10.0, np.nan],
        "category": ["Tech", None, "Office", "Tech", None, "Office"],
        "discount": [0.0, 0.2, np.nan, 0.1, 0.0, 0.5]
    })


@pytest.fixture
def dataset_5_duplicates():
    """5. Dataset with duplicate rows."""
    base = pd.DataFrame({
        "order_id": [f"O{i}" for i in range(1, 11)],
        "order_date": pd.date_range("2023-01-01", periods=10, freq="W").strftime("%Y-%m-%d"),
        "customer_id": ["C1", "C2", "C3", "C4", "C5", "C1", "C2", "C3", "C4", "C5"],
        "sales": [50.0 * i for i in range(1, 11)],
        "profit": [10.0 * i for i in range(1, 11)],
        "product_name": [f"Product {i}" for i in range(1, 11)]
    })
    # Duplicate first 4 rows
    return pd.concat([base, base.iloc[:4]], ignore_index=True)


@pytest.fixture
def dataset_6_invalid_dates():
    """6. Dataset with invalid date formats."""
    return pd.DataFrame({
        "order_id": ["O1", "O2", "O3", "O4", "O5", "O6"],
        "order_date": ["2023-02-30", "not-a-date", "2023/15/40", "2023-05-01", "2023-06-01", "2023-07-01"],
        "customer_id": ["C1", "C2", "C3", "C4", "C5", "C6"],
        "sales": [100.0, 200.0, 150.0, 300.0, 250.0, 400.0],
        "profit": [20.0, 30.0, -10.0, 60.0, 40.0, 80.0]
    })


@pytest.fixture
def dataset_7_negative_values():
    """7. Dataset with negative sales (returns) and negative profits."""
    return pd.DataFrame({
        "order_id": ["O1", "O2", "O3", "O4", "O5", "O6"],
        "order_date": pd.date_range("2023-01-01", periods=6, freq="MS").strftime("%Y-%m-%d"),
        "customer_id": ["C1", "C2", "C3", "C1", "C2", "C3"],
        "sales": [100.0, -50.0, 200.0, -80.0, 300.0, -20.0], # Returns
        "profit": [20.0, -70.0, 50.0, -100.0, 60.0, -30.0],
        "discount": [0.0, 0.4, 0.1, 0.5, 0.0, 0.3],
        "product_name": ["P1", "P2", "P3", "P2", "P1", "P3"]
    })


@pytest.fixture
def dataset_8_unexpected_columns():
    """8. Dataset with non-standard column headers."""
    return pd.DataFrame({
        "Trans_ID": ["T1", "T2", "T3", "T4", "T5"],
        "Client": ["Alpha", "Beta", "Gamma", "Alpha", "Beta"],
        "Gross_Amount": [500.0, 1200.0, 300.0, 750.0, 900.0],
        "Net_Earnings": [100.0, 240.0, -50.0, 150.0, 180.0],
        "Day_Of_Sale": ["2023-01-15", "2023-02-20", "2023-03-10", "2023-04-05", "2023-05-12"],
        "Item": ["Widget A", "Widget B", "Gadget X", "Widget A", "Gadget Y"],
        "Line_Units": [2, 5, 1, 3, 4]
    })


# ---------------------------------------------------------------------------
# PHASE 2 & 3 AUDIT TESTS
# ---------------------------------------------------------------------------

def test_audit_dataset_1_superstore_pipeline(dataset_1_superstore):
    """Audit built-in Superstore dataset end-to-end."""
    kpis = calculate_executive_kpis(dataset_1_superstore)
    assert kpis["total_revenue"] > 0
    assert kpis["total_orders"] == dataset_1_superstore["order_id"].nunique()
    
    rfm, rfm_sum = compute_rfm_segmentation(dataset_1_superstore)
    assert not rfm.empty
    
    pareto, pareto_sum = compute_pareto_analysis(dataset_1_superstore)
    assert not pareto.empty
    
    disc = compute_discount_impact(dataset_1_superstore)
    assert not disc.empty


def test_audit_dataset_2_different_csv_pipeline(dataset_2_different_csv):
    """Audit valid dataset with alternative column names."""
    kpis = calculate_executive_kpis(dataset_2_different_csv)
    assert kpis["total_revenue"] > 0
    assert kpis["total_orders"] == dataset_2_different_csv["order_id"].nunique()


def test_audit_dataset_3_excel_loader(dataset_3_excel_bytes):
    """Audit Excel loading via BytesIO."""
    df, err = load_file(dataset_3_excel_bytes, "test.xlsx")
    assert err is None
    assert df is not None
    assert len(df) == 5
    assert "sales" in df.columns


def test_audit_dataset_4_missing_values(dataset_4_missing_values):
    """Audit quality detection and imputation on missing values."""
    issues = detect_quality_issues(dataset_4_missing_values)
    assert len(issues["missing_summary"]) > 0
    assert issues["quality_score"] < 100.0

    # Impute
    cleaned, report = clean_dataset(dataset_4_missing_values, missing_strategy="impute_smart")
    assert report["missing_after"] == 0
    assert not cleaned["sales"].isna().any()


def test_audit_dataset_5_duplicates(dataset_5_duplicates):
    """Audit deduplication."""
    issues = detect_quality_issues(dataset_5_duplicates)
    assert issues["duplicate_count"] == 4

    cleaned, report = clean_dataset(dataset_5_duplicates, drop_duplicates=True)
    assert len(cleaned) == 10
    assert report["duplicates_after"] == 0


def test_audit_dataset_6_invalid_dates(dataset_6_invalid_dates):
    """Audit handling of invalid date strings."""
    # Should not crash on invalid dates
    kpis = calculate_executive_kpis(dataset_6_invalid_dates)
    assert kpis["total_revenue"] == 1400.0

    rfm, _ = compute_rfm_segmentation(dataset_6_invalid_dates)
    assert not rfm.empty


def test_audit_dataset_7_negative_values(dataset_7_negative_values):
    """Audit handling of negative sales (refunds) and profit losses."""
    kpis = calculate_executive_kpis(dataset_7_negative_values)
    expected_rev = round(float(dataset_7_negative_values["sales"].sum()), 2)
    expected_profit = round(float(dataset_7_negative_values["profit"].sum()), 2)
    assert kpis["total_revenue"] == expected_rev
    assert kpis["total_profit"] == expected_profit

    # Product analysis should not crash
    top_bot = compute_top_and_bottom_products(dataset_7_negative_values)
    assert not top_bot["top_revenue"].empty
    assert not top_bot["bottom_profit"].empty


def test_audit_dataset_8_unexpected_columns(dataset_8_unexpected_columns):
    """Audit column normalization on unexpected headers."""
    std_df, mapping = standardize_columns(dataset_8_unexpected_columns)
    # Gross_Amount -> sales, Net_Earnings -> profit, Trans_ID -> order_id, Client -> customer_name or customer_id
    assert "sales" in std_df.columns
    assert "profit" in std_df.columns
    kpis = calculate_executive_kpis(std_df)
    assert kpis["total_revenue"] == 3650.0

