# Microsoft Fabric Medallion Implementation Guide

This guide describes how to implement the sales lakehouse project in Microsoft Fabric using the assets in this repository.

## 1. Create the Fabric Workspace

1. Create or open a Microsoft Fabric workspace.
2. Create a Lakehouse named `sales`.
3. Open the Lakehouse and confirm that the `Files` and `Tables` areas are visible.

## 2. Load Bronze Data

Upload the sample CSV files from `data/sample` into this OneLake path:

```text
Files/bronze/
```

Expected files:

```text
Files/bronze/2019.csv
Files/bronze/2020.csv
Files/bronze/2021.csv
```

Keep the files raw in Bronze. Do not rename columns, change delimiters, or apply data fixes in this layer.

## 3. Build the Silver Layer

1. Create a Fabric notebook attached to the `sales` Lakehouse.
2. Import or paste `notebooks/01_transform_data_for_silver.py`.
3. Run the notebook.
4. Confirm that `dbo.sales_silver` is created in the Lakehouse tables area.

Silver responsibilities:

- Enforce a known schema over the raw CSV files.
- Add source-file lineage through `FileName`.
- Add quality flagging through `IsFlagged`.
- Replace missing customer names with `Unknown`.
- Use Delta merge/upsert logic so reruns update existing records instead of blindly appending.

## 4. Build the Gold Layer

1. Create a second Fabric notebook attached to the same `sales` Lakehouse.
2. Import or paste `notebooks/02_transform_data_for_gold.py`.
3. Run it after the Silver table has loaded successfully.
4. Confirm these Gold tables exist:

```text
dbo.dimdate_gold
dbo.dimcustomer_gold
dbo.dimproduct_gold
dbo.factsales_gold
```

Gold responsibilities:

- Create conformed dimensions for date, customer, and product.
- Generate surrogate IDs for customer and product dimensions.
- Create a sales fact table at order-date/customer/product grain.
- Prepare a star schema for SQL endpoint querying and semantic modeling.

## 5. Validate With SQL Analytics Endpoint

Open the Lakehouse SQL analytics endpoint and run queries from:

```text
sql/exploration_queries.sql
```

Minimum validation:

- `dbo.sales_silver` has rows.
- `dbo.factsales_gold` has rows.
- Gold joins return product and date aggregates.
- Customer names are populated, with missing values represented as `Unknown`.

## 6. Prepare the Semantic Model

Use the Gold tables as the reporting layer. Recommended relationships:

```text
dimcustomer_gold.CustomerID -> factsales_gold.CustomerID
dimproduct_gold.ItemID     -> factsales_gold.ItemID
dimdate_gold.OrderDate     -> factsales_gold.OrderDate
```

Recommended measures:

```text
Total Quantity = SUM(factsales_gold[Quantity])
Total Sales    = SUMX(factsales_gold, factsales_gold[Quantity] * (factsales_gold[UnitPrice] + factsales_gold[Tax]))
Order Count    = COUNTROWS(factsales_gold)
```

## 7. Portfolio Evidence

The `assets/screenshots` folder contains evidence for Bronze ingestion, Silver and Gold tables, SQL endpoint validation, notebooks, and semantic model readiness. Keep these screenshots current if you rerun the project in a new Fabric workspace.
