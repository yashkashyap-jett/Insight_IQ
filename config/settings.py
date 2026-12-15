"""
InsightIQ Configuration and Settings.
Manages file paths, database connections, Gemini model options, and dataset schemas.
"""
from pathlib import Path
import os
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

# Base project paths
BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXPORTS_DIR = DATA_DIR / "exports"
POWERBI_DIR = BASE_DIR / "powerbi"

# Ensure essential directories exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, EXPORTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Database
DATABASE_PATH = os.getenv("DATABASE_PATH", str(DATA_DIR / "insightiq.db"))

# Gemini API configuration
_gemini_key = ""
try:
    import streamlit as st
    if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
        _gemini_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

GEMINI_API_KEY = _gemini_key or os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Standard Column Name Canonical Mappings (normalizes disparate dataset conventions)
# Candidates are listed in strict priority order (exact match first)
CANONICAL_COLUMNS = {
    # Dates
    "order_date": [
        "order_date", "orderdate", "order_dt", "transaction_date", "trans_date",
        "purchase_date", "sale_date", "sales_date", "day_of_sale", "invoice_date",
        "date", "timestamp"
    ],
    "ship_date": [
        "ship_date", "shipdate", "shipping_date", "delivery_date", "dispatched_date"
    ],
    # Financials & Metrics
    "sales": [
        "sales", "revenue", "gross_amount", "gross_sales", "total_sales",
        "order_amount", "total_amount", "net_sales", "turnover", "gmv", "amount"
    ],
    "profit": [
        "profit", "net_profit", "net_earnings", "earnings", "operating_income",
        "income", "net_income"
    ],
    "quantity": [
        "quantity", "qty", "units", "line_units", "order_units", "items_count", "item_count"
    ],
    "discount": [
        "discount", "disc", "discount_amount", "discount_rate", "discount_pct", "rebate"
    ],
    # Identifiers
    "order_id": [
        "order_id", "orderid", "invoice_no", "invoice_id", "transaction_id",
        "trans_id", "order_num", "order_number"
    ],
    "customer_id": [
        "customer_id", "customerid", "client_id", "user_id", "account_id", "cust_id"
    ],
    "customer_name": [
        "customer_name", "client_name", "customer", "client", "contact_name"
    ],
    "product_id": [
        "product_id", "productid", "item_id", "sku", "product_code", "item_code"
    ],
    "product_name": [
        "product_name", "item_name", "product_title", "title", "product", "item"
    ],
    # Categorization
    "category": [
        "category", "product_category", "department", "dept", "category_name", "merchandise_class"
    ],
    "sub_category": [
        "sub_category", "subcategory", "item_type", "sub_cat", "product_type"
    ],
    "segment": [
        "segment", "customer_segment", "account_type", "market_segment", "customer_tier"
    ],
    # Geography
    "region": [
        "region", "territory", "sales_region", "zone", "market_region"
    ],
    "state": [
        "state", "province", "region_state", "territory_state"
    ],
    "city": [
        "city", "town", "municipality"
    ],
    "country": [
        "country", "nation"
    ]
}

# UI Theme Palette (Dark Navy & Purple/Blue Accents)
THEME_COLORS = {
    "background": "#0B0F19",
    "card_bg": "#111827",
    "card_border": "#1F2937",
    "primary": "#6366F1",      # Indigo/Purple
    "secondary": "#3B82F6",    # Blue
    "accent_cyan": "#06B6D4",  # Cyan
    "accent_green": "#10B981", # Emerald
    "accent_amber": "#F59E0B", # Amber
    "accent_rose": "#F43F5E",  # Rose/Red
    "text_main": "#F9FAFB",
    "text_muted": "#9CA3AF"
}
