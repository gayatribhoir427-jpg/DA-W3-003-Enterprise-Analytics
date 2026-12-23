
-- ============================================================
-- DA-W3-003: CUSTOMER PERFORMANCE ANALYSIS
-- ============================================================

-- 1. CUSTOMER-WISE SALES PERFORMANCE

SELECT

    CAST("Customer ID" AS INTEGER) AS customer_id,

    COUNT(*) AS transaction_records,

    COUNT(DISTINCT Invoice) AS unique_invoices,

    COUNT(DISTINCT Product_Code) AS unique_products,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,

    ROUND(AVG(Line_Amount), 2) AS average_transaction_value,

    SUM(Quantity) AS total_quantity_purchased

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND "Customer ID" IS NOT NULL
    AND Invoice IS NOT NULL

GROUP BY "Customer ID"

ORDER BY total_positive_sales DESC;

-- 2. TOP 20 CUSTOMERS BY POSITIVE SALES

SELECT

    CAST("Customer ID" AS INTEGER) AS customer_id,

    COUNT(DISTINCT Invoice) AS total_invoices,

    COUNT(DISTINCT Product_Code) AS unique_products,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,

    ROUND(AVG(Line_Amount), 2) AS average_transaction_value

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND "Customer ID" IS NOT NULL
    AND Invoice IS NOT NULL

GROUP BY "Customer ID"

ORDER BY total_positive_sales DESC

LIMIT 20;

-- 3. CUSTOMER PURCHASE FREQUENCY ANALYSIS

SELECT

    COUNT(*) AS total_customers,

    ROUND(AVG(invoice_count), 2) AS average_invoices_per_customer,

    MIN(invoice_count) AS minimum_invoices,

    MAX(invoice_count) AS maximum_invoices

FROM (
    SELECT
        "Customer ID",
        COUNT(DISTINCT Invoice) AS invoice_count

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID"
);

-- VALIDATE CUSTOMER INVOICE FREQUENCY

SELECT

    COUNT(*) AS total_customers,

    SUM(invoice_count) AS total_customer_invoices,

    MIN(invoice_count) AS minimum_invoices,

    MAX(invoice_count) AS maximum_invoices

FROM (
    SELECT
        "Customer ID",
        COUNT(DISTINCT Invoice) AS invoice_count

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID"
);

-- 5. REVENUE CONTRIBUTION BY PURCHASE FREQUENCY

WITH customer_summary AS (

    SELECT
        "Customer ID",

        COUNT(DISTINCT Invoice) AS invoice_count,

        SUM(Line_Amount) AS customer_sales

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID"
),

segmented_customers AS (

    SELECT
        CASE
            WHEN invoice_count = 1 THEN 'One-Time'
            WHEN invoice_count BETWEEN 2 AND 5 THEN 'Low (2-5)'
            WHEN invoice_count BETWEEN 6 AND 15 THEN 'Medium (6-15)'
            WHEN invoice_count BETWEEN 16 AND 50 THEN 'High (16-50)'
            ELSE 'Very High (>50)'
        END AS purchase_frequency_segment,

        customer_sales

    FROM customer_summary
)

SELECT

    purchase_frequency_segment,

    COUNT(*) AS customer_count,

    ROUND(SUM(customer_sales), 2) AS total_positive_sales,

    ROUND(
        SUM(customer_sales) * 100.0 /
        (SELECT SUM(customer_sales) FROM segmented_customers),
        2
    ) AS sales_contribution_percentage

FROM segmented_customers

GROUP BY purchase_frequency_segment

ORDER BY
    CASE purchase_frequency_segment
        WHEN 'One-Time' THEN 1
        WHEN 'Low (2-5)' THEN 2
        WHEN 'Medium (6-15)' THEN 3
        WHEN 'High (16-50)' THEN 4
        ELSE 5
    END;

-- 6. CUSTOMER AVERAGE ORDER VALUE

WITH customer_orders AS (

    SELECT
        "Customer ID",
        Invoice,
        SUM(Line_Amount) AS order_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID", Invoice
)

