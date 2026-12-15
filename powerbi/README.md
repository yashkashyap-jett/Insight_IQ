# InsightIQ Power BI Workspace & Implementation Package

This directory contains the production-ready implementation package to deploy the enterprise **InsightIQ** business intelligence solution in Microsoft Power BI Desktop.

---

## 📦 Package Contents

| File | Purpose | Key Details |
| :--- | :--- | :--- |
| **`measures.dax`** | Enterprise DAX Measure Library | 28 production measures covering Core Financials, Time Intelligence (MoM, YoY, YTD, Rolling 3M), Customer RFM, and Pareto calculations. |
| **`data_model.md`** | Star Schema Architectural Specification | Entity-Relationship diagram, VertiPaq engine settings, primary/foreign key mappings, and 1-to-many relationship definitions. |
| **`dashboard_guide.md`** | 5-Page Dashboard Build Guide | Visual assignments, coordinates, formatting, conditional styling, drill-through paths, and step-by-step checklist. |

---

## 🚀 Step-by-Step Implementation in Power BI Desktop

### 1. Ingest Data Sources
1. Open **Microsoft Power BI Desktop**.
2. Click **Home** > **Get Data** > **Text/CSV**.
3. Select the 5 normalized CSV files from `data/exports/`:
   - `fact_sales.csv` (Central transaction records)
   - `dim_customer.csv` (Customer master with Segment)
   - `dim_product.csv` (Product catalog with Category & Sub-Category)
   - `dim_date.csv` (Contiguous calendar dimension)
   - `dim_region.csv` (Territory, State, and City dimension)
4. Click **Load**.

### 2. Configure Star Schema Relationships
1. Switch to **Model View** (left navigation bar).
2. Validate that the single-directional One-to-Many (`1:*`) relationships are configured:
   - `dim_date[Date]` (1) $\rightarrow$ `fact_sales[OrderDate]` (*)
   - `dim_customer[CustomerID]` (1) $\rightarrow$ `fact_sales[CustomerID]` (*)
   - `dim_product[ProductID]` (1) $\rightarrow$ `fact_sales[ProductID]` (*)
   - `dim_region[RegionID]` (1) $\rightarrow$ `fact_sales[RegionID]` (*)
3. Select `dim_date` in Model view > **Table tools** > **Mark as date table** > Select `Date` column.

### 3. Load DAX Measures
1. On the **Home** tab, click **Enter Data** and create an empty table named `_Measures`.
2. Open `powerbi/measures.dax`.
3. Create new measures by pasting the DAX formulas into Power BI.
4. Delete the default blank column in `_Measures` so it automatically moves to the top of your Fields pane.

### 4. Build Report Pages
Follow the layout specifications in `powerbi/dashboard_guide.md` to assemble the 5 report pages:
- **Page 1:** Executive Leadership Overview
- **Page 2:** Sales & Profitability Analytics
- **Page 3:** Customer Intelligence & RFM
- **Page 4:** Product Portfolio & Pareto 80/20
- **Page 5:** Regional & Geographical Performance

---

> [!NOTE]
> Power BI Desktop `.pbix` project files require the Windows-based Microsoft Power BI Desktop authoring engine. The CSV data layer, normalized dimensional schema, DAX measure suite, and dashboard visual layouts are fully prepared for one-click import into Power BI Desktop.
