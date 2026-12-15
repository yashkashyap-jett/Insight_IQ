"""
=============================================================================
INSIGHTIQ: AI-POWERED BUSINESS INTELLIGENCE & DECISION INTELLIGENCE PLATFORM
=============================================================================
A modern, enterprise-grade Data Analytics & BI SaaS Application.
Built with Streamlit, Plotly, Pandas, SQLite, Gemini AI, and Power BI.
"""
import streamlit as st
import pandas as pd
import numpy as np
import io
import os
from datetime import datetime
from pathlib import Path

# Local configuration and modules
from config.settings import THEME_COLORS, GEMINI_API_KEY, DATABASE_PATH, EXPORTS_DIR
from src.ingestion.loader import (
    load_file,
    inspect_dataset,
    validate_dataset,
    generate_superstore_demo_data
)
from src.cleaning.cleaner import detect_quality_issues, clean_dataset
from src.database.db import save_dataframe_to_sqlite, execute_query
from src.analytics.kpis import calculate_executive_kpis
from src.analytics.eda import compute_descriptive_stats, compute_correlation_matrix, get_categorical_cardinality
from src.analytics.customer_analysis import compute_rfm_segmentation
from src.analytics.product_analysis import (
    compute_pareto_analysis,
    compute_discount_impact,
    compute_top_and_bottom_products
)
from src.analytics.forecasting import forecast_next_3_months
from src.analytics.powerbi_export import generate_powerbi_star_schema
from src.ai.analyst import generate_executive_briefing, ask_business_question
from src.visualization.charts import (
    create_revenue_trend_chart,
    create_category_bar_chart,
    create_regional_sales_chart,
    create_rfm_scatter_chart,
    create_pareto_chart,
    create_discount_margin_chart,
    create_forecast_chart,
    create_correlation_heatmap
)

