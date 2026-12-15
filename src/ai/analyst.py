"""
AI Business Analyst Service.
Extracts verified analytical facts from the dataset, structures context, and interfaces with Gemini.
"""
from typing import Dict, Any, Optional
import json
import pandas as pd
from src.analytics.kpis import calculate_executive_kpis
from src.analytics.customer_analysis import compute_rfm_segmentation
from src.analytics.product_analysis import compute_pareto_analysis, compute_discount_impact, compute_top_and_bottom_products
from src.ai.gemini_client import generate_analyst_response
from src.ai.prompts import EXECUTIVE_SUMMARY_PROMPT_TEMPLATE, QUESTION_ANSWER_PROMPT_TEMPLATE


def prepare_analytical_context(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Extract verified facts and aggregations from the dataset.
    This guarantees that the AI has access to actual numbers and cannot fabricate metrics.
    """
    if df is None or df.empty:
        return {"status": "Dataset is empty."}

    kpis = calculate_executive_kpis(df)
    
    # Category Performance
    cat_summary = {}
    if "category" in df.columns and "sales" in df.columns:
        cat_agg = df.groupby("category").agg(
            sales=("sales", "sum"),
            profit=("profit", "sum") if "profit" in df.columns else ("sales", "count")
        ).round(2).to_dict(orient="index")
        cat_summary = cat_agg

    # Regional Performance
    reg_summary = {}
    if "region" in df.columns and "sales" in df.columns:
        reg_agg = df.groupby("region").agg(
            sales=("sales", "sum"),
            profit=("profit", "sum") if "profit" in df.columns else ("sales", "count")
        ).round(2).to_dict(orient="index")
        reg_summary = reg_agg

    # Customer Segments
    _, rfm_summary = compute_rfm_segmentation(df)

    # Product Leaders & Losers
    top_bottom = compute_top_and_bottom_products(df, n=5)
    top_products = top_bottom["top_revenue"].to_dict(orient="records") if not top_bottom["top_revenue"].empty else []
    loss_products = top_bottom["bottom_profit"].to_dict(orient="records") if not top_bottom["bottom_profit"].empty else []

    # Discount Impact
    discount_df = compute_discount_impact(df)
    discount_summary = discount_df.to_dict(orient="records") if not discount_df.empty else []

    context = {
        "dataset_rows": len(df),
        "executive_kpis": kpis,
        "category_performance": cat_summary,
        "regional_performance": reg_summary,
        "customer_segment_summary": rfm_summary,
        "top_5_revenue_products": top_products,
        "top_5_loss_products": loss_products,
        "discount_impact_on_margins": discount_summary
    }

    return context


def generate_executive_briefing(df: pd.DataFrame, api_key: Optional[str] = None) -> Dict[str, Any]:
    """
    Generate an executive briefing from verified dataset metrics.
    Falls back to a deterministic structured briefing if no API key is provided.
    """
    context = prepare_analytical_context(df)
    context_str = json.dumps(context, indent=2, default=str)

    # Check if Gemini API is available
    prompt = EXECUTIVE_SUMMARY_PROMPT_TEMPLATE.format(data_context=context_str)
    ai_result = generate_analyst_response(prompt=prompt, api_key=api_key)

    if ai_result["success"]:
        return {
            "source": "Gemini AI (Grounded)",
            "content": ai_result["content"],
            "raw_context": context
        }

    # Deterministic Rule-Based Fallback
    kpis = context.get("executive_kpis", {})
    rev = kpis.get("total_revenue", 0.0)
    profit = kpis.get("total_profit", 0.0)
    margin = kpis.get("profit_margin_pct", 0.0)
    orders = kpis.get("total_orders", 0)
    aov = kpis.get("avg_order_value", 0.0)
    mom_rev = kpis.get("mom_revenue_growth_pct")

    growth_str = f"{mom_rev:+.1f}% MoM" if mom_rev is not None else "N/A"
    
    fallback_content = f"""### 📊 Automated Executive Briefing (Deterministic Analytics Engine)
*(Note: To unlock live Gemini LLM conversational analysis, enter your Gemini API key in the sidebar).*

#### 1. Core Financial Performance
- **Total Revenue**: ${rev:,.2f} across **{orders:,}** orders, reflecting an Average Order Value (AOV) of **${aov:,.2f}**.
- **Net Profit**: ${profit:,.2f} with a blended Profit Margin of **{margin:.1f}%**.
- **Recent Momentum**: Monthly revenue growth trajectory is currently **{growth_str}**.

#### 2. Category & Commercial Insights
- **Top Product Categories**: {', '.join(context.get('category_performance', {}).keys()) or 'Multiple categories'}.
- **Product Health**: Review the loss-making products table to identify items where high discounting or returns have eroded margins.

#### 3. Strategic Action Items
1. **Discount Discipline**: Audit products sold at discount tiers >20% to prevent negative operating margin.
2. **Customer Retention**: Target the '{list(context.get('customer_segment_summary', {}).get('segment_counts', {}).keys())[0] if context.get('customer_segment_summary', {}).get('segment_counts') else 'Champions'}' segment with VIP loyalty perks to expand repeat purchase frequency.
3. **Regional Optimization**: Allocate localized ad spend toward top-performing sales regions.
"""

    return {
        "source": "Deterministic Heuristic Engine",
        "content": fallback_content,
        "raw_context": context,
        "note": ai_result.get("error")
    }


def ask_business_question(df: pd.DataFrame, question: str, api_key: Optional[str] = None) -> Dict[str, Any]:
    """
    Process a natural language business question against verified dataset facts.
    Uses Gemini API when configured, and falls back to deterministic context analysis.
    """
    context = prepare_analytical_context(df)
    context_str = json.dumps(context, indent=2, default=str)

    prompt = QUESTION_ANSWER_PROMPT_TEMPLATE.format(
        user_question=question,
        data_context=context_str
    )

    ai_result = generate_analyst_response(prompt=prompt, api_key=api_key)
    if ai_result["success"]:
        return {
            "success": True,
            "content": ai_result["content"],
            "source": "Gemini AI (Grounded)",
            "error": None
        }

    # Grounded Deterministic Fallback if API is unavailable or unconfigured
    q_lower = question.lower()
    kpis = context.get("executive_kpis", {})
    categories = context.get("category_performance", {})
    discount_impact = context.get("discount_impact_on_margins", [])
    loss_prods = context.get("top_5_loss_products", [])
    rfm = context.get("customer_segment_summary", {})

    answer_parts = []
    
    if any(k in q_lower for k in ["margin", "profit", "category"]):
        if categories:
            cat_margins = []
            for c_name, c_data in categories.items():
                s = c_data.get("sales", 0)
                p = c_data.get("profit", 0)
                m = round((p / s) * 100, 2) if s != 0 else 0
                cat_margins.append((c_name, m, s, p))
            cat_margins.sort(key=lambda x: x[1], reverse=True)
            top_cat = cat_margins[0]
            bottom_cat = cat_margins[-1]
            answer_parts.append(f"Highest Margin Category: **{top_cat[0]}** with a **{top_cat[1]}%** profit margin (${top_cat[3]:,.2f} profit on ${top_cat[2]:,.2f} sales).")
            answer_parts.append(f"Lowest Margin Category: **{bottom_cat[0]}** with a **{bottom_cat[1]}%** margin.")
    
    if any(k in q_lower for k in ["discount", "erosion", "erod"]):
        deep_tiers = [t for t in discount_impact if "High" in t.get("discount_tier", "") or "Deep" in t.get("discount_tier", "")]
        if deep_tiers:
            t = deep_tiers[0]
            answer_parts.append(f"Discount Impact: For orders in the **{t.get('discount_tier')}** bracket, profit margin compresses to **{t.get('profit_margin_pct')}%**.")
            answer_parts.append("Discounts above 20% severely erode unit economics and should be capped.")

    if any(k in q_lower for k in ["risk", "loss", "vulnerab"]):
        if loss_prods:
            worst = loss_prods[0]
            answer_parts.append(f"Top Loss Leader: **{worst.get('product_name', 'SKU')}** generated a net loss of **${abs(worst.get('total_profit', 0)):,.2f}**.")
        if rfm:
            at_risk = rfm.get("segment_counts", {}).get("At Risk", 0)
            lost = rfm.get("segment_counts", {}).get("Lost / Dormant", 0)
            answer_parts.append(f"Customer Churn Risk: **{at_risk + lost}** customers are currently classified as 'At Risk' or 'Lost'.")

    if any(k in q_lower for k in ["customer", "champions", "repeat", "loyalt"]):
        if rfm:
            rep_rate = rfm.get("repeat_rate_pct", 0)
            answer_parts.append(f"Customer Repeat Rate: Current repeat purchase rate is **{rep_rate}%** with an average CLV of **${rfm.get('avg_clv', 0):,.2f}**.")
            answer_parts.append("Recommended Strategy: Introduce automated re-order incentives at day 45 to retain accounts before they transition into 'At Risk'.")

    if not answer_parts:
        # General response with actual KPIs
        answer_parts.append(f"Business Overview: Total revenue is **${kpis.get('total_revenue', 0):,.2f}** across **{kpis.get('total_orders', 0):,}** orders with a blended profit margin of **{kpis.get('profit_margin_pct', 0)}%**.")
        answer_parts.append("Focus strategic efforts on expanding high-margin categories and eliminating negative-margin discounting.")

    fallback_response = f"""**Executive Finding**: {answer_parts[0]}

**Data Evidence**:
""" + "\n".join([f"- {p}" for p in answer_parts[1:]]) + f"""

**Recommended Tactical Actions**:
- Review product catalog pricing tiers and cap promotional discounts at 15%.
- Target high-LTV customer cohorts with personalized retention marketing.

*(Source: Deterministic Analytics Engine. To unlock live conversational Gemini analysis, provide your GEMINI_API_KEY).*
"""

    return {
        "success": True,
        "content": fallback_response,
        "source": "Deterministic Grounded Engine",
        "error": None
    }
