
-- 1. PRODUCT PERFORMANCE OVERVIEW

SELECT

    COUNT(DISTINCT Product_Code) AS unique_products,

    COUNT(*) AS positive_transaction_records,

    SUM(Quantity) AS total_quantity_sold,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,

    ROUND(AVG(Price), 2) AS average_unit_price,

    COUNT(DISTINCT Invoice) AS unique_invoices

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Product_Code IS NOT NULL
    AND Invoice IS NOT NULL;

-- 2. PRODUCT PERFORMANCE DATA VALIDATION

SELECT

    COUNT(*) AS positive_records,

    COUNT(DISTINCT Product_Code) AS unique_product_codes,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    SUM(Quantity) AS total_quantity,

    ROUND(SUM(Line_Amount), 2) AS total_sales,

    SUM(
        CASE
            WHEN Product_Code IS NULL THEN 1
            ELSE 0
        END
    ) AS missing_product_codes,

    SUM(
        CASE
            WHEN Invoice IS NULL THEN 1
            ELSE 0
        END
    ) AS missing_invoice_records

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value';

-- 3. TOP 20 PRODUCTS BY POSITIVE SALES

SELECT

    Product_Code,

    MAX(Description) AS product_description,

    SUM(Quantity) AS total_quantity_sold,

    COUNT(*) AS transaction_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Product_Code IS NOT NULL

GROUP BY Product_Code

ORDER BY total_positive_sales DESC

LIMIT 20;

-- 4. TOP 20 PRODUCTS BY QUANTITY SOLD

SELECT

    Product_Code,

    MAX(Description) AS product_description,

    SUM(Quantity) AS total_quantity_sold,

    COUNT(*) AS transaction_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Product_Code IS NOT NULL

GROUP BY Product_Code

ORDER BY
    total_quantity_sold DESC

LIMIT 20;

-- 5. PRODUCT AVERAGE SELLING PRICE ANALYSIS

SELECT
    Product_Code,
    MAX(Description) AS product_description,
    SUM(Quantity) AS total_quantity_sold,
    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,
    ROUND(
        SUM(Line_Amount) / NULLIF(SUM(Quantity), 0),
        2
    ) AS average_selling_price,
    COUNT(DISTINCT Invoice) AS unique_invoices

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Product_Code IS NOT NULL

GROUP BY Product_Code

HAVING SUM(Quantity) > 0

ORDER BY average_selling_price DESC

LIMIT 20;

-- 6. MERCHANDISE AVERAGE SELLING PRICE ANALYSIS

SELECT
    Product_Code,
    MAX(Description) AS product_description,
    SUM(Quantity) AS total_quantity_sold,
    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,

    ROUND(
        SUM(Line_Amount) / NULLIF(SUM(Quantity), 0),
        2
    ) AS average_selling_price,

    COUNT(DISTINCT Invoice) AS unique_invoices

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Product_Code IS NOT NULL
    AND Product_Code NOT IN (
        'M',
        'DOT',
        'POST',
        'B',
        'AMAZONFEE',
        'ADJUST',
        'ADJUST2'
    )

GROUP BY Product_Code

HAVING SUM(Quantity) > 0

ORDER BY average_selling_price DESC

LIMIT 20;

-- 7. PRODUCT REVENUE CONTRIBUTION ANALYSIS

WITH product_sales AS (
    SELECT
        Product_Code,
        MAX(Description) AS product_description,
        SUM(Quantity) AS total_quantity_sold,
        SUM(Line_Amount) AS total_positive_sales
    FROM retail_transactions
    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND Product_Code IS NOT NULL
    GROUP BY Product_Code
),

total_sales AS (
    SELECT SUM(total_positive_sales) AS overall_positive_sales
    FROM product_sales
)

SELECT
    p.Product_Code,
    p.product_description,
    p.total_quantity_sold,
    ROUND(p.total_positive_sales, 2) AS total_positive_sales,

    ROUND(
        p.total_positive_sales * 100.0 /
        NULLIF(t.overall_positive_sales, 0),
        2
    ) AS revenue_contribution_percentage

FROM product_sales p
CROSS JOIN total_sales t

ORDER BY p.total_positive_sales DESC

LIMIT 20;

-- 8. TOP 20 PRODUCTS BY INVOICE FREQUENCY

SELECT
    Product_Code,
    MAX(Description) AS product_description,
    COUNT(DISTINCT Invoice) AS unique_invoices,
    COUNT(*) AS transaction_records,
    SUM(Quantity) AS total_quantity_sold,
    ROUND(SUM(Line_Amount), 2) AS total_positive_sales

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Product_Code IS NOT NULL

GROUP BY Product_Code

ORDER BY
    unique_invoices DESC

LIMIT 20;