# ---------------------------------------------------------------------------
# STREAMLIT PAGE CONFIGURATION
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="InsightIQ | AI Business Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------------------------
# CUSTOM CSS: ENTERPRISE DARK NAVY SAAS DESIGN SYSTEM
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    /* Dark Navy Background */
    .stApp {
        background-color: #0B0F19;
        color: #F9FAFB;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #1F2937;
    }

    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #111827 0%, #1F2937 100%);
        border: 1px solid #374151;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3), 0 2px 4px -1px rgba(0, 0, 0, 0.2);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        border-color: #6366F1;
        transform: translateY(-2px);
    }
    .metric-title {
        color: #9CA3AF;
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
    }
    .metric-value {
        color: #F9FAFB;
        font-size: 1.85rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin-bottom: 4px;
    }
    .metric-delta-pos {
        color: #10B981;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .metric-delta-neg {
        color: #F43F5E;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .metric-delta-neutral {
        color: #9CA3AF;
        font-size: 0.85rem;
    }

    /* Section Headers */
    .section-header {
        font-size: 1.25rem;
        font-weight: 700;
        color: #F9FAFB;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    /* Badges */
    .badge-demo {
        background-color: rgba(99, 102, 241, 0.2);
        color: #A5B4FC;
        border: 1px solid #6366F1;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-live {
        background-color: rgba(16, 185, 129, 0.2);
        color: #6EE7B7;
        border: 1px solid #10B981;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    /* AI Message Box */
    .ai-response-box {
        background: #111827;
        border-left: 4px solid #6366F1;
        border-radius: 8px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.2);
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# SESSION STATE INITIALIZATION
# ---------------------------------------------------------------------------
if "raw_df" not in st.session_state:
    # Initialize with default synthetic Superstore demo dataset
    demo_df = generate_superstore_demo_data(num_records=1200, random_seed=42)
    st.session_state["raw_df"] = demo_df
    st.session_state["df"] = demo_df.copy()
    st.session_state["is_demo"] = True
    st.session_state["dataset_name"] = "Superstore Retail Demo (Synthetic)"
    st.session_state["cleaned"] = False
    st.session_state["cleaning_report"] = None
    # Save demo to SQLite
    save_dataframe_to_sqlite(demo_df, table_name="sales_data")

if "gemini_key" not in st.session_state:
    sec_key = ""
    try:
        if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
            sec_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    st.session_state["gemini_key"] = sec_key or GEMINI_API_KEY


# ---------------------------------------------------------------------------
# SIDEBAR NAVIGATION & GLOBAL CONTROLS
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;">
        <div style="background: #6366F1; width: 34px; height: 34px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 1.2rem;">⚡</div>
        <div>
            <div style="font-size: 1.15rem; font-weight: 800; letter-spacing: -0.01em;">InsightIQ</div>
            <div style="font-size: 0.75rem; color: #9CA3AF;">Decision Intelligence Platform</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Active dataset status badge
    if st.session_state.get("is_demo", True):
        st.markdown(f'<span class="badge-demo">SYNTHETIC DEMO</span> &nbsp; <small style="color:#9CA3AF;">{len(st.session_state["df"]):,} rows</small>', unsafe_allow_html=True)
    else:
        st.markdown(f'<span class="badge-live">CUSTOM DATA</span> &nbsp; <small style="color:#9CA3AF;">{len(st.session_state["df"]):,} rows</small>', unsafe_allow_html=True)

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # Page Navigation
    page = st.radio(
        "Navigation",
        [
            "📊 Executive Dashboard",
            "🔍 Data Explorer",
            "🧹 Data Cleaning",
            "📈 Sales Analytics",
            "👥 Customer Analytics",
            "🤖 Gemini AI Analyst",
            "🔮 Sales Forecasting",
            "📁 Power BI & Exports"
        ],
        index=0
    )

    st.markdown("---")

    # Global Filters (Applicable across all analytical views)
    st.markdown("<small style='font-weight: 600; color: #9CA3AF; text-transform: uppercase;'>Global Data Filters</small>", unsafe_allow_html=True)
    current_df = st.session_state["df"]
    
    # Region filter
    selected_regions = []
    if "region" in current_df.columns:
        all_regions = sorted(current_df["region"].dropna().unique().tolist())
        selected_regions = st.multiselect("Region", options=all_regions, default=all_regions)

    # Category filter
    selected_categories = []
    if "category" in current_df.columns:
        all_cats = sorted(current_df["category"].dropna().unique().tolist())
        selected_categories = st.multiselect("Category", options=all_cats, default=all_cats)

    # Segment filter
    selected_segments = []
    if "segment" in current_df.columns:
        all_segs = sorted(current_df["segment"].dropna().unique().tolist())
        selected_segments = st.multiselect("Customer Segment", options=all_segs, default=all_segs)

    st.markdown("---")

    # Gemini API Key Input
    with st.expander("🔑 AI Settings"):
        entered_key = st.text_input(
            "Gemini API Key",
            value=st.session_state.get("gemini_key", ""),
            type="password",
            help="Your API key is never stored or transmitted to external servers. It is used solely for client-side Gemini requests."
        )
        if entered_key != st.session_state.get("gemini_key", ""):
            st.session_state["gemini_key"] = entered_key
            os.environ["GEMINI_API_KEY"] = entered_key
            st.success("API Key updated!")


# ---------------------------------------------------------------------------
# APPLY GLOBAL FILTERS
# ---------------------------------------------------------------------------
filtered_df = current_df.copy()
if selected_regions and "region" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["region"].isin(selected_regions)]
if selected_categories and "category" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["category"].isin(selected_categories)]
if selected_segments and "segment" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["segment"].isin(selected_segments)]

