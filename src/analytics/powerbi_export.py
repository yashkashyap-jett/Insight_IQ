"""
Power BI Star Schema Data Generator & Export Pipeline.
Exports analysis-ready normalized dimension and fact tables into data/exports/.
"""
from typing import Dict, Any, Tuple
from pathlib import Path
import pandas as pd
import numpy as np
from config.settings import EXPORTS_DIR


def generate_powerbi_star_schema(df: pd.DataFrame, output_dir: Path = EXPORTS_DIR) -> Dict[str, str]:
    """
    Deconstruct the flat dataset into a normalized Star Schema for Power BI Desktop.
    Outputs:
    - fact_sales.csv
    - dim_customer.csv
    - dim_product.csv
    - dim_date.csv
    - dim_region.csv
    Returns a dictionary of generated file paths and row counts.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    df_clean = df.copy()

    # 1. Dimension: Customers
    cust_id = next((c for c in ["customer_id", "client_id"] if c in df_clean.columns), None)
    cust_name = next((c for c in ["customer_name", "client_name"] if c in df_clean.columns), cust_id)
    segment = next((c for c in ["segment", "customer_segment"] if c in df_clean.columns), None)

    if cust_id:
        cust_cols = [cust_id]
        if cust_name and cust_name in df_clean.columns and cust_name not in cust_cols:
            cust_cols.append(cust_name)
        if segment and segment in df_clean.columns and segment not in cust_cols:
            cust_cols.append(segment)
        dim_customer = df_clean[cust_cols].drop_duplicates(subset=[cust_id]).reset_index(drop=True)
        dim_customer = dim_customer.rename(columns={cust_id: "CustomerID", cust_name: "CustomerName", segment: "Segment"})
    else:
        dim_customer = pd.DataFrame({"CustomerID": [1], "CustomerName": ["General Customer"], "Segment": ["Consumer"]})

    # 2. Dimension: Products
    prod_id = next((c for c in ["product_id", "item_id"] if c in df_clean.columns), None)
    prod_name = next((c for c in ["product_name", "item_name"] if c in df_clean.columns), prod_id)
    cat = next((c for c in ["category"] if c in df_clean.columns), None)
    sub_cat = next((c for c in ["sub_category", "subcategory"] if c in df_clean.columns), None)

    if prod_id:
        prod_cols = [prod_id]
        for c in [prod_name, cat, sub_cat]:
            if c and c in df_clean.columns and c not in prod_cols:
                prod_cols.append(c)
        dim_product = df_clean[prod_cols].drop_duplicates(subset=[prod_id]).reset_index(drop=True)
        dim_product = dim_product.rename(columns={prod_id: "ProductID", prod_name: "ProductName", cat: "Category", sub_cat: "SubCategory"})
    else:
        dim_product = pd.DataFrame({"ProductID": [1], "ProductName": ["General Product"], "Category": ["General"], "SubCategory": ["General"]})

    # 3. Dimension: Geography / Region
    reg = next((c for c in ["region"] if c in df_clean.columns), None)
    state = next((c for c in ["state"] if c in df_clean.columns), None)
    city = next((c for c in ["city"] if c in df_clean.columns), None)
    country = next((c for c in ["country"] if c in df_clean.columns), None)

    geo_cols = [c for c in [reg, state, city, country] if c and c in df_clean.columns]
    if geo_cols:
        dim_region = df_clean[geo_cols].drop_duplicates().reset_index(drop=True)
        dim_region["RegionID"] = dim_region.index + 1
        # Merge RegionID back to df_clean
        df_clean = df_clean.merge(dim_region, on=geo_cols, how="left")
        # Standardize column casing for Power BI
        geo_rename = {c: c.capitalize() for c in geo_cols}
        dim_region = dim_region.rename(columns=geo_rename)
        # Reorder so RegionID is the first column (Primary Key)
        cols_order = ["RegionID"] + [c.capitalize() for c in geo_cols]
        dim_region = dim_region[cols_order]
    else:
        dim_region = pd.DataFrame({"RegionID": [1], "Region": ["Global"], "Country": ["Global"]})
        df_clean["RegionID"] = 1

    # 4. Dimension: Date
    date_col = next((c for c in ["order_date", "date"] if c in df_clean.columns), None)
    if date_col:
        df_clean[date_col] = pd.to_datetime(df_clean[date_col], errors="coerce", format="mixed")
        min_date = df_clean[date_col].min()
        max_date = df_clean[date_col].max()
        if pd.isna(min_date) or pd.isna(max_date):
            min_date = pd.Timestamp("2023-01-01")
            max_date = pd.Timestamp("2024-12-31")
    else:
        min_date = pd.Timestamp("2023-01-01")
        max_date = pd.Timestamp("2024-12-31")
        df_clean["order_date"] = min_date
        date_col = "order_date"

    # Generate complete calendar table
    calendar_dates = pd.date_range(start=min_date, end=max_date, freq="D")
    dim_date = pd.DataFrame({
        "Date": calendar_dates.strftime("%Y-%m-%d"),
        "Year": calendar_dates.year,
        "Quarter": "Q" + calendar_dates.quarter.astype(str),
        "Month": calendar_dates.month,
        "MonthName": calendar_dates.strftime("%B"),
        "MonthShort": calendar_dates.strftime("%b"),
        "DayOfMonth": calendar_dates.day,
        "DayOfWeek": calendar_dates.day_of_week + 1,
        "DayName": calendar_dates.strftime("%A"),
        "IsWeekend": calendar_dates.day_of_week.isin([5, 6]).astype(int)
    })

    # 5. Fact Table: Sales
    sales_col = next((c for c in ["sales", "revenue"] if c in df_clean.columns), None)
    profit_col = next((c for c in ["profit", "net_profit"] if c in df_clean.columns), None)
    qty_col = next((c for c in ["quantity", "qty"] if c in df_clean.columns), None)
    disc_col = next((c for c in ["discount", "disc"] if c in df_clean.columns), None)
    order_id = next((c for c in ["order_id", "invoice_no"] if c in df_clean.columns), None)

    fact_sales = pd.DataFrame()
    fact_sales["OrderID"] = df_clean[order_id] if order_id else [f"ORD-{i}" for i in range(1, len(df_clean) + 1)]
    fact_sales["OrderDate"] = pd.to_datetime(df_clean[date_col]).dt.strftime("%Y-%m-%d")
    fact_sales["CustomerID"] = df_clean[cust_id] if cust_id else 1
    fact_sales["ProductID"] = df_clean[prod_id] if prod_id else 1
    fact_sales["RegionID"] = df_clean["RegionID"]
    fact_sales["Sales"] = df_clean[sales_col].round(2) if sales_col else 0.0
    fact_sales["Profit"] = df_clean[profit_col].round(2) if profit_col else 0.0
    fact_sales["Quantity"] = df_clean[qty_col].astype(int) if qty_col else 1
    fact_sales["Discount"] = df_clean[disc_col].round(3) if disc_col else 0.0

    # Save to disk
    paths = {
        "fact_sales": str(output_dir / "fact_sales.csv"),
        "dim_customer": str(output_dir / "dim_customer.csv"),
        "dim_product": str(output_dir / "dim_product.csv"),
        "dim_date": str(output_dir / "dim_date.csv"),
        "dim_region": str(output_dir / "dim_region.csv"),
    }

    fact_sales.to_csv(paths["fact_sales"], index=False)
    dim_customer.to_csv(paths["dim_customer"], index=False)
    dim_product.to_csv(paths["dim_product"], index=False)
    dim_date.to_csv(paths["dim_date"], index=False)
    dim_region.to_csv(paths["dim_region"], index=False)

    return {
        "fact_sales_rows": len(fact_sales),
        "dim_customer_rows": len(dim_customer),
        "dim_product_rows": len(dim_product),
        "dim_date_rows": len(dim_date),
        "dim_region_rows": len(dim_region),
        "output_directory": str(output_dir)
    }
