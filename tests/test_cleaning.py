"""
Unit tests for InsightIQ automated cleaning and quality profiling.
"""
import pytest
import pandas as pd
import numpy as np
from src.cleaning.cleaner import detect_quality_issues, clean_dataset


@pytest.fixture
def sample_dirty_data():
    """Create a dirty dataframe with duplicates, nulls, and outliers."""
    data = {
        "order_id": ["CA-1", "CA-2", "CA-2", "CA-3", "CA-4", "CA-5"], # 1 duplicate
        "order_date": ["2024-01-01", "2024-01-02", "2024-01-02", "2024-01-03", "invalid_date", "2024-01-05"],
        "customer_name": [" Alice ", "Bob", "Bob", None, "Charlie", "David"],
        "category": ["Technology", "Furniture", "Furniture", "Office Supplies", None, "Technology"],
        "sales": [100.0, 200.0, 200.0, np.nan, 50.0, 50000.0], # 1 null, 1 huge outlier
        "profit": [20.0, 40.0, 40.0, -10.0, 10.0, 1000.0],
        "quantity": [1, 2, 2, 1, 1, 5],
        "discount": [0.0, 0.1, 0.1, 0.2, 0.0, 0.0]
    }
    return pd.DataFrame(data)


def test_detect_quality_issues(sample_dirty_data):
    """Test quality profiling and anomaly detection."""
    issues = detect_quality_issues(sample_dirty_data)
    assert issues["total_rows"] == 6
    assert issues["duplicate_count"] == 1
    assert "sales" in issues["missing_summary"]
    assert issues["missing_summary"]["sales"]["missing_count"] == 1
    assert issues["quality_score"] < 100.0


def test_deduplication(sample_dirty_data):
    """Test duplicate record purge."""
    cleaned, report = clean_dataset(sample_dirty_data, drop_duplicates=True, missing_strategy="keep")
    assert len(cleaned) == 5
    assert report["duplicates_before"] == 1
    assert report["duplicates_after"] == 0


def test_smart_imputation(sample_dirty_data):
    """Test median imputation for numbers and mode for categories."""
    cleaned, report = clean_dataset(sample_dirty_data, drop_duplicates=True, missing_strategy="impute_smart")
    # No NaN values should remain in numeric sales
    assert not cleaned["sales"].isna().any()
    assert not cleaned["category"].isna().any()
    assert report["missing_after"] == 0


def test_string_trimming(sample_dirty_data):
    """Test text whitespace trimming."""
    cleaned, _ = clean_dataset(sample_dirty_data, trim_strings=True)
    alice_row = cleaned[cleaned["order_id"] == "CA-1"]
    assert alice_row["customer_name"].iloc[0] == "Alice"


def test_outlier_clipping():
    """Test that extreme numerical values are clipped to IQR boundaries."""
    df = pd.DataFrame({"sales": [10.0, 12.0, 11.0, 10.5, 11.5, 13.0, 12.5, 11.0, 12.0, 10000.0]})
    cleaned, report = clean_dataset(df, drop_duplicates=False, missing_strategy="keep", handle_outliers=True)
    # The extreme 10000.0 should be clipped to the upper fence
    assert cleaned["sales"].max() < 100.0
    assert any("Clipped IQR outliers" in act for act in report["actions_taken"])

