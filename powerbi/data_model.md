# InsightIQ Power BI Star Schema Data Model

## 1. Overview
The InsightIQ Power BI data model follows Kimball dimensional modeling principles. It consists of a centralized transactional fact table (`fact_sales`) surrounded by four conforming dimension tables (`dim_date`, `dim_customer`, `dim_product`, and `dim_region`).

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

## 2. Table Cardinalities & Cross-Filter Settings

| Relationship From (Dimension) | Relationship To (Fact) | Cardinality | Cross-Filter Direction | Active |
| :--- | :--- | :--- | :--- | :--- |
| `dim_date[Date]` | `fact_sales[OrderDate]` | One-to-Many (`1:*`) | Single | Yes |
| `dim_customer[CustomerID]` | `fact_sales[CustomerID]` | One-to-Many (`1:*`) | Single | Yes |
| `dim_product[ProductID]` | `fact_sales[ProductID]` | One-to-Many (`1:*`) | Single | Yes |
| `dim_region[RegionID]` | `fact_sales[RegionID]` | One-to-Many (`1:*`) | Single | Yes |

> [!NOTE]
> Single cross-filter direction ensures deterministic query performance and prevents ambiguous multi-path joins in DirectQuery and large in-memory VertiPaq tabular models.

## 3. Date Table Marking
In Power BI Desktop:
1. Select `dim_date` in the Model view.
2. Click **Mark as Date Table**.
3. Choose `Date` as the primary key column.
This enables Power BI's native Time Intelligence functions (`TOTALYTD`, `SAMEPERIODLASTYEAR`, `DATEADD`).

