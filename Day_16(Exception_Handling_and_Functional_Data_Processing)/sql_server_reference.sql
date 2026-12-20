-- SQL Server reference query for Day 16 Set 3 reconciliation.
-- Import data/sales.csv into dbo.Sales after excluding/rejecting rows with NULL/blank Price.
-- Use DECIMAL for currency to avoid floating-point rounding differences.

-- Revenue per category
SELECT
    Category,
    CAST(SUM(CAST(Quantity AS DECIMAL(18, 2)) * CAST(Price AS DECIMAL(18, 2))) AS DECIMAL(18, 2)) AS Revenue
FROM dbo.Sales
WHERE Price IS NOT NULL
GROUP BY Category
ORDER BY Category;

-- Month-wise revenue
SELECT
    CONVERT(char(7), OrderDate, 126) AS SalesMonth,
    CAST(SUM(Quantity * Price) AS DECIMAL(18, 2)) AS Revenue
FROM dbo.Sales
WHERE Price IS NOT NULL
GROUP BY CONVERT(char(7), OrderDate, 126)
ORDER BY SalesMonth;

-- Top 5 customers
SELECT TOP (5)
    Customer,
    CAST(SUM(Quantity * Price) AS DECIMAL(18, 2)) AS Revenue
FROM dbo.Sales
WHERE Price IS NOT NULL
GROUP BY Customer
ORDER BY Revenue DESC, Customer ASC;
