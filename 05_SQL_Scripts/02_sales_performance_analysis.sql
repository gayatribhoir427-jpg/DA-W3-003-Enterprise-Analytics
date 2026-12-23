
-- ============================================================
-- DA-W3-003: SQL SALES PERFORMANCE ANALYSIS
-- ============================================================

-- 1. OVERALL SALES PERFORMANCE

SELECT

    COUNT(*) AS total_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    COUNT(DISTINCT "Customer ID") AS unique_customers,

    COUNT(DISTINCT Product_Code) AS unique_products,

    ROUND(
        SUM(
            CASE
                WHEN Transaction_Value_Status =
                'Standard_Positive_Value'
                THEN Line_Amount
                ELSE 0
            END
        ), 2
    ) AS positive_sales,

    ROUND(
        SUM(
            CASE
                WHEN Transaction_Value_Status =
                'Cancellation_Indicator_Negative_Value'
                THEN Line_Amount
                ELSE 0
            END
        ), 2
    ) AS cancellation_indicator_value,

    ROUND(
        SUM(
            CASE
                WHEN Transaction_Value_Status =
                'Bad_Debt_Adjustment_Negative_Value'
                THEN Line_Amount
                ELSE 0
            END
        ), 2
    ) AS bad_debt_adjustment,

    ROUND(SUM(Line_Amount), 2)
        AS net_transaction_value

FROM retail_transactions;

-- ============================================================
-- 2. MONTHLY SALES PERFORMANCE
-- ============================================================

SELECT
    Transaction_Year_Month,

    COUNT(*) AS positive_sales_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    COUNT(DISTINCT "Customer ID") AS unique_customers,

    ROUND(SUM(Line_Amount), 2) AS monthly_positive_sales

FROM retail_transactions

WHERE Transaction_Value_Status = 'Standard_Positive_Value'

GROUP BY Transaction_Year_Month

ORDER BY Transaction_Year_Month;

-- ============================================================
-- 3. TOP 10 PRODUCTS BY POSITIVE SALES
-- ============================================================

SELECT
    Product_Code,

    MAX(Description) AS representative_description,

    COUNT(*) AS transaction_records,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales

FROM retail_transactions

WHERE Transaction_Value_Status = 'Standard_Positive_Value'

GROUP BY Product_Code

ORDER BY total_positive_sales DESC

LIMIT 10;

-- ============================================================
-- 4. PRODUCT ANALYSIS ELIGIBILITY CHECK
-- ============================================================

SELECT
    Product_Analysis_Eligible,

    COUNT(*) AS total_records,

    COUNT(DISTINCT Product_Code) AS unique_product_codes,

    ROUND(SUM(Line_Amount), 2) AS total_line_amount

FROM retail_transactions

GROUP BY Product_Analysis_Eligible

ORDER BY Product_Analysis_Eligible DESC;

-- ============================================================
-- 5. NON-OPERATIONAL PRODUCT FILTER VALIDATION
-- ============================================================

SELECT

    COUNT(*) AS total_positive_records,

    SUM(
        CASE
            WHEN Product_Code IN ('M', 'DOT', 'POST')
            THEN 1
            ELSE 0
        END
    ) AS excluded_operational_records,

    SUM(
        CASE
            WHEN Product_Code NOT IN ('M', 'DOT', 'POST')
            THEN 1
            ELSE 0
        END
    ) AS remaining_records,

    ROUND(
        SUM(
            CASE
                WHEN Product_Code NOT IN ('M', 'DOT', 'POST')
                THEN Line_Amount
                ELSE 0
            END
        ), 2
    ) AS remaining_positive_sales

FROM retail_transactions

WHERE Transaction_Value_Status = 'Standard_Positive_Value';


-- ============================================================
-- 6. TOP 10 NON-OPERATIONAL PRODUCTS
-- ============================================================

SELECT

    Product_Code,

    MAX(Description) AS product_description,

    COUNT(*) AS transaction_records,

    ROUND(SUM(Line_Amount), 2) AS positive_sales_value,

    SUM(Quantity) AS total_quantity

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'

    AND Product_Code NOT IN ('M', 'DOT', 'POST')

GROUP BY Product_Code

ORDER BY positive_sales_value DESC

LIMIT 10;

-- ============================================================
-- 7. TOP 10 PRODUCT VALIDATION
-- ============================================================

SELECT

    COUNT(*) AS top_10_product_count,

    SUM(
        CASE
            WHEN Product_Code IN ('M', 'DOT', 'POST')
            THEN 1
            ELSE 0
        END
    ) AS operational_codes_found,

    ROUND(SUM(positive_sales_value), 2)
        AS top_10_combined_sales

FROM (
    SELECT
        Product_Code,
        SUM(Line_Amount) AS positive_sales_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND Product_Code NOT IN ('M', 'DOT', 'POST')

    GROUP BY Product_Code

    ORDER BY positive_sales_value DESC

    LIMIT 10
);

-- ============================================================
-- 8. COUNTRY-WISE POSITIVE SALES PERFORMANCE
-- ============================================================

SELECT

    Country,

    COUNT(*) AS transaction_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    ROUND(SUM(Line_Amount), 2) AS positive_sales,

    ROUND(
        SUM(Line_Amount) * 100.0 /
        SUM(SUM(Line_Amount)) OVER (),
        2
    ) AS sales_contribution_percentage

FROM retail_transactions

WHERE Transaction_Value_Status = 'Standard_Positive_Value'

GROUP BY Country

ORDER BY positive_sales DESC;


-- ============================================================
-- 9. COUNTRY SALES CONTRIBUTION VALIDATION
-- ============================================================

WITH country_sales AS (

    SELECT
        Country,
        SUM(Line_Amount) AS positive_sales

    FROM retail_transactions

    WHERE Transaction_Value_Status = 'Standard_Positive_Value'

    GROUP BY Country
),

overall_totals AS (

    SELECT
        COUNT(*) AS total_countries,
        SUM(positive_sales) AS total_positive_sales

    FROM country_sales
)

SELECT

    overall_totals.total_countries,

    ROUND(overall_totals.total_positive_sales, 2)
        AS total_positive_sales,

    ROUND(
        overall_totals.total_positive_sales * 100.0 /
        overall_totals.total_positive_sales,
        2
    ) AS total_contribution_percentage,

    ROUND(
        SUM(
            CASE
                WHEN country_sales.Country = 'United Kingdom'
                THEN country_sales.positive_sales
                ELSE 0
            END
        ), 2
    ) AS uk_positive_sales,

    ROUND(
        SUM(
            CASE
                WHEN country_sales.Country = 'United Kingdom'
                THEN country_sales.positive_sales
                ELSE 0
            END
        ) * 100.0 / overall_totals.total_positive_sales,
        2
    ) AS uk_sales_contribution_percentage

FROM country_sales

CROSS JOIN overall_totals

GROUP BY
    overall_totals.total_countries,
    overall_totals.total_positive_sales;
