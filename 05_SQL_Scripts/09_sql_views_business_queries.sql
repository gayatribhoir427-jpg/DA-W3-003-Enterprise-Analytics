-- =====================================================
-- STEP 9: SQL VIEWS & BUSINESS QUERIES
-- Project: DA-W3-003 Enterprise Analytics
-- Database: enterprise_analytics.db
-- =====================================================

-- 9.1 MONTHLY SALES PERFORMANCE VIEW

DROP VIEW IF EXISTS vw_monthly_sales_performance;
CREATE VIEW vw_monthly_sales_performance AS
SELECT
    Transaction_Year_Month AS transaction_month,

    COUNT(*) AS total_transaction_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    SUM(
        CASE
            WHEN Transaction_Value_Status = 'Standard_Positive_Value'
            THEN 1 ELSE 0
        END
    ) AS positive_records,

    ROUND(
        SUM(
            CASE
                WHEN Transaction_Value_Status = 'Standard_Positive_Value'
                THEN Line_Amount ELSE 0
            END
        ), 2
    ) AS positive_sales,

    ROUND(
        SUM(
            CASE
                WHEN Transaction_Value_Status = 'Cancellation_Indicator_Negative_Value'
                THEN ABS(Line_Amount) ELSE 0
            END
        ), 2
    ) AS cancellation_indicator_value

FROM retail_transactions

WHERE Transaction_Year_Month IS NOT NULL

GROUP BY Transaction_Year_Month;

SELECT *
FROM vw_monthly_sales_performance
ORDER BY transaction_month;

DROP VIEW IF EXISTS vw_customer_sales_performance;
CREATE VIEW vw_customer_sales_performance AS
SELECT
    "Customer ID" AS customer_id,

    COUNT(DISTINCT Invoice) AS total_invoices,

    COUNT(*) AS total_transaction_records,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,

    ROUND(AVG(Line_Amount), 2) AS average_transaction_value,

    MIN(Transaction_Date) AS first_purchase_date,

    MAX(Transaction_Date) AS last_purchase_date

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Customer_Analysis_Eligible = 1
    AND "Customer ID" IS NOT NULL
    AND Invoice IS NOT NULL

GROUP BY "Customer ID";

SELECT *
FROM vw_customer_sales_performance
ORDER BY total_positive_sales DESC
LIMIT 20;

DROP VIEW IF EXISTS vw_product_sales_performance;

CREATE VIEW vw_product_sales_performance AS
SELECT
    Product_Code AS product_code,

    MAX(Description) AS product_description,

    COUNT(DISTINCT Invoice) AS total_invoices,

    COUNT(*) AS total_transaction_records,

    SUM(Quantity) AS total_quantity_sold,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,

    ROUND(AVG(Price), 2) AS average_selling_price

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Product_Code IS NOT NULL

GROUP BY Product_Code;

SELECT *
FROM vw_product_sales_performance
ORDER BY total_positive_sales DESC
LIMIT 20;

DROP VIEW IF EXISTS vw_country_sales_performance;

CREATE VIEW vw_country_sales_performance AS
SELECT
    Country AS country,

    COUNT(*) AS total_transaction_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    SUM(
        CASE
            WHEN Transaction_Value_Status = 'Standard_Positive_Value'
            THEN 1 ELSE 0
        END
    ) AS positive_records,

    ROUND(
        SUM(
            CASE
                WHEN Transaction_Value_Status = 'Standard_Positive_Value'
                THEN Line_Amount ELSE 0
            END
        ), 2
    ) AS positive_sales,

    ROUND(
        SUM(
            CASE
                WHEN Transaction_Value_Status = 'Standard_Positive_Value'
                THEN Line_Amount ELSE 0
            END
        ) * 100.0 / 20476634.02,
        2
    ) AS revenue_contribution_percentage

FROM retail_transactions

WHERE Country IS NOT NULL

GROUP BY Country;

SELECT *
FROM vw_country_sales_performance
ORDER BY positive_sales DESC;

SELECT
    name AS view_name
FROM sqlite_master
WHERE type = 'view'
AND name IN (
    'vw_monthly_sales_performance',
    'vw_customer_sales_performance',
    'vw_product_sales_performance',
    'vw_country_sales_performance'
)
ORDER BY name;

-- 9.6 COMBINED BUSINESS SUMMARY
SELECT
    (SELECT COUNT(*)
     FROM retail_transactions) AS total_transaction_records,

    (SELECT COUNT(DISTINCT Invoice)
     FROM retail_transactions) AS total_unique_invoices,

    (SELECT COUNT(*)
     FROM vw_customer_sales_performance) AS total_customers,

    (SELECT COUNT(*)
     FROM vw_product_sales_performance) AS total_products,

    (SELECT COUNT(*)
     FROM vw_country_sales_performance) AS total_countries,

    (SELECT ROUND(SUM(Line_Amount), 2)
     FROM retail_transactions
     WHERE Transaction_Value_Status = 'Standard_Positive_Value')
     AS total_positive_sales,

    (SELECT ROUND(SUM(ABS(Line_Amount)), 2)
     FROM retail_transactions
     WHERE Transaction_Value_Status = 'Cancellation_Indicator_Negative_Value')
     AS total_cancellation_indicator_value;

     SELECT
    customer_id,
    total_invoices,
    total_positive_sales,
    average_transaction_value
FROM vw_customer_sales_performance
ORDER BY total_positive_sales DESC
LIMIT 10;

SELECT
    product_code,
    product_description,
    total_invoices,
    total_quantity_sold,
    total_positive_sales
FROM vw_product_sales_performance
ORDER BY total_positive_sales DESC
LIMIT 10;

SELECT
    country,
    total_transaction_records,
    unique_invoices,
    positive_sales,
    revenue_contribution_percentage
FROM vw_country_sales_performance
ORDER BY positive_sales DESC
LIMIT 10;


SELECT
    transaction_month,
    total_transaction_records,
    unique_invoices,
    positive_records,
    positive_sales,
    cancellation_indicator_value
FROM vw_monthly_sales_performance
ORDER BY positive_sales DESC
LIMIT 10;

SELECT
    product_code,
    product_description,
    total_invoices,
    total_quantity_sold,
    total_positive_sales
FROM vw_product_sales_performance
ORDER BY total_quantity_sold DESC
LIMIT 10;


SELECT
    customer_id,
    total_invoices,
    total_transaction_records,
    total_positive_sales
FROM vw_customer_sales_performance
ORDER BY total_invoices DESC
LIMIT 10;


SELECT
    (SELECT COUNT(*)
     FROM sqlite_master
     WHERE type = 'view'
       AND name IN (
           'vw_monthly_sales_performance',
           'vw_customer_sales_performance',
           'vw_product_sales_performance',
           'vw_country_sales_performance'
       )) AS total_views_created,

    (SELECT COUNT(*) FROM vw_monthly_sales_performance) AS monthly_view_rows,

    (SELECT COUNT(*) FROM vw_customer_sales_performance) AS customer_view_rows,

    (SELECT COUNT(*) FROM vw_product_sales_performance) AS product_view_rows,

    (SELECT COUNT(*) FROM vw_country_sales_performance) AS country_view_rows;