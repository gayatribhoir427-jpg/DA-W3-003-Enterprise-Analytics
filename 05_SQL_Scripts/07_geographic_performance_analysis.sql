
-- 1. COUNTRY-WISE SALES PERFORMANCE

SELECT
    Country,

    COUNT(*) AS transaction_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    SUM(Quantity) AS total_quantity_sold,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,

    ROUND(AVG(Line_Amount), 2) AS average_transaction_value

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Country IS NOT NULL

GROUP BY Country

ORDER BY total_positive_sales DESC;

-- 2. COUNTRY-WISE REVENUE CONTRIBUTION

WITH country_sales AS (
    SELECT
        Country,
        SUM(Line_Amount) AS total_positive_sales
    FROM retail_transactions
    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND Country IS NOT NULL
    GROUP BY Country
),

overall_sales AS (
    SELECT SUM(total_positive_sales) AS total_sales
    FROM country_sales
)

SELECT
    c.Country,

    ROUND(c.total_positive_sales, 2) AS total_positive_sales,

    ROUND(
        c.total_positive_sales * 100.0 /
        NULLIF(o.total_sales, 0),
        2
    ) AS revenue_contribution_percentage

FROM country_sales c
CROSS JOIN overall_sales o

ORDER BY c.total_positive_sales DESC;

-- 3. COUNTRY-WISE CUSTOMER DISTRIBUTION

SELECT
    Country,

    COUNT(DISTINCT "Customer ID") AS unique_customers,

    COUNT(*) AS transaction_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,

    ROUND(
        SUM(Line_Amount) /
        NULLIF(COUNT(DISTINCT "Customer ID"), 0),
        2
    ) AS sales_per_customer

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Country IS NOT NULL
    AND "Customer ID" IS NOT NULL

GROUP BY Country

ORDER BY unique_customers DESC;

-- DIAGNOSTIC: EIRE AND WEST INDIES

SELECT
    Country,
    COUNT(*) AS positive_records,
    COUNT(DISTINCT "Customer ID") AS unique_customers,
    SUM(
        CASE WHEN "Customer ID" IS NULL THEN 1 ELSE 0 END
    ) AS missing_customer_records,
    SUM(
        CASE WHEN Line_Amount IS NULL THEN 1 ELSE 0 END
    ) AS missing_line_amount_records,
    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,
    ROUND(
        SUM(
            CASE
                WHEN "Customer ID" IS NOT NULL
                THEN Line_Amount
                ELSE 0
            END
        ), 2
    ) AS customer_linked_sales

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Country IN ('EIRE', 'West Indies')

GROUP BY Country;

-- 4. COUNTRY-WISE AVERAGE ORDER VALUE

WITH country_orders AS (
    SELECT
        Country,
        Invoice,
        SUM(Line_Amount) AS invoice_value
    FROM retail_transactions
    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND Country IS NOT NULL
        AND Invoice IS NOT NULL
    GROUP BY Country, Invoice
)

SELECT
    Country,

    COUNT(*) AS unique_invoices,

    ROUND(SUM(invoice_value), 2) AS total_positive_sales,

    ROUND(AVG(invoice_value), 2) AS average_order_value,

    ROUND(MIN(invoice_value), 2) AS minimum_order_value,

    ROUND(MAX(invoice_value), 2) AS maximum_order_value

FROM country_orders

GROUP BY Country

ORDER BY average_order_value DESC;

-- 5. COUNTRY-WISE MONTHLY SALES TREND

SELECT
    Country,

    Transaction_Year_Month AS transaction_month,

    COUNT(*) AS transaction_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    ROUND(SUM(Line_Amount), 2) AS monthly_positive_sales

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND Country IS NOT NULL
    AND Transaction_Year_Month IS NOT NULL

GROUP BY
    Country,
    Transaction_Year_Month

ORDER BY
    Country,
    transaction_month;

-- VALIDATE COUNTRY-MONTH SALES TOTALS

