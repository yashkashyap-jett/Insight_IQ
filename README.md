# InsightIQ: AI-Powered Business Intelligence Platform

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.15-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-FF4B4B.svg)](https://streamlit.io/)
[![Power BI](https://img.shields.io/badge/Power%20BI-Star%20Schema%20Ready-F2C811.svg)](https://powerbi.microsoft.com/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Visuals-3F4F75.svg)](https://plotly.com/)
[![Google Gen AI](https://img.shields.io/badge/Google%20Gen%20AI-Gemini%202.5-8E75C2.svg)](https://ai.google.dev/)
[![Tests](https://img.shields.io/badge/Tests-20%2F20%20Passing-green.svg)](tests/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 1. Project Introduction

**InsightIQ** is an end-to-end Decision Intelligence and Enterprise Business Intelligence (BI) SaaS platform developed to demonstrate advanced data engineering, analytical modeling, statistical forecasting, interactive dashboard architecture, and generative AI decision support.

The application bridges raw transactional records with executive decision-making. It autonomously ingests, cleans, profiles, models, and forecasts commercial data, while enabling non-technical stakeholders to interrogate metrics through a grounded, zero-hallucination **Gemini AI Business Analyst** and drill down into interactive **Power BI reports**.

---

## 2. Problem Statement

Modern retail and e-commerce enterprises face three major analytics bottlenecks:
1. **Dirty, Siloed Data**: Raw transaction dumps frequently contain duplicate rows, missing entries, irregular string encodings, and extreme outliers that distort executive KPIs.
2. **Disconnected Toolchains**: Analysts often write disconnected ad-hoc Python scripts, SQL queries, and spreadsheets, creating inconsistent reporting across departments.
3. **The AI Hallucination Barrier**: General-purpose LLMs hallucinate statistics when asked business questions because they lack structured data context, strict calculation bounds, and verified analytical definitions.

InsightIQ solves these challenges with a unified, verified analytical pipeline that calculates ground-truth numbers in Python and SQL before surfacing them through modern web dashboards, Power BI tabular models, and bounded AI decision frameworks.

---

## 3. Business Objectives

- **Financial Clarity**: Deliver accurate Revenue, Operating Profit, Profit Margin %, Average Order Value (AOV), and Month-over-Month (MoM) growth metrics.
- **Margin Protection**: Identify profit erosion caused by aggressive promotional discounting ($>20\%$).
- **Customer Lifetime Optimization**: Segment customer accounts using Recency, Frequency, and Monetary (RFM) modeling to target retention campaigns.
- **SKU Rationalization**: Surface the vital 20% of catalog items generating 80% of revenue using Pareto analysis, while isolating loss leaders.
- **Predictive Agility**: Provide explainable 3-month forward sales projections with holdout backtesting and 80% confidence interval bands.
- **Decision Acceleration**: Empower executives with natural language business briefings grounded strictly in actual data.

---

## 4. Technology Stack

| Layer | Technologies | Role in InsightIQ |
| :--- | :--- | :--- |
| **Frontend UI** | Streamlit, HTML5, Custom CSS | Dark navy SaaS interface (`#0B0F19`, `#111827`), responsive KPI scorecards, custom status ribbons. |
| **Visualizations** | Plotly Express & Graph Objects | Dual-axis Pareto charts, RFM bubble matrices, revenue area charts, discount elasticity visuals. |
| **Data Processing** | Python 3.11+, Pandas 2.2+, NumPy | Data cleaning, type coercion, descriptive statistics, RFM quintiling, and tabular transformations. |
| **Database & SQL** | SQLite 3 | Embedded transactional table persistence, pre-aggregated analytical views, and indexed queries. |
| **Time-Series ML** | Scikit-Learn, SciPy, NumPy | Linear trend fitting, multiplicative seasonal decomposition, and holdout backtesting (MAE, RMSE, MAPE). |
| **Generative AI** | Google Gen AI SDK (`google-genai`), Gemini 2.5 Flash | Grounded text-to-insights, automated executive briefings, and deterministic heuristic fallback engine. |
| **Business Intelligence** | Microsoft Power BI Desktop, DAX | Normalized Star Schema (`fact_sales` + 4 dimensions) and library of 28 DAX measures. |
| **Quality & QA** | Pytest, Pytest-Asyncio | 20 automated unit and stress tests verifying calculations, edge cases, and referential integrity. |

---

## 5. System Architecture

```mermaid
flowchart TD
    subgraph Layer1["1. Data Ingestion & Validation"]
        Upload["User Upload (CSV / Excel)<br/>or Built-in Superstore Synthetic Demo"]
        Loader["Schema Standardizer & Ingestion Engine<br/>(src/ingestion/loader.py)"]
        Upload --> Loader
    end

    subgraph Layer2["2. Data Quality & Storage"]
        Cleaner["Automated Data Cleaner<br/>(Deduplication, Imputation, IQR Clipping)"]
        SQLite[("Embedded SQLite Engine<br/>data/insightiq.db")]
        Loader --> Cleaner
        Cleaner --> SQLite
    end

    subgraph Layer3["3. Analytical & Predictive Engines"]
        KPIs["Executive KPIs & Growth Engine"]
        EDA["Statistical Profiler (Skewness, Kurtosis, Corr)"]
        RFM["RFM Customer Segmentation Engine"]
        Pareto["Pareto 80/20 & Margin Sensitivity"]
        Forecaster["Decomposed Trend & Seasonality Forecaster"]

        SQLite --> KPIs
        SQLite --> EDA
        SQLite --> RFM
        SQLite --> Pareto
        SQLite --> Forecaster
    end

    subgraph Layer4["4. Presentation & BI Deployment"]
        StreamlitUI["Interactive Streamlit SaaS Application<br/>(8 Modular Pages, Dark Navy Theme)"]
        PlotlyFactory["Plotly Visualization Factory"]
        GeminiAnalyst["Grounded Gemini AI Strategic Advisor<br/>(Zero Fabrication Context Engine)"]
        PowerBIExport["Power BI Star Schema Tables<br/>(fact_sales, dim_customer, dim_product, dim_date, dim_region)"]

        KPIs --> StreamlitUI
        EDA --> PlotlyFactory --> StreamlitUI
        RFM --> PlotlyFactory --> StreamlitUI
        Pareto --> PlotlyFactory --> StreamlitUI
        Forecaster --> PlotlyFactory --> StreamlitUI
        KPIs --> GeminiAnalyst --> StreamlitUI
        SQLite --> PowerBIExport
    end
```

---

## 6. Core Features & Functional Modules

### 1. Executive Dashboard
- **Top Metric Cards**: Real-time Total Revenue, Operating Profit, AOV, Reach, and MoM growth trajectories.
- **Time-Series Trajectory**: Gradient area chart contrasting monthly revenue against bottom-line operating profit.
- **Regional Market Contribution**: Interactive Donut chart displaying territory sales distribution.
- **Category Profitability**: Horizontal clustered bar chart comparing gross sales and net margins.
- **Strategic Product Drivers**: Top 5 revenue-generating items table with dynamic margins.

### 2. Data Explorer
- **Multi-Source Ingestion**: Ingest CSV and Excel (`.xlsx`, `.xls`) files or reset to the synthetic Superstore demo.
- **Data Health Scorecard**: Row count, column count, memory footprint (MB), duplicate count, and an automated Data Quality Score (0–100).
- **Interactive Searchable Grid**: Filter and inspect records with dynamic pagination.
- **Descriptive Statistics**: Mean, median, standard deviation, IQR, skewness, and kurtosis.
- **Correlation Matrix**: Pearson correlation heatmap examining relationships between Price, Quantity, Discount, and Profit.

### 3. Automated Data Cleaning Studio
- **Multi-Vector Auditing**: Detects missing cells, duplicate records, unparseable date strings, and statistical outliers via the Interquartile Range (IQR) fence method ($Q_1 - 1.5\text{IQR}$, $Q_3 + 1.5\text{IQR}$).
- **Transformation Controls**: One-click deduplication, smart imputation (median for numeric, mode for text), string trimming, and IQR outlier clipping.
- **Before & After Quality Audit**: Tracks rows retained, missing cells fixed, and points improved.
- **Direct Export**: Download cleaned datasets as CSV.

### 4. Sales & Product Analytics
- **Pareto 80/20 Curve**: Dual-axis visual demonstrating SKU concentration and identifying the exact product count driving 80% of revenue.
- **Discount Sensitivity**: Binned discount depth analysis ($0\%$, $1\text{–}10\%$, $11\text{–}20\%$, $21\text{–}30\%$, $>30\%$) demonstrating operating margin compression.
- **Loss Leader Watchlist**: Bottom 10 loss-making products with negative operating profit.

### 5. Customer Analytics & RFM Segmentation
- **RFM Quintile Scoring**: Computes Recency (days since last purchase), Frequency (order count), and Monetary (total spend) scores.
- **Behavioral Cohort Clustering**: Classifies accounts into *Champions*, *Loyal Customers*, *Promising / Recent*, *At Risk*, and *Lost / Dormant*.
- **2D Bubble Scatter Plot**: Recency vs. Monetary spend with bubble size proportional to order volume.
- **Retention KPIs**: Repeat customer count and percentage.

### 6. Gemini AI Business Analyst
- **Official Google Gen AI SDK**: Powered by `google-genai` using `gemini-2.5-flash`.
- **Zero-Fabrication Guardrail**: Injects verified, pre-computed analytical context into structured prompt templates, preventing hallucinated figures.
- **Automated Executive Briefings**: Generates structured briefings outlining Financial Performance, Growth Drivers, Vulnerabilities, and Strategic Recommendations.
- **Conversational Q&A**: Answers natural language business queries with evidence, root cause analysis, and actionable tactics.
- **Deterministic Heuristic Fallback**: Provides grounded answers even when an API key is not configured.

### 7. Sales Forecasting Studio
- **Explainable Time-Series Baseline**: Decomposed linear trend with multiplicative seasonal adjustment.
- **Holdout Backtesting**: Evaluates model performance on historical test splits, computing MAE, RMSE, and MAPE.
- **3-Month Forward Projections**: Displays forecast line with shaded 80% confidence interval bands.
- **Assumptions & Disclosures**: Details limitations regarding promotional spend, inventory stockouts, and macroeconomic shifts.

### 8. Power BI Star Schema & Exports
- **Normalized Star Schema**: Exports 5 relational tables (`fact_sales.csv`, `dim_customer.csv`, `dim_product.csv`, `dim_date.csv`, `dim_region.csv`).
- **DAX Library Viewer**: Embedded viewer for 28 production DAX measures.
- **Direct Downloads**: Download exported tables directly from the browser.

---

## 7. Data Analytics Methodology

```
+----------------------------------------------------------------------------------------------------+
|                                   DATA ANALYTICS LIFECYCLE                                         |
+--------------------+--------------------+--------------------+--------------------+----------------+
|  1. Ingestion      |  2. Cleansing      |  3. Modeling       |  4. Prediction     |  5. Decision   |
|  - CSV / Excel     |  - IQR Outliers    |  - Star Schema     |  - Trend Fit       |  - Executive   |
|  - Validation      |  - Smart Impute    |  - SQLite Storage  |  - Seasonality     |    Dashboard   |
|  - Normalization   |  - Deduplication   |  - RFM Quintiles   |  - Backtesting     |  - Gemini AI   |
|  - Memory Audit    |  - String Clean    |  - Pareto 80/20    |  - 80% CI Bands    |  - Power BI    |
+--------------------+--------------------+--------------------+--------------------+----------------+
```

1. **Schema Normalization**: A deterministic two-pass algorithm normalizes diverse industry column headers (`gross_amount`, `client`, `item`, `trans_date`) into canonical representations without duplicate column collisions.
2. **Quality Scoring**: A composite metric ($0\text{–}100$) penalizes missing values, duplicate rows, and extreme outliers.
3. **RFM Segmentation**: Customers are ranked using `rank(method="first")` across Recency, Frequency, and Monetary dimensions to prevent ties from distorting cohort boundaries.
4. **Pareto Sorting**: Products are sorted in descending revenue order to compute cumulative contributions, flagging items up to the 80% threshold.
5. **Backtested Forecasting**: The time series is partitioned into training and holdout validation sets. Linear slope and seasonal ratios are computed, with error measured via MAE, RMSE, and MAPE.

---

## 8. SQL and Python Implementation

InsightIQ uses an embedded SQLite database (`data/insightiq.db`) to enable SQL-driven business analytics:

```sql
-- Executive Performance Query
SELECT 
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    ROUND(SUM(sales), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(AVG(sales), 2) AS avg_order_value,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2) AS profit_margin_pct,
    ROUND(AVG(discount) * 100, 2) AS avg_discount_pct,
    SUM(quantity) AS total_units_sold
FROM sales_data;
```

```sql
-- Monthly Trajectory Query
SELECT 
    SUBSTR(order_date, 1, 7) AS year_month,
    ROUND(SUM(sales), 2) AS monthly_revenue,
    ROUND(SUM(profit), 2) AS monthly_profit,
    COUNT(DISTINCT order_id) AS orders_count
FROM sales_data
WHERE order_date IS NOT NULL
GROUP BY year_month
ORDER BY year_month ASC;
```

---

## 9. AI Integration Architecture

InsightIQ integrates the Google Gemini API (`gemini-2.5-flash`) via the official `google-genai` SDK using a strict **zero-fabrication** design:

1. **Context Extraction**: The Python analytics engine computes KPIs, category margins, regional contributions, customer segment counts, top products, and discount tiers.
2. **Context Injection**: The verified metrics are converted into a JSON context payload and inserted into an executive prompt template.
3. **Bounded Generation**: The system prompt enforces strict rules: the LLM may cite only numbers present in the context, must provide evidence for every claim, must include strategic recommendations, and must reject off-topic questions.
4. **Deterministic Fallback**: If an API key is not supplied, a rule-based analytics engine generates grounded briefings so the platform remains fully functional.

---

## 10. Power BI Dashboard Details

The project exports a Kimball-compliant Star Schema and a comprehensive DAX measure library in `powerbi/`:

```mermaid
erDiagram
    dim_date ||--o{ fact_sales : "1 to Many (Date -> OrderDate)"
    dim_customer ||--o{ fact_sales : "1 to Many (CustomerID -> CustomerID)"
    dim_product ||--o{ fact_sales : "1 to Many (ProductID -> ProductID)"
    dim_region ||--o{ fact_sales : "1 to Many (RegionID -> RegionID)"

    dim_date {
        date Date PK
        int Year
        string Quarter
        int Month
        string MonthName
        string MonthShort
        int DayOfMonth
        int DayOfWeek
        string DayName
        int IsWeekend
    }

    dim_customer {
        string CustomerID PK
        string CustomerName
        string Segment
    }

    dim_product {
        string ProductID PK
        string ProductName
        string Category
        string SubCategory
    }

    dim_region {
        int RegionID PK
        string Region
        string State
        string City
        string Country
    }

    fact_sales {
        string OrderID
        date OrderDate FK
        string CustomerID FK
        string ProductID FK
        int RegionID FK
        decimal Sales
        decimal Profit
        int Quantity
        decimal Discount
    }
```

### Key DAX Measures (`powerbi/measures.dax`)
- `[Total Revenue]` = `SUM(fact_sales[Sales])`
- `[Total Profit]` = `SUM(fact_sales[Profit])`
- `[Profit Margin %]` = `DIVIDE([Total Profit], [Total Revenue], 0)`
- `[Average Order Value]` = `DIVIDE([Total Revenue], [Total Orders], 0)`
- `[Revenue MoM Growth %]` = `DIVIDE([Total Revenue] - [Revenue Prior Month (PM)], [Revenue Prior Month (PM)], 0)`
- `[Revenue YoY Growth %]` = `DIVIDE([Total Revenue] - [Revenue Prior Year (PY)], [Revenue Prior Year (PY)], 0)`
- `[Revenue YTD]` = `TOTALYTD([Total Revenue], dim_date[Date])`
- `[Customer Lifetime Value (CLV)]` = `DIVIDE([Total Revenue], [Total Customers], 0)`
- `[Repeat Customer Rate %]` = `DIVIDE([Repeat Customers Count], [Total Customers], 0)`
- `[Pareto Cumulative %]` = `DIVIDE([Pareto Cumulative Revenue], [Total Revenue All Selected], 0)`

---

## 11. Screenshots

Visual captures of the platform and Power BI reports can be stored in the dedicated [`screenshots/`](screenshots/) directory:

- **Executive Dashboard**: `screenshots/01_executive_dashboard.png`
- **Data Ingestion & Explorer**: `screenshots/02_data_explorer.png`
- **Automated Data Cleaning**: `screenshots/03_data_cleaning.png`
- **Sales & Pareto Analytics**: `screenshots/04_sales_analytics.png`
- **Customer Intelligence (RFM)**: `screenshots/05_customer_analytics.png`
- **Gemini AI Strategic Advisor**: `screenshots/06_gemini_ai_analyst.png`
- **Sales Forecasting**: `screenshots/07_sales_forecasting.png`
- **Power BI Exports**: `screenshots/08_powerbi_exports.png`

---

## 12. Installation & Quickstart

### Prerequisites
- Python 3.11, 3.12, 3.13, 3.14, or 3.15 installed.
- (Optional) Google Gemini API key from [Google AI Studio](https://aistudio.google.com/).

### Setup
```bash
# Clone the repository
git clone https://github.com/your-username/InsightIQ.git
cd InsightIQ

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Environment Configuration
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Configure your environment variables:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
DATABASE_PATH=data/insightiq.db
```

### Run Tests
```bash
pytest -v
```

### Launch Application
```bash
streamlit run app.py
```
Access the application at `http://localhost:8501`.

---

## 13. Dataset Information

InsightIQ includes a synthetic retail Superstore dataset by default:
- **Record Count**: 1,200 transactions.
- **Time Horizon**: 2023-01-01 through 2024-12-31 (2 full calendar years).
- **Entities**: 220 unique customer accounts across 4 geographic regions (West, East, Central, South) and 3 product categories (Technology, Furniture, Office Supplies).
- **Realistic Distributions**: Incorporates realistic retail price elasticities, seasonal Q4 holiday volume increases, and margin erosion on heavily discounted items ($>20\%$).
- **Transparency**: Clearly labeled across the application with a `SYNTHETIC DEMO DATA` badge. Custom CSV and Excel datasets can be uploaded at any time.

---

## 14. Limitations and Future Improvements

- **Power BI File Creation**: Generating native `.pbix` binary files requires Microsoft Power BI Desktop on Windows. The normalized Star Schema CSVs, DAX measure suite, and dashboard layout specifications are fully prepared for direct import.
- **Forecasting Horizons**: Multiplicative seasonality requires $\ge 12$ monthly periods. Datasets with shorter histories automatically fall back to an explainable linear trend with confidence interval bands.
- **Exogenous Variables**: Incorporating external factors (such as ad spend, holiday calendars, and inventory stockouts) would further improve predictive precision.

---

## 📄 License
This project is licensed under the MIT License.
