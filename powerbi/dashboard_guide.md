# InsightIQ Power BI Enterprise Dashboard Specification

**Architecture:** Star Schema (Kimball Methodology)  
**Target Application:** Microsoft Power BI Desktop (May 2024 or later)  
**Theme:** Enterprise Executive Dark Navy (`#0B0F19`, `#111827`, `#1F2937`, `#6366F1`, `#3B82F6`, `#10B981`, `#F43F5E`)  
**Canvas Resolution:** 16:9 Standard Widescreen (1280 × 720 px or 1920 × 1080 px)

---

## 📋 Comprehensive Power BI Implementation Checklist

- [ ] **Step 1: Data Ingestion**
  - Open Power BI Desktop.
  - Navigate to **Home** > **Get Data** > **Text/CSV**.
  - Import the 5 analysis-ready CSV files from `data/exports/`:
    1. `fact_sales.csv`
    2. `dim_customer.csv`
    3. `dim_product.csv`
    4. `dim_date.csv`
    5. `dim_region.csv`
- [ ] **Step 2: Model Configuration & Relationships**
  - Switch to **Model View**.
  - Confirm the following four single-directional **1-to-Many (`1:*`)** relationships:
    - `dim_date[Date]` $\xrightarrow{1:*}$ `fact_sales[OrderDate]`
    - `dim_customer[CustomerID]` $\xrightarrow{1:*}$ `fact_sales[CustomerID]`
    - `dim_product[ProductID]` $\xrightarrow{1:*}$ `fact_sales[ProductID]`
    - `dim_region[RegionID]` $\xrightarrow{1:*}$ `fact_sales[RegionID]`
  - Mark `dim_date` as the official Date Table: Select `dim_date` > **Table tools** > **Mark as date table** > Select `Date`.
- [ ] **Step 3: Measure Tables Organization**
  - Create dedicated measure tables to house calculated logic:
    - `_Measures - Financials`
    - `_Measures - Time Intelligence`
    - `_Measures - Customer Intelligence`
    - `_Measures - Product & Margin`
  - Copy and paste DAX definitions from `powerbi/measures.dax`.
- [ ] **Step 4: Report Canvas Styling**
  - Set Canvas Background to `#0B0F19` (100% opacity).
  - Configure global typography: Segoe UI / Segoe UI Semibold, White text (`#F9FAFB`), slate axis labels (`#9CA3AF`).
- [ ] **Step 5: Visual Assembly**
  - Assemble the 5 dashboard pages as detailed below.
  - Set up page-level bookmarks and navigation buttons.

---

## 📄 Page 1: Executive Leadership Overview

**Business Purpose:** Strategic visibility for C-Suite executives into revenue run-rate, bottom-line profitability, order volume, and geographic momentum.

### Canvas Layout Grid (1280 × 720 px)
```
+-------------------------------------------------------------------------------------------------------+
|  INSIGHTIQ | Executive Leadership Overview                 [Slicer: Year] [Slicer: Region] [Slicer: Cat] |
+-------------------------------------------------------------------------------------------------------+
| [ Card: Revenue ]    | [ Card: Profit ]        | [ Card: Orders & AOV ] | [ Card: Customer Reach ]   |
| $1,420,850.20        | $285,120.40             | 1,200 Orders           | 220 Accounts               |
| +14.2% MoM           | 20.1% Margin            | $1,184.04 AOV          | 32.7% Repeat Rate          |
+------------------------------------------------+------------------------------------------------------+
| VISUAL 1: Revenue & Profit Monthly Trajectory  | VISUAL 2: Regional Market Share                      |
| (Line & Area Chart)                            | (Donut Chart)                                        |
| X: MonthShort | Y: Revenue, Profit             | Legend: Region | Values: Revenue                     |
+------------------------------------------------+------------------------------------------------------+
| VISUAL 3: Category Profitability Matrix        | VISUAL 4: Top 5 Strategic Product Drivers            |
| (Horizontal Clustered Bar)                     | (Data Table / New Card)                              |
| Y: Category | X: Revenue, Profit               | Product | Sales | Profit | Margin %                 |
+-------------------------------------------------------------------------------------------------------+
```

