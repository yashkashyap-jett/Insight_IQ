"""
Exploratory Data Analysis (EDA) and Statistical Profiling Engine.
Computes descriptive statistics, distributions, correlations, and skewness.
"""
from typing import Dict, Any, List
import pandas as pd
import numpy as np


def compute_descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute enhanced descriptive statistics for numeric columns.
    Includes Mean, Std, Median, IQR, Skewness, Kurtosis, and Min/Max.
    """
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.empty:
        return pd.DataFrame()

    stats_list = []
    for col in numeric_df.columns:
        series = numeric_df[col].dropna()
        if len(series) == 0:
            continue
        
        q25 = float(series.quantile(0.25))
        q75 = float(series.quantile(0.75))
        
        stats_list.append({
            "Column": col,
            "Count": int(series.count()),
            "Mean": round(float(series.mean()), 2),
            "Std Dev": round(float(series.std()), 2) if len(series) > 1 else 0.0,
            "Min": round(float(series.min()), 2),
            "25%": round(q25, 2),
            "Median (50%)": round(float(series.median()), 2),
            "75%": round(q75, 2),
            "Max": round(float(series.max()), 2),
            "IQR": round(q75 - q25, 2),
            "Skewness": round(float(series.skew()), 2) if len(series) > 2 else 0.0,
            "Kurtosis": round(float(series.kurtosis()), 2) if len(series) > 3 else 0.0
        })

    return pd.DataFrame(stats_list)


def compute_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute Pearson correlation matrix across numeric features.
    """
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.shape[1] < 2:
        return pd.DataFrame()
    
    corr = numeric_df.corr(method="pearson").round(3)
    return corr


def get_categorical_cardinality(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize cardinality and top values for categorical columns.
    """
    cat_cols = df.select_dtypes(include=["object", "category", "string"]).columns
    summary = []
    for col in cat_cols:
        series = df[col].dropna()
        n_unique = series.nunique()
        top_val = series.mode().iloc[0] if not series.empty else "N/A"
        top_freq = int(series.value_counts().iloc[0]) if not series.empty else 0
        top_pct = round((top_freq / len(df)) * 100, 1) if len(df) > 0 else 0.0

        summary.append({
            "Column": col,
            "Unique Values": n_unique,
            "Most Frequent Value": str(top_val),
            "Top Value Count": top_freq,
            "Top Value %": top_pct
        })
    return pd.DataFrame(summary)

