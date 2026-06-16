# Data Model

The project uses a medallion architecture that separates raw storage, cleaned Delta data, and analytics-ready dimensional modeling.

## Bronze

Bronze stores raw yearly CSV files in OneLake:

```text
Files/bronze/2019.csv
Files/bronze/2020.csv
Files/bronze/2021.csv
```

Bronze is append-only source storage for lineage, replay, and auditability.

## Silver: `dbo.sales_silver`

Grain: one sales order line.

Key columns:

| Column | Purpose |
|---|---|
| `SalesOrderNumber` | Source sales order identifier |
| `SalesOrderLineNumber` | Line number inside the sales order |
| `OrderDate` | Date the order was placed |
| `CustomerName` | Standardized customer name |
| `Email` | Customer email from the source file |
| `Item` | Raw item description |
| `Quantity` | Ordered quantity |
| `UnitPrice` | Unit price |
| `Tax` | Tax amount |
| `FileName` | Source-file lineage |
| `IsFlagged` | Quality flag for records before the target date |
| `CreatedTS` | Insert timestamp |
| `ModifiedTS` | Last update timestamp |

The Silver merge key is based on order number, order date, customer, and item. This supports rerunnable loads while preserving audit fields.

## Gold Dimensions

### `dbo.dimdate_gold`

Grain: one row per order date.

Attributes include day, month, year, `MMM-yyyy`, and `yyyyMM` values for reporting.

### `dbo.dimcustomer_gold`

Grain: one row per customer name and email.

`CustomerID` is a generated surrogate key used by the fact table.

### `dbo.dimproduct_gold`

Grain: one row per parsed product name and product detail.

`ItemID` is a generated surrogate key used by the fact table.

## Gold Fact: `dbo.factsales_gold`

Grain: one row per order date, customer, and product.

Relationships:

```text
dimcustomer_gold.CustomerID -> factsales_gold.CustomerID
dimproduct_gold.ItemID     -> factsales_gold.ItemID
dimdate_gold.OrderDate     -> factsales_gold.OrderDate
```

Recommended report fields:

| Metric | Definition |
|---|---|
| Total Quantity | `SUM(Quantity)` |
| Total Sales | `SUM(Quantity * (UnitPrice + Tax))` |
| Customer Sales | Total sales grouped by customer |
| Product Sales | Total sales grouped by product |
| Yearly Sales | Total sales grouped by date dimension year |

## Validation Rules

- Silver row count should be greater than zero after ingestion.
- Gold fact row count should be greater than zero after Gold transformation.
- `CustomerID` and `ItemID` should resolve for fact rows.
- The SQL endpoint should return results for product, customer, and yearly sales queries.