### Visual Specifications
1. **Global Header & Filters Bar (Top 70 px)**:
   - Visual: **Text Box** ("InsightIQ: Executive Performance") + **Slicer Visuals**
   - Slicer 1: `dim_date[Year]` (Tile / Button layout)
   - Slicer 2: `dim_region[Region]` (Dropdown with "Select all")
   - Slicer 3: `dim_product[Category]` (Dropdown)
2. **Top KPI Scorecard (4 New Card Visuals - Y: 85 px, Height: 110 px)**:
   - **Card 1 (Revenue)**: Value: `[Total Revenue]`, Accent: `[Revenue MoM Growth %]`, Callout Color: `#6366F1`.
   - **Card 2 (Profit)**: Value: `[Total Profit]`, Accent: `[Profit Margin %]`, Callout Color: `#10B981`.
   - **Card 3 (Order Health)**: Value: `[Total Orders]`, Accent: `[Average Order Value]`, Callout Color: `#3B82F6`.
   - **Card 4 (Customer Reach)**: Value: `[Total Customers]`, Accent: `[Repeat Customer Rate %]`, Callout Color: `#06B6D4`.
3. **Visual 1: Monthly Trajectory Area Chart**:
   - Visual: **Line and Stacked Area Chart**
   - Shared X-Axis: `dim_date[MonthShort]` (Sorted by `dim_date[Month]` ascending)
   - Line Values: `[Total Revenue]` (Hex: `#6366F1`, Stroke: 3 px)
   - Column / Area Values: `[Total Profit]` (Hex: `#10B981`, Fill: 20% opacity)
   - Data Labels: Off | Tooltips: `[Total Revenue]`, `[Total Profit]`, `[Profit Margin %]`, `[Revenue MoM Growth %]`.
4. **Visual 2: Regional Contribution Donut Chart**:
   - Visual: **Donut Chart**
   - Legend: `dim_region[Region]`
   - Values: `[Total Revenue]`
   - Inner Radius: 60%
   - Data Labels: Percent of Total + Category Name.
5. **Visual 3: Category Breakdown Bar Chart**:
   - Visual: **Clustered Bar Chart** (Horizontal)
   - Y-Axis: `dim_product[Category]`
   - X-Axis: `[Total Revenue]`, `[Total Profit]`
   - Colors: Revenue (`#6366F1`), Profit (`#10B981`).
6. **Visual 4: Top Strategic Product Drivers Table**:
   - Visual: **Table Visual**
   - Columns: `dim_product[ProductName]`, `[Total Revenue]`, `[Total Profit]`, `[Profit Margin %]`
   - Sort: `[Total Revenue]` descending (Top 5 filter via Filter pane).

---

## 📄 Page 2: Sales & Profitability Analytics

**Business Purpose:** Granular analysis of operating margins, discounting discipline, and product sub-category unit economics.

### Visual Specifications
1. **Sales vs. Profit Margin Scatter Plot (Quadrant Analysis)**:
   - Visual: **Scatter Chart**
   - X-Axis: `[Total Revenue]`
   - Y-Axis: `[Profit Margin %]` (Reference line at $0.0\%$ and median margin)
   - Values: `dim_product[SubCategory]`
   - Size: `[Total Orders]`
   - Color / Legend: `dim_product[Category]`
   - **Analytical Value:** Instantly categorizes sub-categories into 4 quadrants: *Cash Cows* (High Rev, High Margin), *Underpriced Volume* (High Rev, Low Margin), *Niche Stars* (Low Rev, High Margin), and *Value Traps* (Low Margin, Low Volume).
2. **Discount Sensitivity & Margin Compression Visual**:
   - Visual: **Clustered Column Chart**
   - X-Axis: Binned Discount Bands (Created via calculated column: `0%`, `1-10%`, `11-20%`, `21-30%`, `>30%`)
   - Column Values: `[Profit Margin %]`
   - Line Values: `[Profit Erosion from Discounts]`
   - Conditional Formatting: Red (`#F43F5E`) when `[Profit Margin %] < 0`, Green (`#10B981`) when $\ge 15\%$.
3. **MoM Revenue Waterfall Visual**:
   - Visual: **Waterfall Chart**
   - Category: `dim_date[MonthShort]`
   - Y-Axis: `[Revenue MoM Growth $]`
   - Breakdown Colors: Increase (`#10B981`), Decrease (`#F43F5E`), Total (`#3B82F6`).
4. **Drill-Through Target**: Set up page to receive drill-through from `dim_product[Category]`.

---