WITH country_month_sales AS (
    SELECT
        Country,
        Transaction_Year_Month,
        COUNT(*) AS transaction_records,
        COUNT(DISTINCT Invoice) AS unique_invoices,
        SUM(Line_Amount) AS monthly_sales
    FROM retail_transactions
    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND Country IS NOT NULL
        AND Transaction_Year_Month IS NOT NULL
    GROUP BY Country, Transaction_Year_Month
)

SELECT
    COUNT(*) AS country_month_rows,
    COUNT(DISTINCT Country) AS unique_countries,
    ROUND(SUM(monthly_sales), 2) AS total_positive_sales,
    MIN(monthly_sales) AS minimum_monthly_sales,
    MAX(monthly_sales) AS maximum_monthly_sales

FROM country_month_sales;

-- 6. COUNTRY-WISE TRANSACTION BEHAVIOUR

SELECT
    Country,

    COUNT(*) AS total_transaction_records,

    SUM(
        CASE
            WHEN Transaction_Value_Status = 'Standard_Positive_Value'
            THEN 1 ELSE 0
        END
    ) AS positive_transaction_records,

    SUM(
        CASE
            WHEN Transaction_Value_Status = 'Cancellation_Indicator_Negative_Value'
            THEN 1 ELSE 0
        END
    ) AS cancellation_indicator_records,

    SUM(
        CASE
            WHEN Transaction_Value_Status = 'Zero_Value_Transaction'
            THEN 1 ELSE 0
        END
    ) AS zero_value_records,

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
                THEN Line_Amount ELSE 0
            END
        ), 2
    ) AS cancellation_indicator_value,

    ROUND(SUM(Line_Amount), 2) AS net_transaction_value

FROM retail_transactions

WHERE Country IS NOT NULL

GROUP BY Country

ORDER BY positive_sales DESC;

-- CHECK NIGERIA TRANSACTION BEHAVIOUR

SELECT
    Transaction_Value_Status,
    COUNT(*) AS transaction_records,
    ROUND(SUM(Line_Amount), 2) AS total_transaction_value
FROM retail_transactions
WHERE Country = 'Nigeria'
GROUP BY Transaction_Value_Status
ORDER BY Transaction_Value_Status;

-- VALIDATE COUNTRY-WISE TRANSACTION TOTALS

SELECT
    COUNT(*) AS total_records,

    SUM(CASE
        WHEN Transaction_Value_Status = 'Standard_Positive_Value'
        THEN 1 ELSE 0
    END) AS positive_records,

    SUM(CASE
        WHEN Transaction_Value_Status = 'Cancellation_Indicator_Negative_Value'
        THEN 1 ELSE 0
    END) AS cancellation_indicator_records,

    SUM(CASE
        WHEN Transaction_Value_Status = 'Zero_Value_Transaction'
        THEN 1 ELSE 0
    END) AS zero_value_records,

    ROUND(SUM(CASE
        WHEN Transaction_Value_Status = 'Standard_Positive_Value'
        THEN Line_Amount ELSE 0
    END), 2) AS positive_sales,

    ROUND(SUM(CASE
        WHEN Transaction_Value_Status = 'Cancellation_Indicator_Negative_Value'
        THEN Line_Amount ELSE 0
    END), 2) AS cancellation_indicator_value,

    ROUND(SUM(Line_Amount), 2) AS net_transaction_value

FROM retail_transactions
WHERE Country IS NOT NULL;
-- 7. COUNTRY-WISE CANCELLATION INDICATOR RATIO

SELECT
    p.Country,

    ROUND(
        c.cancellation_value * 100.0 /
        NULLIF(p.positive_sales, 0),
        2
    ) AS cancellation_ratio

FROM
(
    SELECT
        Country,
        SUM(Line_Amount) AS positive_sales
    FROM retail_transactions
    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND Country IS NOT NULL
    GROUP BY Country
) p

LEFT JOIN
(
    SELECT
        Country,
        ABS(SUM(Line_Amount)) AS cancellation_value
    FROM retail_transactions
    WHERE
        Transaction_Value_Status =
        'Cancellation_Indicator_Negative_Value'
        AND Country IS NOT NULL
    GROUP BY Country
) c

ON p.Country = c.Country

ORDER BY cancellation_ratio DESC;