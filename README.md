# Microsoft Fabric Sales Lakehouse: Bronze-to-Silver-to-Gold Medallion Architecture

![Microsoft Fabric](https://img.shields.io/badge/Microsoft%20Fabric-Lakehouse-blue)
![Delta Lake](https://img.shields.io/badge/Delta%20Lake-Merge%20%7C%20Upsert-green)
![PySpark](https://img.shields.io/badge/PySpark-ETL%2FELT-orange)
![SQL Analytics Endpoint](https://img.shields.io/badge/SQL%20Endpoint-Analytics-purple)

## Executive Summary

This portfolio project implements a **Microsoft Fabric Lakehouse medallion architecture** for sales order analytics. Raw CSV order files are uploaded into a **Bronze** layer in OneLake, transformed and quality-enriched into a **Silver Delta table**, then modeled into a **Gold star schema** with conformed dimensions and a fact table for semantic modeling and SQL analytics.

The project demonstrates practical DP-700-style Microsoft Fabric data engineering skills: **OneLake ingestion, Lakehouse tables, PySpark transformations, Delta Lake upserts, SQL analytics endpoint querying, star-schema modeling, and semantic-model readiness**.

---

## Business Problem

Sales order data arrives as yearly CSV extracts. The business needs a reliable way to:

- Ingest raw order files without losing lineage.
- Clean and standardize customer/order data.
- Create analytics-ready tables for reporting.
- Support incremental loading using Delta Lake merge/upsert patterns.
- Build a star schema suitable for Power BI semantic models.
- Enable SQL exploration for sales trends and customer purchasing behavior.

---

## Solution Architecture

```text
Raw CSV Files
   |
   v
Bronze Layer - OneLake Files/bronze
   - 2019.csv
   - 2020.csv
   - 2021.csv
   |
   v
Silver Layer - dbo.sales_silver Delta Table
   - Schema enforcement
   - Source file lineage
   - Data quality flagging
   - Null customer handling
   - Delta merge/upsert
   |
   v
Gold Layer - Star Schema Delta Tables
   - dbo.dimdate_gold
   - dbo.dimcustomer_gold
   - dbo.dimproduct_gold
   - dbo.factsales_gold
   |
   v
SQL Analytics Endpoint / Semantic Model / Power BI-ready reporting
```

---

## Implemented Components

### 1. Fabric Workspace and Lakehouse Setup

Created a Microsoft Fabric workspace and Lakehouse for the project. The Lakehouse provides OneLake storage, managed Delta tables, notebooks, and a SQL analytics endpoint.

Implementation runbook: [docs/implementation_guide.md](docs/implementation_guide.md)
Data model notes: [docs/data_model.md](docs/data_model.md)

### 2. Bronze Layer Ingestion

Uploaded Microsoft sample order files into the Lakehouse bronze folder:

```text
Files/bronze/2019.csv
Files/bronze/2020.csv
Files/bronze/2021.csv
```

The same sample files are included in this repository under `data/sample` so the project can be reproduced from source control.

Bronze stores raw source files in their original structure for traceability and reprocessing.

![Bronze files uploaded](assets/screenshots/06_bronze_files_uploaded.png)

---

### 3. Silver Layer Transformation

The Silver notebook reads raw CSV files using an explicit schema and writes cleaned, enriched sales data to a Delta table.

Key transformations:

- Applied schema-on-read for sales orders.
- Added `FileName` for source lineage.
- Added `IsFlagged` for orders before the target fiscal period.
- Added `CreatedTS` and `ModifiedTS` timestamps.
- Standardized missing `CustomerName` values to `Unknown`.
- Loaded data into `dbo.sales_silver` using Delta Lake merge/upsert logic.

![Silver layer](assets/screenshots/02_silver_layer.png)

---

### 4. Gold Layer Star Schema

The Gold notebook transforms the Silver table into analytics-ready dimensions and facts.

Gold tables created:

| Table | Purpose |
|---|---|
| `dbo.dimdate_gold` | Date dimension with day, month, year, MMM-yyyy, and yyyyMM attributes |
| `dbo.dimcustomer_gold` | Customer dimension with generated CustomerID and parsed first/last names |
| `dbo.dimproduct_gold` | Product dimension with generated ItemID and item attributes |
| `dbo.factsales_gold` | Sales fact table joining customer, product, order date, quantity, price, and tax |

![Gold layer](assets/screenshots/03_gold_layer.png)

---

### 5. SQL Analytics Endpoint

Validated the Silver and Gold outputs through the Fabric SQL analytics endpoint.

Example analysis:

```sql
SELECT TOP 10
    CustomerName,
    SUM(Quantity) AS TotalQuantity
FROM dbo.sales_silver
GROUP BY CustomerName
ORDER BY TotalQuantity DESC;
```

![SQL endpoint query](assets/screenshots/07_sql_endpoint_query.png)

---

### 6. Semantic Model Readiness

Prepared the Gold layer for semantic modeling using a star-schema design. The intended relationships are:

```text
dimcustomer_gold.CustomerID -> factsales_gold.CustomerID
dimproduct_gold.ItemID     -> factsales_gold.ItemID
dimdate_gold.OrderDate     -> factsales_gold.OrderDate
```

![Semantic model](assets/screenshots/04_semantic_model.png)

---

## Repository Structure

```text
.
├── README.md
├── notebooks/
│   ├── 01_transform_data_for_silver.py
│   └── 02_transform_data_for_gold.py
├── sql/
│   └── exploration_queries.sql
├── docs/
│   ├── data_model.md
│   ├── implementation_guide.md
│   ├── project_brief.md
│   ├── setup_and_onelake_upload.md
│   ├── github_push_commands.md
│   └── Fabric_Medallion_Portfolio_Brief.docx
├── data/
│   └── sample/
│       ├── 2019.csv
│       ├── 2020.csv
│       └── 2021.csv
├── assets/
│   └── screenshots/
└── .gitignore
```

---

## Technology Stack

- **Microsoft Fabric**: Workspace, Lakehouse, SQL analytics endpoint, semantic model.
- **OneLake**: Bronze file storage.
- **PySpark**: Data transformation and modeling.
- **Delta Lake**: Managed tables and merge/upsert operations.
- **SQL**: Data validation and analysis.
- **Power BI / Semantic Model**: Analytics-ready Gold layer.
- **WSL + AzCopy**: Optional command-line upload workflow to OneLake.

---

## Key Data Engineering Patterns Demonstrated

- Medallion architecture: Bronze, Silver, Gold.
- Schema enforcement on raw CSV ingestion.
- Data quality enrichment and validation flags.
- Source file lineage tracking.
- Incremental loading with Delta Lake merge.
- Star schema modeling for analytics.
- Dimension key generation.
- SQL endpoint validation.
- Semantic model preparation.
- Cloud lakehouse operational setup.

---

## Example Results

Run the complete validation script in [sql/exploration_queries.sql](sql/exploration_queries.sql) from the Fabric SQL analytics endpoint after the Silver and Gold notebooks complete.

### Top customers by quantity

```sql
SELECT TOP 10
    CustomerName,
    SUM(Quantity) AS TotalQuantity
FROM dbo.sales_silver
GROUP BY CustomerName
ORDER BY TotalQuantity DESC;
```

### Yearly sales

```sql
SELECT
    YEAR(OrderDate) AS Year,
    CAST(SUM(Quantity * (UnitPrice + Tax)) AS DECIMAL(12, 2)) AS TotalSales
FROM dbo.sales_silver
GROUP BY YEAR(OrderDate)
ORDER BY YEAR(OrderDate);
```

---

## Implementation Checklist

- Create Fabric workspace and `sales` Lakehouse.
- Upload `data/sample/*.csv` to `Files/bronze`.
- Run `notebooks/01_transform_data_for_silver.py`.
- Run `notebooks/02_transform_data_for_gold.py`.
- Validate Silver and Gold outputs with `sql/exploration_queries.sql`.
- Build semantic model relationships from Gold dimensions to `factsales_gold`.
- Capture updated screenshots if rerunning in a new workspace.

---

## Portfolio Value

This project demonstrates the ability to build an end-to-end cloud data engineering workflow in Microsoft Fabric, from raw data ingestion to analytics-ready star schema modeling. It is suitable for roles requiring experience in:

- Data Engineering
- Microsoft Fabric
- Azure Data Platform
- Lakehouse Architecture
- PySpark / Spark SQL
- Delta Lake
- SQL Analytics
- Power BI Semantic Models
- DP-700-aligned data workflows

---

## Future Improvements

- Add orchestration using Fabric Data Pipelines.
- Add data quality checks for duplicates, negative quantities, invalid dates, and null emails.
- Add parameterized notebooks for environment portability.
- Add unit tests for transformation logic.
- Add Power BI dashboard screenshots.
- Add incremental ingestion from a landing zone.
- Add Fabric deployment pipeline or Git integration.
- Add governance metadata and data lineage documentation.

---

## Author

**Stephen Kanja Waigi**  
Nairobi, Kenya  
GitHub: [waigisteve](https://github.com/waigisteve)
