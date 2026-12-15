"""
Plotly Chart Factory.
Generates enterprise dark-themed interactive visualizations matching InsightIQ design system.
"""
from typing import Optional
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from config.settings import THEME_COLORS


def apply_dark_theme(fig: go.Figure, height: int = 400) -> go.Figure:
    """
    Apply InsightIQ dark navy SaaS theme to any Plotly figure.
    """
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17, 24, 39, 0.6)",
        font=dict(family="Inter, -apple-system, sans-serif", color=THEME_COLORS["text_main"], size=12),
        margin=dict(l=20, r=20, t=40, b=20),
        height=height,
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="#1F2937",
            font_size=12,
            font_family="Inter, sans-serif",
            font_color="#FFFFFF"
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=11, color=THEME_COLORS["text_muted"])
        ),
        xaxis=dict(
            gridcolor="#1F2937",
            zerolinecolor="#374151",
            showline=True,
            linecolor="#374151",
            tickfont=dict(color=THEME_COLORS["text_muted"])
        ),
        yaxis=dict(
            gridcolor="#1F2937",
            zerolinecolor="#374151",
            showline=True,
            linecolor="#374151",
            tickfont=dict(color=THEME_COLORS["text_muted"])
        )
    )
    return fig


def create_revenue_trend_chart(df: pd.DataFrame) -> go.Figure:
    """
    Monthly Sales and Profit Trend with gradient area fills.
    """
    date_col = next((c for c in ["order_date", "date"] if c in df.columns), None)
    sales_col = next((c for c in ["sales", "revenue"] if c in df.columns), None)
    profit_col = next((c for c in ["profit", "net_profit"] if c in df.columns), None)

    if not date_col or not sales_col or df.empty:
        fig = go.Figure()
        fig.add_annotation(text="Insufficient date/sales data for time series", showarrow=False)
        return apply_dark_theme(fig)

    df_copy = df.copy()
    df_copy[date_col] = pd.to_datetime(df_copy[date_col], errors="coerce")
    monthly = df_copy.set_index(date_col).resample("MS").agg(
        sales=(sales_col, "sum"),
        profit=(profit_col, "sum") if profit_col else (sales_col, "count")
    ).reset_index()

    fig = go.Figure()

    # Revenue Area Line
    fig.add_trace(go.Scatter(
        x=monthly[date_col],
        y=monthly["sales"],
        name="Revenue ($)",
        mode="lines+markers",
        line=dict(color=THEME_COLORS["primary"], width=3),
        fill="tozeroy",
        fillcolor="rgba(99, 102, 241, 0.15)",
        hovertemplate="%{x|%b %Y}<br>Revenue: <b>$%{y:,.2f}</b><extra></extra>"
    ))

    # Profit Line if available
    if profit_col:
        fig.add_trace(go.Scatter(
            x=monthly[date_col],
            y=monthly["profit"],
            name="Profit ($)",
            mode="lines+markers",
            line=dict(color=THEME_COLORS["accent_green"], width=2.5, dash="solid"),
            hovertemplate="%{x|%b %Y}<br>Profit: <b>$%{y:,.2f}</b><extra></extra>"
        ))

    fig.update_layout(title="Monthly Revenue & Profit Trajectory")
    return apply_dark_theme(fig, height=360)


def create_category_bar_chart(df: pd.DataFrame) -> go.Figure:
    """
    Horizontal Category breakdown: Revenue and Profit.
    """
    cat_col = next((c for c in ["category", "product_category"] if c in df.columns), None)
    sales_col = next((c for c in ["sales", "revenue"] if c in df.columns), None)
    profit_col = next((c for c in ["profit", "net_profit"] if c in df.columns), None)

    if not cat_col or not sales_col or df.empty:
        fig = go.Figure()
        return apply_dark_theme(fig)

    grouped = df.groupby(cat_col).agg(
        sales=(sales_col, "sum"),
        profit=(profit_col, "sum") if profit_col else (sales_col, "count")
    ).reset_index().sort_values(by="sales", ascending=True)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=grouped[cat_col],
        x=grouped["sales"],
        name="Sales ($)",
        orientation="h",
        marker=dict(color=THEME_COLORS["primary"]),
        hovertemplate="%{y}<br>Sales: <b>$%{x:,.2f}</b><extra></extra>"
    ))

    if profit_col:
        fig.add_trace(go.Bar(
            y=grouped[cat_col],
            x=grouped["profit"],
            name="Profit ($)",
            orientation="h",
            marker=dict(color=THEME_COLORS["secondary"]),
            hovertemplate="%{y}<br>Profit: <b>$%{x:,.2f}</b><extra></extra>"
        ))

    fig.update_layout(
        title="Performance by Product Category",
        barmode="group",
        hovermode="closest"
    )
    return apply_dark_theme(fig, height=360)