SELECT

    COUNT(*) AS total_customer_orders,

    COUNT(DISTINCT "Customer ID") AS total_customers,

    ROUND(AVG(order_value), 2) AS average_order_value,

    ROUND(MIN(order_value), 2) AS minimum_order_value,

    ROUND(MAX(order_value), 2) AS maximum_order_value

FROM customer_orders;

-- 7. CUSTOMER REVENUE RANKING

WITH customer_sales AS (

    SELECT
        "Customer ID",

        ROUND(SUM(Line_Amount), 2) AS total_sales

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID"
)

SELECT

    CAST("Customer ID" AS INTEGER) AS customer_id,

    total_sales,

    RANK() OVER (
        ORDER BY total_sales DESC
    ) AS sales_rank

FROM customer_sales

ORDER BY sales_rank

LIMIT 20;

-- 8. CUSTOMER REVENUE CONCENTRATION ANALYSIS

WITH customer_sales AS (

    SELECT
        "Customer ID",
        SUM(Line_Amount) AS total_sales

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID"
),

ranked_customers AS (

    SELECT
        total_sales,

        ROW_NUMBER() OVER (
            ORDER BY total_sales DESC
        ) AS customer_rank

    FROM customer_sales
),

concentration AS (

    SELECT
        SUM(total_sales) AS overall_sales,

        SUM(CASE WHEN customer_rank <= 10
            THEN total_sales ELSE 0 END) AS top_10_sales,

        SUM(CASE WHEN customer_rank <= 50
            THEN total_sales ELSE 0 END) AS top_50_sales,

        SUM(CASE WHEN customer_rank <= 100
            THEN total_sales ELSE 0 END) AS top_100_sales,

        SUM(CASE WHEN customer_rank <= 250
            THEN total_sales ELSE 0 END) AS top_250_sales

    FROM ranked_customers
)

SELECT

    ROUND(overall_sales, 2) AS overall_sales,

    ROUND(top_10_sales, 2) AS top_10_sales,

    ROUND(top_10_sales * 100.0 / overall_sales, 2)
        AS top_10_contribution_percentage,

    ROUND(top_50_sales * 100.0 / overall_sales, 2)
        AS top_50_contribution_percentage,

    ROUND(top_100_sales * 100.0 / overall_sales, 2)
        AS top_100_contribution_percentage,

    ROUND(top_250_sales * 100.0 / overall_sales, 2)
        AS top_250_contribution_percentage

FROM concentration;

-- 9. REPEAT VS ONE-TIME CUSTOMER ANALYSIS

WITH customer_orders AS (

    SELECT
        "Customer ID",

        COUNT(DISTINCT Invoice) AS invoice_count,

        SUM(Line_Amount) AS total_sales

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID"
),

customer_segments AS (

    SELECT

        CASE
            WHEN invoice_count = 1 THEN 'One-Time'
            ELSE 'Repeat'
        END AS customer_type,

        total_sales

    FROM customer_orders
)

SELECT

    customer_type,

    COUNT(*) AS customer_count,

    ROUND(SUM(total_sales), 2) AS total_positive_sales,

    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM customer_orders),
        2
    ) AS customer_percentage,

    ROUND(
        SUM(total_sales) * 100.0 /
        (SELECT SUM(total_sales) FROM customer_orders),
        2
    ) AS sales_contribution_percentage

FROM customer_segments

GROUP BY customer_type

ORDER BY
    CASE customer_type
        WHEN 'One-Time' THEN 1
        ELSE 2
    END;

-- 10. FINAL CUSTOMER PERFORMANCE SUMMARY

SELECT

    COUNT(DISTINCT "Customer ID") AS total_customers,

    COUNT(DISTINCT Invoice) AS total_invoices,

    COUNT(*) AS positive_transaction_records,

    ROUND(SUM(Line_Amount), 2) AS total_positive_sales,

    ROUND(AVG(Line_Amount), 2) AS average_transaction_value

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND "Customer ID" IS NOT NULL
    AND Invoice IS NOT NULL;
