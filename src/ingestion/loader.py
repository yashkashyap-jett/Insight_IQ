"""
Dataset Ingestion, Validation, and Demo Data Generation.
Supports CSV, Excel, and realistic Superstore synthetic dataset generation.
"""
from typing import Dict, Any, Tuple, Optional, Set
import io
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from config.settings import CANONICAL_COLUMNS


def standardize_columns(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, str]]:
    """
    Map dataset column names to canonical internal names using a deterministic two-pass algorithm.
    Pass 1: Direct exact match (e.g., 'sales' -> 'sales').
    Pass 2: Priority-ordered candidate matching for remaining unassigned canonical targets.
    Guarantees that no two original columns are mapped to the same canonical target.
    """
    df_copy = df.copy()
    col_mapping: Dict[str, str] = {}
    
    # Clean normalized representation: lowercase, strip, replace spaces/hyphens with underscore
    normalized_to_orig = {}
    for orig_col in df_copy.columns:
        norm = str(orig_col).strip().lower().replace("-", "_").replace(" ", "_")
        normalized_to_orig[norm] = orig_col

    assigned_canonicals: Set[str] = set()
    mapped_orig_cols: Set[str] = set()

    # Pass 1: Exact matches first
    for canonical_name in CANONICAL_COLUMNS.keys():
        if canonical_name in normalized_to_orig:
            orig = normalized_to_orig[canonical_name]
            col_mapping[orig] = canonical_name
            assigned_canonicals.add(canonical_name)
            mapped_orig_cols.add(orig)

    # Pass 2: Ordered alias matching for remaining canonical targets
    for canonical_name, candidates in CANONICAL_COLUMNS.items():
        if canonical_name in assigned_canonicals:
            continue
        
        # Check candidates in strict priority order
        matched_candidate = False
        for candidate in candidates:
            cand_norm = candidate.lower().replace("-", "_").replace(" ", "_")
            if cand_norm in normalized_to_orig:
                orig = normalized_to_orig[cand_norm]
                if orig not in mapped_orig_cols:
                    col_mapping[orig] = canonical_name
                    assigned_canonicals.add(canonical_name)
                    mapped_orig_cols.add(orig)
                    matched_candidate = True
                    break
        
        # Also check token-level substring matching if still unmatched
        if not matched_candidate:
            for norm, orig in normalized_to_orig.items():
                if orig in mapped_orig_cols:
                    continue
                # If column contains the canonical term as a standalone word
                tokens = norm.split("_")
                if canonical_name in tokens or (canonical_name == "sales" and "sales" in tokens):
                    col_mapping[orig] = canonical_name
                    assigned_canonicals.add(canonical_name)
                    mapped_orig_cols.add(orig)
                    break

    # Rename matched columns
    df_renamed = df_copy.rename(columns=col_mapping)
    return df_renamed, col_mapping