def create_regional_sales_chart(df: pd.DataFrame) -> go.Figure:
    """
    Donut chart of Regional Sales Distribution.
    """
    reg_col = next((c for c in ["region", "territory"] if c in df.columns), None)
    sales_col = next((c for c in ["sales", "revenue"] if c in df.columns), None)

    if not reg_col or not sales_col or df.empty:
        fig = go.Figure()
        return apply_dark_theme(fig)

    grouped = df.groupby(reg_col)[sales_col].sum().reset_index()

    colors = [THEME_COLORS["primary"], THEME_COLORS["secondary"], THEME_COLORS["accent_cyan"], THEME_COLORS["accent_green"], THEME_COLORS["accent_amber"]]
    fig = go.Figure(data=[go.Pie(
        labels=grouped[reg_col],
        values=grouped[sales_col],
        hole=0.55,
        marker=dict(colors=colors),
        textinfo="label+percent",
        hovertemplate="%{label}<br>Sales: <b>$%{value:,.2f}</b> (%{percent})<extra></extra>"
    )])

    fig.update_layout(title="Regional Revenue Contribution")
    return apply_dark_theme(fig, height=360)


def create_rfm_scatter_chart(rfm_df: pd.DataFrame) -> go.Figure:
    """
    Interactive 2D bubble scatter plot: Recency vs Monetary spend, colored by Segment.
    """
    if rfm_df.empty or "recency" not in rfm_df.columns:
        fig = go.Figure()
        return apply_dark_theme(fig)

    color_map = {
        "Champions": THEME_COLORS["accent_green"],
        "Loyal Customers": THEME_COLORS["primary"],
        "Promising / Recent": THEME_COLORS["accent_cyan"],
        "At Risk": THEME_COLORS["accent_amber"],
        "Lost / Dormant": THEME_COLORS["accent_rose"],
        "Standard / Potential": THEME_COLORS["text_muted"]
    }

    fig = px.scatter(
        rfm_df,
        x="recency",
        y="monetary",
        size="frequency",
        color="customer_segment",
        color_discrete_map=color_map,
        hover_data=["customer_segment", "frequency", "monetary", "recency"],
        title="Customer RFM Matrix (Bubble Size = Order Frequency)"
    )

    fig.update_layout(
        xaxis_title="Recency (Days Since Last Order — Lower is More Recent)",
        yaxis_title="Total Spend / Monetary ($)",
        hovermode="closest"
    )
    return apply_dark_theme(fig, height=420)


def create_pareto_chart(pareto_df: pd.DataFrame) -> go.Figure:
    """
    Pareto 80/20 Dual-Axis Chart: Product revenue bars with cumulative % curve.
    """
    if pareto_df.empty:
        fig = go.Figure()
        return apply_dark_theme(fig)

    top_30 = pareto_df.head(30)
    prod_col = next((c for c in ["product_name", "product_id"] if c in top_30.columns), None)
    sales_col = next((c for c in ["sales", "revenue"] if c in top_30.columns), None)

    fig = go.Figure()

    # Product Sales Bars
    fig.add_trace(go.Bar(
        x=top_30[prod_col],
        y=top_30[sales_col],
        name="Product Sales ($)",
        marker=dict(color=THEME_COLORS["secondary"]),
        yaxis="y1"
    ))

    # Cumulative % Line
    fig.add_trace(go.Scatter(
        x=top_30[prod_col],
        y=top_30["cumulative_sales_pct"],
        name="Cumulative Sales %",
        mode="lines+markers",
        line=dict(color=THEME_COLORS["accent_amber"], width=3),
        yaxis="y2"
    ))

    # 80% Benchmark Reference Line
    fig.add_hline(y=80, line_dash="dash", line_color=THEME_COLORS["accent_rose"], yref="y2",
                  annotation_text="80% Revenue Cutoff", annotation_position="top right")

    fig.update_layout(
        title="Pareto 80/20 Product Concentration (Top 30 Products)",
        xaxis=dict(showticklabels=False, title="Products (Ranked by Revenue)"),
        yaxis=dict(title="Revenue ($)", showgrid=True),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 105], showgrid=False)
    )
    return apply_dark_theme(fig, height=400)