# Top Navigation Status Ribbon
st.markdown(f"""
<div style="display: flex; justify-content: space-between; align-items: center; background: #111827; border: 1px solid #1F2937; border-radius: 8px; padding: 10px 18px; margin-bottom: 22px;">
    <div style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap;">
        <span style="font-weight: 700; color: #F9FAFB; font-size: 0.9rem;">Dataset:</span>
        <span style="color: #A5B4FC; font-size: 0.9rem; font-weight: 600;">{st.session_state.get('dataset_name', 'Superstore Retail Demo')}</span>
        <span class="{'badge-demo' if st.session_state.get('is_demo', True) else 'badge-live'}">{'🟣 SYNTHETIC DEMO DATA' if st.session_state.get('is_demo', True) else '🟢 VERIFIED LIVE DATA'}</span>
    </div>
    <div style="font-size: 0.85rem; color: #9CA3AF;">
        Active Records: <b style="color: #F9FAFB;">{len(filtered_df):,}</b> / {len(st.session_state['df']):,} total
    </div>
</div>
""", unsafe_allow_html=True)

if filtered_df.empty:
    st.warning("⚠️ **No records match your selected filters.** Please select at least one Region, Category, or Customer Segment in the sidebar to populate dashboard visuals.")
    st.stop()


# ===========================================================================
# PAGE 1: EXECUTIVE DASHBOARD
# ===========================================================================
if page == "📊 Executive Dashboard":
    st.markdown("### 📊 Executive Leadership Dashboard")
    st.caption("Consolidated commercial performance, operational margins, and cross-functional momentum.")

    kpis = calculate_executive_kpis(filtered_df)

    # 4 Executive KPI Cards
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        mom_rev = kpis.get("mom_revenue_growth_pct")
        delta_html = f'<span class="{"metric-delta-pos" if (mom_rev or 0) >= 0 else "metric-delta-neg"}">{"↑" if (mom_rev or 0) >= 0 else "↓"} {abs(mom_rev or 0):.1f}% MoM</span>' if mom_rev is not None else '<span class="metric-delta-neutral">Baseline period</span>'
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Total Revenue</div>
            <div class="metric-value">${kpis['total_revenue']:,.2f}</div>
            <div>{delta_html}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        margin = kpis.get("profit_margin_pct", 0.0)
        margin_html = f'<span class="{"metric-delta-pos" if margin >= 15 else "metric-delta-neg"}">{margin:.1f}% Profit Margin</span>'
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Operating Profit</div>
            <div class="metric-value">${kpis['total_profit']:,.2f}</div>
            <div>{margin_html}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Total Orders & AOV</div>
            <div class="metric-value">{kpis['total_orders']:,}</div>
            <div><span class="metric-delta-neutral">AOV: <b>${kpis['avg_order_value']:,.2f}</b></span></div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Customer Reach</div>
            <div class="metric-value">{kpis['total_customers']:,}</div>
            <div><span class="metric-delta-neutral">Units Sold: <b>{kpis['total_units']:,}</b></span></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

    # Visual Row 1: Revenue & Profit Monthly Trajectory + Regional Donut
    c1, c2 = st.columns([2, 1])
    with c1:
        st.plotly_chart(create_revenue_trend_chart(filtered_df), use_container_width=True)
    with c2:
        st.plotly_chart(create_regional_sales_chart(filtered_df), use_container_width=True)

    # Visual Row 2: Category Breakdown + Top 5 Revenue Leaders
    c3, c4 = st.columns([1, 1])
    with c3:
        st.plotly_chart(create_category_bar_chart(filtered_df), use_container_width=True)
    with c4:
        st.markdown("<div class='section-header'>🏆 Top 5 Revenue Drivers</div>", unsafe_allow_html=True)
        top_items = compute_top_and_bottom_products(filtered_df, n=5)["top_revenue"]
        if not top_items.empty:
            st.dataframe(
                top_items.rename(columns={"product_name": "Product", "total_sales": "Revenue ($)", "total_profit": "Profit ($)", "margin_pct": "Margin %"}),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Product breakdown data unavailable.")


# ===========================================================================
# PAGE 2: DATA EXPLORER
# ===========================================================================
elif page == "🔍 Data Explorer":
    st.markdown("### 🔍 Data Ingestion & Schema Explorer")
    st.caption("Upload transactional datasets (CSV, Excel) or inspect schema attributes, memory footprints, and statistics.")

    # Ingestion Controls
    with st.expander("📥 Upload New Dataset or Reload Demo Data", expanded=st.session_state.get("is_demo", True)):
        col_up, col_demo = st.columns([2, 1])
        with col_up:
            uploaded_file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])
            if uploaded_file is not None:
                new_df, err = load_file(uploaded_file, uploaded_file.name)
                if err:
                    st.error(err)
                else:
                    is_valid, msgs = validate_dataset(new_df)
                    for m in msgs:
                        st.warning(m)
                    if is_valid:
                        st.session_state["raw_df"] = new_df
                        st.session_state["df"] = new_df.copy()
                        st.session_state["is_demo"] = False
                        st.session_state["dataset_name"] = uploaded_file.name
                        save_dataframe_to_sqlite(new_df, table_name="sales_data")
                        st.success(f"Successfully loaded '{uploaded_file.name}' ({len(new_df):,} rows).")
                        st.rerun()

        with col_demo:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if st.button("🔄 Reset to Superstore Demo Data"):
                demo = generate_superstore_demo_data(1200)
                st.session_state["raw_df"] = demo
                st.session_state["df"] = demo.copy()
                st.session_state["is_demo"] = True
                st.session_state["dataset_name"] = "Superstore Retail Demo (Synthetic)"
                save_dataframe_to_sqlite(demo, table_name="sales_data")
                st.success("Reset to standard demo data!")
                st.rerun()

    # Dataset Inspection Metrics
    info = inspect_dataset(filtered_df)
    quality = detect_quality_issues(filtered_df)

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Total Records", f"{info['row_count']:,}")
    m2.metric("Total Columns", f"{info['column_count']}")
    m3.metric("Memory Footprint", f"{info['memory_mb']} MB")
    m4.metric("Data Quality Score", f"{quality['quality_score']}/100")
    m5.metric("Duplicate Rows", f"{info['duplicate_rows']}")

    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

    # Interactive Table Preview
    st.markdown("<div class='section-header'>📋 Dataset Preview & Search</div>", unsafe_allow_html=True)
    st.dataframe(filtered_df.head(100), use_container_width=True)

    # Statistical Summaries
    st.markdown("<div class='section-header'>📐 Descriptive Statistics & Distributions</div>", unsafe_allow_html=True)
    desc_stats = compute_descriptive_stats(filtered_df)
    if not desc_stats.empty:
        st.dataframe(desc_stats, use_container_width=True, hide_index=True)

    # Correlation Matrix
    st.markdown("<div class='section-header'>🔗 Feature Correlation Heatmap</div>", unsafe_allow_html=True)
    corr = compute_correlation_matrix(filtered_df)
    if not corr.empty:
        st.plotly_chart(create_correlation_heatmap(corr), use_container_width=True)