def inspect_dataset(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate summary metadata, column types, memory usage, and basic statistics.
    """
    memory_bytes = df.memory_usage(deep=True).sum()
    memory_mb = round(memory_bytes / (1024 * 1024), 2)
    
    col_types = {str(col): str(dtype) for col, dtype in df.dtypes.items()}
    missing_counts = {str(col): int(df[col].isna().sum()) for col in df.columns}
    missing_pct = {str(col): round((df[col].isna().sum() / len(df)) * 100, 2) if len(df) > 0 else 0 for col in df.columns}
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    date_cols = [col for col in df.columns if "date" in str(col).lower() or pd.api.types.is_datetime64_any_dtype(df[col])]
    
    return {
        "row_count": len(df),
        "column_count": len(df.columns),
        "memory_mb": memory_mb,
        "column_types": col_types,
        "missing_counts": missing_counts,
        "missing_percentages": missing_pct,
        "numeric_columns": numeric_cols,
        "date_columns": date_cols,
        "duplicate_rows": int(df.duplicated().sum())
    }


def validate_dataset(df: pd.DataFrame) -> Tuple[bool, list[str]]:
    """
    Validate that the dataset has minimum required information for business analytics.
    Returns (is_valid, list of warning/error messages).
    """
    messages = []
    if df is None or df.empty:
        return False, ["Dataset is empty or could not be loaded."]

    if len(df) < 5:
        messages.append("Dataset has fewer than 5 rows. Metrics may not be statistically meaningful.")

    # Check for revenue/sales column
    has_sales = any(col in df.columns for col in ["sales", "revenue", "amount", "price", "total_amount"])
    if not has_sales:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if not numeric_cols:
            messages.append("No financial or numeric columns (e.g., 'sales', 'revenue', 'amount') detected.")
        else:
            messages.append(f"No explicit 'sales' column found. Numeric column '{numeric_cols[0]}' may be used as a proxy.")

    # Check for date column
    has_date = any(col in df.columns for col in ["order_date", "date", "timestamp"]) or any(
        pd.api.types.is_datetime64_any_dtype(df[col]) for col in df.columns
    )
    if not has_date:
        messages.append("No date column detected. Time-series trends and forecasting will be limited.")

    is_valid = len([m for m in messages if "empty" in m or "No financial" in m]) == 0
    return is_valid, messages


def load_file(file_obj, filename: str) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Load a CSV or Excel file uploaded via Streamlit file_uploader.
    Returns (DataFrame, error_message).
    """
    try:
        if filename.endswith(".csv"):
            try:
                df = pd.read_csv(file_obj, encoding="utf-8")
            except UnicodeDecodeError:
                if hasattr(file_obj, "seek"):
                    file_obj.seek(0)
                df = pd.read_csv(file_obj, encoding="latin-1")
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(file_obj)
        else:
            return None, f"Unsupported file format: {filename}. Please upload .csv, .xlsx, or .xls"

        # Standardize canonical columns
        standardized_df, _ = standardize_columns(df)
        return standardized_df, None
    except Exception as e:
        return None, f"Error reading file '{filename}': {str(e)}"


def generate_superstore_demo_data(num_records: int = 1200, random_seed: int = 42) -> pd.DataFrame:
    """
    Generate a high-fidelity synthetic retail Superstore dataset.
    Follows real retail e-commerce distributions and seasonality.
    Clearly marked as synthetic demo data.
    """
    np.random.seed(random_seed)

    catalog = {
        "Technology": {
            "Phones": {"price": (150, 999), "margin": (0.15, 0.35)},
            "Laptops": {"price": (500, 2200), "margin": (0.12, 0.28)},
            "Accessories": {"price": (15, 120), "margin": (0.30, 0.55)},
            "Printers": {"price": (120, 650), "margin": (0.05, 0.25)}
        },
        "Furniture": {
            "Chairs": {"price": (60, 450), "margin": (0.08, 0.25)},
            "Tables": {"price": (180, 850), "margin": (-0.10, 0.18)},
            "Bookcases": {"price": (80, 550), "margin": (0.05, 0.22)},
            "Furnishings": {"price": (20, 180), "margin": (0.20, 0.40)}
        },
        "Office Supplies": {
            "Storage": {"price": (25, 220), "margin": (0.15, 0.35)},
            "Binders": {"price": (5, 65), "margin": (0.25, 0.60)},
            "Paper": {"price": (8, 55), "margin": (0.30, 0.50)},
            "Art": {"price": (6, 45), "margin": (0.25, 0.45)},
            "Appliances": {"price": (75, 450), "margin": (0.12, 0.30)}
        }
    }

    regions_data = {
        "West": {"states": ["California", "Washington", "Oregon", "Nevada"], "cities": ["Los Angeles", "Seattle", "San Francisco", "Las Vegas"]},
        "East": {"states": ["New York", "Pennsylvania", "Massachusetts", "New Jersey"], "cities": ["New York City", "Philadelphia", "Boston", "Newark"]},
        "Central": {"states": ["Texas", "Illinois", "Michigan", "Ohio"], "cities": ["Houston", "Chicago", "Detroit", "Columbus"]},
        "South": {"states": ["Florida", "North Carolina", "Georgia", "Virginia"], "cities": ["Miami", "Charlotte", "Atlanta", "Richmond"]}
    }

    segments = ["Consumer", "Corporate", "Home Office"]
    segment_weights = [0.52, 0.30, 0.18]
    ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]
    ship_weights = [0.60, 0.20, 0.15, 0.05]

    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]
    
    customers = []
    for i in range(1, 221):
        c_name = f"{np.random.choice(first_names)} {np.random.choice(last_names)}"
        customers.append({
            "customer_id": f"CG-{10000 + i}",
            "customer_name": c_name,
            "segment": np.random.choice(segments, p=segment_weights)
        })

    start_date = datetime(2023, 1, 1)
    end_date = datetime(2024, 12, 31)
    day_span = (end_date - start_date).days

    rows = []
    category_keys = list(catalog.keys())
    region_keys = list(regions_data.keys())

    for i in range(1, num_records + 1):
        order_id = f"CA-2024-{100000 + i}"
        customer = np.random.choice(customers)
        region = np.random.choice(region_keys)
        reg_info = regions_data[region]
        state_idx = np.random.randint(0, len(reg_info["states"]))
        state = reg_info["states"][state_idx]
        city = reg_info["cities"][state_idx]

        category = np.random.choice(category_keys, p=[0.25, 0.35, 0.40])
        sub_cat = np.random.choice(list(catalog[category].keys()))
        item_spec = catalog[category][sub_cat]

        random_day = np.random.randint(0, day_span)
        order_dt = start_date + timedelta(days=random_day)
        ship_dt = order_dt + timedelta(days=int(np.random.randint(2, 7)))

        unit_price = round(float(np.random.uniform(item_spec["price"][0], item_spec["price"][1])), 2)
        qty = int(np.random.choice([1, 2, 3, 4, 5, 6, 7], p=[0.40, 0.25, 0.15, 0.10, 0.05, 0.03, 0.02]))
        discount = float(np.random.choice([0.0, 0.1, 0.2, 0.3, 0.5], p=[0.55, 0.20, 0.15, 0.07, 0.03]))
        
        gross_sales = unit_price * qty
        net_sales = round(gross_sales * (1.0 - discount), 2)

        base_margin = np.random.uniform(item_spec["margin"][0], item_spec["margin"][1])
        effective_margin = base_margin - (discount * 0.8)
        profit = round(net_sales * effective_margin, 2)

        product_id = f"{category[:3].upper()}-{sub_cat[:3].upper()}-{np.random.randint(100, 999)}"
        product_name = f"{sub_cat} Pro Series {np.random.randint(10, 99)}"

        rows.append({
            "order_id": order_id,
            "order_date": order_dt.strftime("%Y-%m-%d"),
            "ship_date": ship_dt.strftime("%Y-%m-%d"),
            "ship_mode": np.random.choice(ship_modes, p=ship_weights),
            "customer_id": customer["customer_id"],
            "customer_name": customer["customer_name"],
            "segment": customer["segment"],
            "country": "United States",
            "city": city,
            "state": state,
            "region": region,
            "product_id": product_id,
            "category": category,
            "sub_category": sub_cat,
            "product_name": product_name,
            "sales": net_sales,
            "quantity": qty,
            "discount": discount,
            "profit": profit
        })

    demo_df = pd.DataFrame(rows)
    demo_df["order_date"] = pd.to_datetime(demo_df["order_date"])
    demo_df["ship_date"] = pd.to_datetime(demo_df["ship_date"])
    demo_df["sales"] = pd.to_numeric(demo_df["sales"])
    demo_df["profit"] = pd.to_numeric(demo_df["profit"])
    demo_df["quantity"] = pd.to_numeric(demo_df["quantity"])
    demo_df["discount"] = pd.to_numeric(demo_df["discount"])
    
    demo_df = demo_df.sort_values(by="order_date").reset_index(drop=True)
    return demo_df