def create_discount_margin_chart(discount_df: pd.DataFrame) -> go.Figure:
    """
    Discount impact on Profit Margin percentage.
    Bars colored green (positive) and red (negative/loss).
    """
    if discount_df.empty or "discount_tier" not in discount_df.columns:
        fig = go.Figure()
        return apply_dark_theme(fig)

    colors = [THEME_COLORS["accent_rose"] if m < 0 else THEME_COLORS["accent_green"] for m in discount_df["profit_margin_pct"]]

    fig = go.Figure(data=[go.Bar(
        x=discount_df["discount_tier"],
        y=discount_df["profit_margin_pct"],
        marker=dict(color=colors),
        text=discount_df["profit_margin_pct"].apply(lambda v: f"{v:.1f}%"),
        textposition="outside",
        hovertemplate="Tier: %{x}<br>Profit Margin: <b>%{y:.2f}%</b><extra></extra>"
    )])

    fig.add_hline(y=0, line_color="#9CA3AF", line_width=1.5)
    fig.update_layout(
        title="Discount Sensitivity: Operating Profit Margin by Discount Tier",
        yaxis_title="Profit Margin %",
        xaxis_title="Discount Depth"
    )
    return apply_dark_theme(fig, height=360)


def create_forecast_chart(forecast_df: pd.DataFrame) -> go.Figure:
    """
    Historical sales with 3-month forecast and shaded confidence interval.
    """
    if forecast_df.empty:
        fig = go.Figure()
        return apply_dark_theme(fig)

    fig = go.Figure()

    hist = forecast_df[~forecast_df["is_forecast"]]
    fc = forecast_df[forecast_df["is_forecast"]]

    # Historical Actuals
    fig.add_trace(go.Scatter(
        x=hist["period"],
        y=hist["actual_sales"],
        name="Historical Actuals",
        mode="lines+markers",
        line=dict(color=THEME_COLORS["secondary"], width=3),
        hovertemplate="%{x}<br>Actual Sales: <b>$%{y:,.2f}</b><extra></extra>"
    ))

    # Upper Confidence Bound (Hidden line for fill)
    fig.add_trace(go.Scatter(
        x=fc["period"],
        y=fc["upper_bound"],
        mode="lines",
        line=dict(width=0),
        showlegend=False,
        hoverinfo="skip"
    ))

    # Lower Confidence Bound with Shaded Band
    fig.add_trace(go.Scatter(
        x=fc["period"],
        y=fc["lower_bound"],
        mode="lines",
        line=dict(width=0),
        fill="tonexty",
        fillcolor="rgba(99, 102, 241, 0.20)",
        name="80% Confidence Band",
        hovertemplate="%{x}<br>Lower: $%te{y:,.2f}<extra></extra>"
    ))

    # Forecasted Trajectory
    # Bridge the last historical point with the first forecast point
    bridge_x = [hist["period"].iloc[-1]] + list(fc["period"])
    bridge_y = [hist["actual_sales"].iloc[-1]] + list(fc["forecast_sales"])

    fig.add_trace(go.Scatter(
        x=bridge_x,
        y=bridge_y,
        name="Forecast (Next 3 Mo)",
        mode="lines+markers",
        line=dict(color=THEME_COLORS["primary"], width=3, dash="dash"),
        marker=dict(size=8, symbol="diamond"),
        hovertemplate="%{x}<br>Forecast: <b>$%{y:,.2f}</b><extra></extra>"
    ))

    fig.update_layout(
        title="Monthly Sales Trajectory & 3-Month Forward Forecast",
        yaxis_title="Monthly Revenue ($)",
        xaxis_title="Billing Period"
    )
    return apply_dark_theme(fig, height=400)


def create_correlation_heatmap(corr_df: pd.DataFrame) -> go.Figure:
    """
    Correlation matrix heatmap across numeric features.
    """
    if corr_df.empty:
        fig = go.Figure()
        return apply_dark_theme(fig)

    fig = px.imshow(
        corr_df,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Feature Pearson Correlation Heatmap"
    )
    fig.update_layout(coloraxis_colorbar=dict(title="Correlation"))
    return apply_dark_theme(fig, height=380)