# ===========================================================================
# PAGE 3: DATA CLEANING
# ===========================================================================
elif page == "🧹 Data Cleaning":
    st.markdown("### 🧹 Automated Data Quality & Cleaning Studio")
    st.caption("Detect anomalies, impute missing values, clip statistical outliers, and verify before/after quality scores.")

    issues = detect_quality_issues(st.session_state["df"])

    c1, c2, c3 = st.columns(3)
    c1.metric("Current Quality Score", f"{issues['quality_score']}/100")
    c2.metric("Duplicate Records", f"{issues['duplicate_count']:,}")
    c3.metric("Columns with Missing Data", f"{len(issues['missing_summary'])}")

    if issues["missing_summary"]:
        st.markdown("<div class='section-header'>⚠️ Detected Missing Values</div>", unsafe_allow_html=True)
        missing_df = pd.DataFrame([
            {"Column": col, "Missing Count": d["missing_count"], "Missing %": f"{d['missing_percentage']}%", "Data Type": d["dtype"]}
            for col, d in issues["missing_summary"].items()
        ])
        st.dataframe(missing_df, use_container_width=True, hide_index=True)

    if issues["outlier_summary"]:
        st.markdown("<div class='section-header'>📊 Detected Statistical Outliers (IQR Method)</div>", unsafe_allow_html=True)
        outlier_df = pd.DataFrame([
            {"Column": col, "Outlier Count": d["outlier_count"], "Outlier %": f"{d['outlier_percentage']}%", "Lower Fence": d["lower_fence"], "Upper Fence": d["upper_fence"]}
            for col, d in issues["outlier_summary"].items()
        ])
        st.dataframe(outlier_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("<div class='section-header'>⚙️ Cleaning Strategy Controls</div>", unsafe_allow_html=True)

    col_opt1, col_opt2 = st.columns(2)
    with col_opt1:
        drop_dups = st.checkbox("Deduplicate identical records", value=True)
        trim_txt = st.checkbox("Trim text whitespace & standardize null strings", value=True)
    with col_opt2:
        missing_strat = st.selectbox(
            "Missing Value Strategy",
            options=["impute_smart", "drop_rows", "keep"],
            format_func=lambda x: "Smart Imputation (Median for numbers, Mode for text)" if x == "impute_smart" else ("Drop rows with nulls" if x == "drop_rows" else "Keep unchanged")
        )
        clip_outliers = st.checkbox("Clip extreme numerical outliers to IQR fences", value=False)

    if st.button("🚀 Apply Automated Cleaning", type="primary"):
        cleaned_data, report = clean_dataset(
            st.session_state["df"],
            drop_duplicates=drop_dups,
            missing_strategy=missing_strat,
            trim_strings=trim_txt,
            handle_outliers=clip_outliers
        )
        st.session_state["df"] = cleaned_data
        st.session_state["cleaning_report"] = report
        st.session_state["cleaned"] = True
        save_dataframe_to_sqlite(cleaned_data, table_name="sales_data")
        st.success("Dataset successfully cleaned and persisted to database!")

    # Display Report if available
    report = st.session_state.get("cleaning_report")
    if report:
        st.markdown("<div class='section-header'>✅ Cleaning Verification Audit</div>", unsafe_allow_html=True)
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Rows Retained", f"{report['final_rows']:,}", delta=f"-{report['rows_removed']}" if report['rows_removed'] else "0")
        r2.metric("Missing Cells Removed", f"{report['missing_before'] - report['missing_after']:,}")
        r3.metric("Duplicates Purged", f"{report['duplicates_before'] - report['duplicates_after']:,}")
        r4.metric("Post-Cleaning Quality Score", f"{report['post_quality_score']}/100")

        st.markdown("**Actions Executed:**")
        for act in report["actions_taken"]:
            st.write(f"- {act}")

        # Download Cleaned Dataset
        csv_buffer = io.StringIO()
        st.session_state["df"].to_csv(csv_buffer, index=False)
        st.download_button(
            label="📥 Download Cleaned CSV",
            data=csv_buffer.getvalue(),
            file_name="insightiq_cleaned_dataset.csv",
            mime="text/csv"
        )


# ===========================================================================
# PAGE 4: SALES ANALYTICS
# ===========================================================================
elif page == "📈 Sales Analytics":
    st.markdown("### 📈 Sales & Revenue Analytics")
    st.caption("Deep dive into category profitability, discount sensitivity, and product revenue concentration.")

    # Pareto 80/20 Analysis
    st.markdown("<div class='section-header'>⚖️ Pareto 80/20 Revenue Concentration</div>", unsafe_allow_html=True)
    pareto_df, pareto_summary = compute_pareto_analysis(filtered_df)
    
    if pareto_summary:
        p1, p2, p3 = st.columns(3)
        p1.metric("Total Catalog SKUs", f"{pareto_summary['total_unique_products']:,}")
        p2.metric("Products Driving 80% Revenue", f"{pareto_summary['products_generating_80_pct']:,} ({pareto_summary['product_pct_generating_80_pct']}%)")
        p3.metric("Top Product Revenue", f"${pareto_summary['top_product_revenue']:,.2f}")

    if not pareto_df.empty:
        st.plotly_chart(create_pareto_chart(pareto_df), use_container_width=True)

    st.markdown("---")

    # Discount vs Profitability Sensitivity
    st.markdown("<div class='section-header'>🏷️ Discount Sensitivity & Margin Erosion</div>", unsafe_allow_html=True)
    st.caption("Evaluate operating profit margin across different discount depth tiers.")
    disc_impact = compute_discount_impact(filtered_df)
    
    col_d1, col_d2 = st.columns([3, 2])
    with col_d1:
        if not disc_impact.empty:
            st.plotly_chart(create_discount_margin_chart(disc_impact), use_container_width=True)
    with col_d2:
        if not disc_impact.empty:
            st.markdown("<div style='height: 25px;'></div>", unsafe_allow_html=True)
            st.dataframe(
                disc_impact.rename(columns={
                    "discount_tier": "Discount Tier",
                    "orders_count": "Orders",
                    "total_revenue": "Sales ($)",
                    "total_profit": "Profit ($)",
                    "profit_margin_pct": "Margin %"
                }),
                use_container_width=True,
                hide_index=True
            )

    st.markdown("---")

    # Bottom 10 Loss Leaders
    st.markdown("<div class='section-header'>⚠️ Profit Erosion Alert: Top Loss-Making Products</div>", unsafe_allow_html=True)
    loss_items = compute_top_and_bottom_products(filtered_df, n=10)["bottom_profit"]
    if not loss_items.empty:
        st.dataframe(
            loss_items.rename(columns={
                "product_name": "Product Name",
                "total_sales": "Sales ($)",
                "total_profit": "Net Loss ($)",
                "margin_pct": "Margin %"
            }),
            use_container_width=True,
            hide_index=True
        )


# ===========================================================================
# PAGE 5: CUSTOMER ANALYTICS
# ===========================================================================
elif page == "👥 Customer Analytics":
    st.markdown("### 👥 Customer Intelligence & RFM Segmentation")
    st.caption("Customer lifetime value, loyalty tier clustering, and retention behavior.")

    rfm_df, rfm_summary = compute_rfm_segmentation(filtered_df)

    if rfm_summary:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Analyzed Customers", f"{rfm_summary['total_analyzed_customers']:,}")
        c2.metric("Repeat Customers", f"{rfm_summary['repeat_customers']:,}")
        c3.metric("Repeat Purchase Rate", f"{rfm_summary['repeat_rate_pct']:.1f}%")
        c4.metric("Avg Customer Lifetime Spend", f"${rfm_summary['avg_clv']:,.2f}")

    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

    # RFM Matrix Scatter Plot
    if not rfm_df.empty:
        st.plotly_chart(create_rfm_scatter_chart(rfm_df), use_container_width=True)

        st.markdown("<div class='section-header'>🎖️ Customer Loyalty Tier Breakdown</div>", unsafe_allow_html=True)
        seg_counts = rfm_df["customer_segment"].value_counts().reset_index()
        seg_counts.columns = ["Segment Tier", "Customer Count"]
        seg_rev = rfm_df.groupby("customer_segment")["monetary"].sum().reset_index()
        seg_rev.columns = ["Segment Tier", "Total Spend ($)"]
        merged_seg = seg_counts.merge(seg_rev, on="Segment Tier")
        merged_seg["Avg Spend ($)"] = (merged_seg["Total Spend ($)"] / merged_seg["Customer Count"]).round(2)
        
        st.dataframe(merged_seg, use_container_width=True, hide_index=True)


# ===========================================================================
# PAGE 6: GEMINI AI ANALYST
# ===========================================================================
elif page == "🤖 Gemini AI Analyst":
    st.markdown("### 🤖 Gemini AI Business Analyst & Strategic Advisor")
    st.caption("Grounded natural language insights powered by verified calculations and zero fabrication.")

    has_key = bool(st.session_state.get("gemini_key"))
    if has_key:
        st.markdown('<span class="badge-live">GEMINI AI CONNECTED</span> &nbsp; <small style="color:#9CA3AF;">Model: gemini-2.5-flash</small>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="badge-demo">HEURISTIC ENGINE ACTIVE</span> &nbsp; <small style="color:#9CA3AF;">Enter GEMINI_API_KEY in sidebar to unlock live LLM analysis</small>', unsafe_allow_html=True)

    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

    # 1. Automated Executive Briefing
    if st.button("📋 Generate Automated Executive Briefing", type="primary"):
        with st.spinner("Analyzing verified metrics and generating executive briefing..."):
            briefing = generate_executive_briefing(filtered_df, api_key=st.session_state.get("gemini_key"))
            st.session_state["last_briefing"] = briefing

    if "last_briefing" in st.session_state:
        b = st.session_state["last_briefing"]
        st.markdown(f"""
        <div class="ai-response-box">
            <div style="font-size: 0.8rem; color: #818CF8; font-weight: 700; text-transform: uppercase; margin-bottom: 8px;">Source: {b['source']}</div>
            {b['content']}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # 2. Conversational Business Q&A
    st.markdown("<div class='section-header'>💬 Ask InsightIQ Business Questions</div>", unsafe_allow_html=True)
    st.caption("Select a prompt template or enter a custom question below:")

    col_q1, col_q2 = st.columns(2)
    with col_q1:
        if st.button("❓ Which product categories have the highest profit margins?"):
            st.session_state["active_q"] = "Which product categories have the highest profit margins and which are suffering margin compression?"
        if st.button("❓ Why is our profit eroding at higher discount tiers?"):
            st.session_state["active_q"] = "Why is our profit margin collapsing at higher discount tiers and what threshold is dangerous?"
    with col_q2:
        if st.button("❓ What are our top 3 business risks for next quarter?"):
            st.session_state["active_q"] = "Based on our current dataset, what are the top 3 commercial or operational risks facing the business?"
        if st.button("❓ How can we convert 'At Risk' customers into 'Champions'?"):
            st.session_state["active_q"] = "What marketing and product strategies should we use to re-engage 'At Risk' customers and boost repeat order rate?"

    user_query = st.text_input("Enter your business question:", value=st.session_state.get("active_q", ""))

    if st.button("⚡ Submit Question"):
        if not user_query.strip():
            st.warning("Please enter a business question.")
        else:
            with st.spinner("Consulting verified metrics and synthesizing recommendations..."):
                resp = ask_business_question(filtered_df, user_query, api_key=st.session_state.get("gemini_key"))
                if resp["success"]:
                    st.markdown(f"""
                    <div class="ai-response-box">
                        <div style="font-size: 0.8rem; color: #10B981; font-weight: 700; text-transform: uppercase; margin-bottom: 8px;">Grounded Gemini Response</div>
                        {resp['content']}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.error(resp["error"])


# ===========================================================================
# PAGE 7: SALES FORECASTING
# ===========================================================================
elif page == "🔮 Sales Forecasting":
    st.markdown("### 🔮 Sales Forecasting & Predictive Trajectory")
    st.caption("Explainable time-series projection with holdout backtesting and statistical confidence intervals.")

    fc_df, diag = forecast_next_3_months(filtered_df)

    if fc_df is not None:
        # Diagnostic Metric Cards
        d1, d2, d3, d4 = st.columns(4)
        d1.metric("Historical Months", f"{diag['historical_months_count']} months")
        d2.metric("Backtest MAPE", f"{diag['backtest_mape_pct']:.1f}%", help="Mean Absolute Percentage Error evaluated on holdout backtest months")
        d3.metric("Backtest RMSE", f"${diag['backtest_rmse']:,.2f}")
        d4.metric("Trend Slope", f"${diag['monthly_trend_slope']:+,.2f}/mo", delta=diag["trend_direction"])

        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

        # Plot Forecast Chart
        st.plotly_chart(create_forecast_chart(fc_df), use_container_width=True)

        # Future 3-Month Numbers Table
        st.markdown("<div class='section-header'>📅 3-Month Forward Projections</div>", unsafe_allow_html=True)
        fc_future = fc_df[fc_df["is_forecast"]][["period", "forecast_sales", "lower_bound", "upper_bound"]]
        st.dataframe(
            fc_future.rename(columns={
                "period": "Period",
                "forecast_sales": "Projected Sales ($)",
                "lower_bound": "Lower Bound (80% CI)",
                "upper_bound": "Upper Bound (80% CI)"
            }),
            use_container_width=True,
            hide_index=True
        )

        # Model Transparency & Assumptions
        with st.expander("ℹ️ Model Architecture & Limitation Disclosures"):
            st.markdown(f"**Model Type**: {diag['model_name']}")
            st.markdown("**Known Assumptions & Limitations**:")
            for lim in diag["limitations"]:
                st.write(f"- {lim}")
    else:
        st.warning(diag.get("error", "Unable to compute forecast."))


# ===========================================================================
# PAGE 8: REPORTS & EXPORTS
# ===========================================================================
elif page == "📁 Power BI & Exports":
    st.markdown("### 📁 Power BI Star Schema & Analytical Exports")
    st.caption("Generate analysis-ready normalized Star Schema CSV files and DAX measures for Power BI Desktop.")

    # Generate Power BI Star Schema
    if st.button("📦 Generate Power BI Star Schema Tables", type="primary"):
        with st.spinner("Generating fact and dimension tables in data/exports/..."):
            export_stats = generate_powerbi_star_schema(filtered_df)
            st.session_state["pbi_export_stats"] = export_stats
            st.success("Successfully generated Star Schema CSV files in 'data/exports/'!")

    if "pbi_export_stats" in st.session_state:
        stats = st.session_state["pbi_export_stats"]
        e1, e2, e3, e4, e5 = st.columns(5)
        e1.metric("fact_sales", f"{stats['fact_sales_rows']:,} rows")
        e2.metric("dim_customer", f"{stats['dim_customer_rows']:,} rows")
        e3.metric("dim_product", f"{stats['dim_product_rows']:,} rows")
        e4.metric("dim_date", f"{stats['dim_date_rows']:,} rows")
        e5.metric("dim_region", f"{stats['dim_region_rows']:,} rows")

    st.markdown("---")

    # Download Buttons for Generated Exports
    st.markdown("<div class='section-header'>⬇️ Direct File Downloads</div>", unsafe_allow_html=True)
    c_d1, c_d2 = st.columns(2)

    with c_d1:
        # Full Dataset
        buf_all = io.StringIO()
        filtered_df.to_csv(buf_all, index=False)
        st.download_button(
            "📥 Download Filtered Dataset (CSV)",
            data=buf_all.getvalue(),
            file_name="insightiq_filtered_data.csv",
            mime="text/csv"
        )

        # Fact Sales if exists
        fact_path = EXPORTS_DIR / "fact_sales.csv"
        if fact_path.exists():
            with open(fact_path, "r") as f:
                st.download_button("📥 Download fact_sales.csv", data=f.read(), file_name="fact_sales.csv", mime="text/csv")

    with c_d2:
        # Customer and Product Dimensions
        cust_path = EXPORTS_DIR / "dim_customer.csv"
        if cust_path.exists():
            with open(cust_path, "r") as f:
                st.download_button("📥 Download dim_customer.csv", data=f.read(), file_name="dim_customer.csv", mime="text/csv")

        prod_path = EXPORTS_DIR / "dim_product.csv"
        if prod_path.exists():
            with open(prod_path, "r") as f:
                st.download_button("📥 Download dim_product.csv", data=f.read(), file_name="dim_product.csv", mime="text/csv")

    st.markdown("---")

    # Power BI Setup & DAX Reference
    st.markdown("<div class='section-header'>📐 Power BI Data Model & DAX Library</div>", unsafe_allow_html=True)
    with st.expander("View DAX Measures Library"):
        dax_file = Path("powerbi/measures.dax")
        if dax_file.exists():
            st.code(dax_file.read_text(), language="sql")
        else:
            st.info("DAX measures file will appear here.")

    with st.expander("View Star Schema Documentation & Relationships"):
        schema_file = Path("powerbi/data_model.md")
        if schema_file.exists():
            st.markdown(schema_file.read_text())

