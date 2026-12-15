"""
Automated Data Cleaning, Anomaly Detection, and Quality Profiling.
Provides transparent transformations, outlier detection (IQR & Z-score), and before/after comparisons.
"""
from typing import Dict, Any, List, Optional, Tuple
import pandas as pd
import numpy as np


def detect_quality_issues(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Profile data quality issues: missing values, duplicate rows, data type mismatches, and potential outliers.
    """
    if df is None or df.empty:
        return {
            "total_rows": 0,
            "total_columns": 0,
            "duplicate_count": 0,
            "missing_summary": {},
            "outlier_summary": {},
            "quality_score": 100.0
        }

    total_rows = len(df)
    duplicate_count = int(df.duplicated().sum())

    # Missing value analysis
    missing_summary = {}
    total_missing_cells = 0
    for col in df.columns:
        n_missing = int(df[col].isna().sum())
        total_missing_cells += n_missing
        if n_missing > 0:
            missing_summary[col] = {
                "missing_count": n_missing,
                "missing_percentage": round((n_missing / total_rows) * 100, 2),
                "dtype": str(df[col].dtype)
            }

    # Outlier detection using IQR on numeric columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    outlier_summary = {}
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) >= 10:
            q25 = float(series.quantile(0.25))
            q75 = float(series.quantile(0.75))
            iqr = q75 - q25
            lower_fence = q25 - (1.5 * iqr)
            upper_fence = q75 + (1.5 * iqr)
            
            outliers = series[(series < lower_fence) | (series > upper_fence)]
            if len(outliers) > 0:
                outlier_summary[col] = {
                    "outlier_count": int(len(outliers)),
                    "outlier_percentage": round((len(outliers) / total_rows) * 100, 2),
                    "lower_fence": round(lower_fence, 2),
                    "upper_fence": round(upper_fence, 2),
                    "min": round(float(series.min()), 2),
                    "max": round(float(series.max()), 2)
                }

    # Data Quality Score (0 to 100)
    total_cells = total_rows * len(df.columns) if total_rows > 0 else 1
    missing_penalty = (total_missing_cells / total_cells) * 40
    dup_penalty = (duplicate_count / total_rows) * 30 if total_rows > 0 else 0
    outlier_penalty = min(30, sum(v["outlier_percentage"] for v in outlier_summary.values()) * 0.5)
    
    quality_score = max(0.0, round(100.0 - missing_penalty - dup_penalty - outlier_penalty, 1))

    return {
        "total_rows": total_rows,
        "total_columns": len(df.columns),
        "duplicate_count": duplicate_count,
        "missing_summary": missing_summary,
        "outlier_summary": outlier_summary,
        "quality_score": quality_score
    }


def clean_dataset(
    df: pd.DataFrame,
    drop_duplicates: bool = True,
    missing_strategy: str = "impute_smart",  # 'drop_rows', 'impute_smart', 'keep'
    date_columns: Optional[List[str]] = None,
    trim_strings: bool = True,
    handle_outliers: bool = False,
    outlier_columns: Optional[List[str]] = None
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Execute transparent cleaning transformations with comprehensive logging.
    Returns (cleaned_df, cleaning_report).
    """
    cleaned = df.copy()
    initial_rows = len(cleaned)
    actions_taken: List[str] = []

    # 1. Deduplication
    if drop_duplicates:
        dups = int(cleaned.duplicated().sum())
        if dups > 0:
            cleaned = cleaned.drop_duplicates().reset_index(drop=True)
            actions_taken.append(f"Removed {dups:,} duplicate rows.")

    # 2. String trimming & capitalization cleanup
    if trim_strings:
        str_cols = cleaned.select_dtypes(include=["object", "string"]).columns
        for col in str_cols:
            cleaned[col] = cleaned[col].astype(str).str.strip()
            # Replace string representations of nulls
            cleaned[col] = cleaned[col].replace({"nan": np.nan, "None": np.nan, "null": np.nan, "": np.nan})
        actions_taken.append(f"Trimmed whitespace across {len(str_cols)} text columns.")

    # 3. Date parsing & normalization
    if date_columns is None:
        date_columns = [col for col in cleaned.columns if "date" in str(col).lower() or "timestamp" in str(col).lower()]

    parsed_dates = []
    for col in date_columns:
        if col in cleaned.columns:
            try:
                cleaned[col] = pd.to_datetime(cleaned[col], errors="coerce", format="mixed")
                parsed_dates.append(col)
            except Exception:
                pass
    if parsed_dates:
        actions_taken.append(f"Standardized date formatting for: {', '.join(parsed_dates)}.")

    # 4. Missing value resolution
    missing_before = int(cleaned.isna().sum().sum())
    if missing_before > 0:
        if missing_strategy == "drop_rows":
            rows_before = len(cleaned)
            cleaned = cleaned.dropna().reset_index(drop=True)
            dropped = rows_before - len(cleaned)
            actions_taken.append(f"Dropped {dropped:,} rows containing missing values.")
        elif missing_strategy == "impute_smart":
            imputed_cols = []
            for col in cleaned.columns:
                n_miss = cleaned[col].isna().sum()
                if n_miss > 0:
                    if pd.api.types.is_numeric_dtype(cleaned[col]):
                        median_val = cleaned[col].median()
                        cleaned[col] = cleaned[col].fillna(median_val)
                        imputed_cols.append(f"{col} (median: {round(median_val, 2)})")
                    elif pd.api.types.is_datetime64_any_dtype(cleaned[col]):
                        cleaned[col] = cleaned[col].bfill().ffill()
                        imputed_cols.append(f"{col} (forward/back fill)")
                    else:
                        mode_val = cleaned[col].mode()
                        fill_val = mode_val.iloc[0] if not mode_val.empty else "Unknown"
                        cleaned[col] = cleaned[col].fillna(fill_val)
                        imputed_cols.append(f"{col} (mode: '{fill_val}')")
            if imputed_cols:
                actions_taken.append(f"Imputed missing values for: {', '.join(imputed_cols)}.")

    # 5. Outlier handling (IQR clipping)
    if handle_outliers:
        if outlier_columns is None:
            outlier_columns = cleaned.select_dtypes(include=[np.number]).columns.tolist()
        clipped_cols = []
        for col in outlier_columns:
            if col in cleaned.columns and pd.api.types.is_numeric_dtype(cleaned[col]):
                q25 = cleaned[col].quantile(0.25)
                q75 = cleaned[col].quantile(0.75)
                iqr = q75 - q25
                lower = q25 - (1.5 * iqr)
                upper = q75 + (1.5 * iqr)
                # Clip values to fence limits without removing rows
                cleaned[col] = cleaned[col].clip(lower=lower, upper=upper)
                clipped_cols.append(col)
        if clipped_cols:
            actions_taken.append(f"Clipped IQR outliers to statistical fences for: {', '.join(clipped_cols)}.")

    # Comparison metrics
    final_rows = len(cleaned)
    missing_after = int(cleaned.isna().sum().sum())
    duplicates_after = int(cleaned.duplicated().sum())
    
    post_quality = detect_quality_issues(cleaned)

    report = {
        "initial_rows": initial_rows,
        "final_rows": final_rows,
        "rows_removed": initial_rows - final_rows,
        "missing_before": missing_before,
        "missing_after": missing_after,
        "duplicates_before": dups if drop_duplicates else int(df.duplicated().sum()),
        "duplicates_after": duplicates_after,
        "actions_taken": actions_taken,
        "post_quality_score": post_quality["quality_score"]
    }

    return cleaned, report

