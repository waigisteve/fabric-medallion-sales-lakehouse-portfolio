-- Microsoft Fabric SQL Analytics Endpoint Queries
-- Use these queries to validate the Silver and Gold layers.

-- 1. Silver layer row count
SELECT COUNT(*) AS SilverRowCount
FROM dbo.sales_silver;

-- 2. Yearly sales from Silver layer
SELECT
    YEAR(OrderDate) AS [Year],
    CAST(SUM(Quantity * (UnitPrice + Tax)) AS DECIMAL(12, 2)) AS TotalSales
FROM dbo.sales_silver
GROUP BY YEAR(OrderDate)
ORDER BY YEAR(OrderDate);

-- 3. Top 10 customers by quantity
-- Fabric SQL endpoint uses T-SQL syntax, so use TOP instead of LIMIT.
SELECT TOP 10
    CustomerName,
    SUM(Quantity) AS TotalQuantity
FROM dbo.sales_silver
GROUP BY CustomerName
ORDER BY TotalQuantity DESC;

-- 4. Gold fact table validation
SELECT COUNT(*) AS FactSalesRows
FROM dbo.factsales_gold;

-- 5. Sales by product from Gold star schema
SELECT TOP 10
    p.ItemName,
    SUM(f.Quantity) AS TotalQuantity,
    CAST(SUM(f.Quantity * (f.UnitPrice + f.Tax)) AS DECIMAL(12, 2)) AS TotalSales
FROM dbo.factsales_gold AS f
INNER JOIN dbo.dimproduct_gold AS p
    ON f.ItemID = p.ItemID
GROUP BY p.ItemName
ORDER BY TotalSales DESC;

-- 6. Sales by year from Gold star schema
SELECT
    d.[Year],
    CAST(SUM(f.Quantity * (f.UnitPrice + f.Tax)) AS DECIMAL(12, 2)) AS TotalSales
FROM dbo.factsales_gold AS f
INNER JOIN dbo.dimdate_gold AS d
    ON f.OrderDate = d.OrderDate
GROUP BY d.[Year]
ORDER BY d.[Year];