## 📄 Page 3: Customer Intelligence & RFM Segmentation

**Business Purpose:** Cohort retention, account value distribution, and customer lifetime value (CLV) maximization.

### Visual Specifications
1. **Customer Tier Value Treemap**:
   - Visual: **Treemap**
   - Category: `dim_customer[Segment]`
   - Values: `[Total Revenue]`
   - Tooltip: `[Total Customers]`, `[Average Order Value]`, `[Customer Lifetime Value (CLV)]`.
2. **Customer Retention Gauge**:
   - Visual: **Radial Gauge Visual**
   - Value: `[Repeat Customer Rate %]`
   - Minimum: 0.0% | Target: 35.0% | Maximum: 60.0%
   - Target Callout: "Target Repeat Rate: 35%".
3. **High-Value Accounts Matrix**:
   - Visual: **Matrix Visual**
   - Rows: `dim_customer[Segment]` > `dim_customer[CustomerName]`
   - Values: `[Total Orders]`, `[Total Revenue]`, `[Total Profit]`, `[Average Order Value]`, `[Customer Recency Days]`
   - Sort: `[Total Revenue]` descending
   - Style: Minimal dark alternating rows.
4. **Drill-Through Target**: Allow drill-through on `dim_customer[CustomerID]` to isolate individual customer order histories.

---

## 📄 Page 4: Product Portfolio & Pareto 80/20 Analysis

**Business Purpose:** Rationalize SKU catalog, manage inventory exposure, and isolate loss-making items.

### Visual Specifications
1. **Pareto 80/20 Dual-Axis Visual**:
   - Visual: **Line and Clustered Column Chart**
   - Shared X-Axis: `dim_product[ProductName]` (Sorted descending by `[Total Revenue]`)
   - Column Values: `[Total Revenue]` (Hex: `#3B82F6`)
   - Line Values: `[Pareto Cumulative %]` (Hex: `#F59E0B`, Width: 3 px)
   - Secondary Y-Axis Range: 0.0% to 105.0%
   - Constant Line: Y = 80.0% on secondary axis (Dashed red line `#F43F5E`, label: "80% Revenue Cutoff").
2. **Top 10 Most Profitable SKUs**:
   - Visual: **Horizontal Bar Chart**
   - Y-Axis: `dim_product[ProductName]` (Top 10 filter by `[Total Profit]`)
   - X-Axis: `[Total Profit]`
   - Color: Emerald Green (`#10B981`).
3. **Top 10 Loss Leaders (Margin Erosion Watchlist)**:
   - Visual: **Horizontal Bar Chart**
   - Y-Axis: `dim_product[ProductName]` (Bottom 10 filter by `[Total Profit]`)
   - X-Axis: `[Total Profit]`
   - Color: Rose Red (`#F43F5E`).

---

## 📄 Page 5: Regional & Geographical Performance

**Business Purpose:** Territory sales performance, state density, and logistics reach.

### Visual Specifications
1. **Geographic Filled Map**:
   - Visual: **Filled Map / Azure Map**
   - Location: `dim_region[State]`
   - Tooltips: `[Total Revenue]`, `[Total Profit]`, `[Profit Margin %]`, `[Total Customers]`
   - Color Saturation: Diverging gradient from `#1F2937` (Low) to `#6366F1` (High).
2. **Territory Comparison Hierarchy Grid**:
   - Visual: **Matrix Visual**
   - Rows: `dim_region[Region]` > `dim_region[State]` > `dim_region[City]`
   - Values: `[Total Revenue]`, `[Total Profit]`, `[Profit Margin %]`, `[Total Orders]`, `[Average Order Value]`
   - Row Subtotals: Enabled at Region level.
3. **Regional Revenue Slicer**:
   - Horizontal chiclet slicer for instant single-click territory filtering.

---

## 🔍 Recommended Drill-Through Paths

1. **Category to Sub-Category Drill-Through**:
   - Source: Executive Overview (Visual 3: Category breakdown).
   - Destination: Page 2 (Sales & Profitability Analytics).
   - Action: Right-click category bar > Drill through > Filters Page 2 to that category.
2. **Customer Account Deep Dive**:
   - Source: Page 3 (Customer Intelligence Table).
   - Destination: Customer Detail Popup / Drill-through Page.
   - Action: Right-click Customer Name > Drill through > Displays order dates, items purchased, and recency.
