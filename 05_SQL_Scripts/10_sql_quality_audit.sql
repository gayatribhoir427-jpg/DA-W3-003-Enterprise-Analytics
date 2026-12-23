SELECT
    COUNT(*) AS total_records,

    SUM(CASE
        WHEN Transaction_Value_Status = 'Standard_Positive_Value'
        THEN 1 ELSE 0
    END) AS positive_records,

    SUM(CASE
        WHEN Transaction_Value_Status = 'Cancellation_Indicator_Negative_Value'
        THEN 1 ELSE 0
    END) AS cancellation_records,

    SUM(CASE
        WHEN Transaction_Value_Status = 'Zero_Value_Transaction'
        THEN 1 ELSE 0
    END) AS zero_value_records,

    SUM(CASE
        WHEN Transaction_Value_Status = 'Bad_Debt_Adjustment_Negative_Value'
        THEN 1 ELSE 0
    END) AS bad_debt_records

FROM retail_transactions;

SELECT
    COUNT(*) AS total_records,

    SUM(CASE WHEN Invoice IS NULL THEN 1 ELSE 0 END) AS missing_invoice,

    SUM(CASE WHEN Description IS NULL THEN 1 ELSE 0 END) AS missing_description,

    SUM(CASE WHEN "Customer ID" IS NULL THEN 1 ELSE 0 END) AS missing_customer_id,

    SUM(CASE WHEN Country IS NULL THEN 1 ELSE 0 END) AS missing_country,

    SUM(CASE WHEN Product_Code IS NULL THEN 1 ELSE 0 END) AS missing_product_code

FROM retail_transactions;

WITH duplicate_groups AS (
    SELECT
        COUNT(*) AS group_count
    FROM retail_transactions
    GROUP BY
        Invoice,
        StockCode,
        Description,
        Quantity,
        InvoiceDate,
        Price,
        "Customer ID",
        Country
    HAVING COUNT(*) > 1
)
SELECT
    COALESCE(SUM(group_count - 1), 0) AS duplicate_records
FROM duplicate_groups;

SELECT
    COUNT(DISTINCT Invoice) AS unique_invoices,
    COUNT(DISTINCT "Customer ID") AS unique_customers,
    COUNT(DISTINCT Product_Code) AS unique_products,
    COUNT(DISTINCT Country) AS unique_countries
FROM retail_transactions;

SELECT
    COUNT(*) AS total_months,
    SUM(total_transaction_records) AS total_records,
    SUM(positive_records) AS total_positive_records,
    ROUND(SUM(positive_sales), 2) AS total_positive_sales,
    ROUND(SUM(cancellation_indicator_value), 2) AS total_cancellation_indicator_value
FROM vw_monthly_sales_performance;


SELECT
    COUNT(*) AS total_customers,
    SUM(total_invoices) AS total_customer_invoices,
    SUM(total_transaction_records) AS total_customer_transaction_records,
    ROUND(SUM(total_positive_sales), 2) AS total_customer_positive_sales,
    MIN(first_purchase_date) AS first_purchase_date,
    MAX(last_purchase_date) AS last_purchase_date
FROM vw_customer_sales_performance;

SELECT
    ROUND(SUM(Line_Amount), 2) AS exact_customer_sales
FROM retail_transactions
WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Customer_Analysis_Eligible = 1
    AND "Customer ID" IS NOT NULL
    AND Invoice IS NOT NULL;

    SELECT
    COUNT(*) AS total_products,
    SUM(total_transaction_records) AS total_product_transaction_records,
    SUM(total_quantity_sold) AS total_quantity_sold
FROM vw_product_sales_performance;

SELECT
    COUNT(*) AS total_countries,
    SUM(total_transaction_records) AS total_country_transaction_records,
    SUM(positive_records) AS total_positive_records,
    ROUND(SUM(positive_sales), 2) AS total_positive_sales,
    ROUND(SUM(revenue_contribution_percentage), 2) AS total_revenue_contribution_percentage
FROM vw_country_sales_performance;

SELECT
    (SELECT COUNT(*)
     FROM retail_transactions) AS total_records,

    (SELECT COUNT(*)
     FROM vw_customer_sales_performance) AS total_customers,

    (SELECT COUNT(*)
     FROM vw_product_sales_performance) AS total_products,

    (SELECT COUNT(*)
     FROM vw_country_sales_performance) AS total_countries,

    (SELECT COUNT(*)
     FROM vw_monthly_sales_performance) AS total_months,

    (SELECT COUNT(*)
     FROM sqlite_master
     WHERE type = 'view'
       AND name IN (
           'vw_monthly_sales_performance',
           'vw_customer_sales_performance',
           'vw_product_sales_performance',
           'vw_country_sales_performance'
       )) AS total_views,

    (SELECT ROUND(SUM(Line_Amount), 2)
     FROM retail_transactions
     WHERE Transaction_Value_Status = 'Standard_Positive_Value'
    ) AS positive_sales,

    (SELECT ROUND(SUM(Line_Amount), 2)
     FROM retail_transactions
    ) AS net_transaction_value;