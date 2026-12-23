
-- 1. MONTHLY ACTIVE CUSTOMER OVERVIEW

SELECT
    Transaction_Year_Month AS transaction_month,

    COUNT(DISTINCT "Customer ID") AS active_customers,

    COUNT(DISTINCT Invoice) AS total_invoices,

    ROUND(SUM(Line_Amount), 2) AS positive_sales

FROM retail_transactions

WHERE
    Transaction_Value_Status = 'Standard_Positive_Value'
    AND "Customer ID" IS NOT NULL
    AND Invoice IS NOT NULL
    AND Transaction_Date IS NOT NULL

GROUP BY Transaction_Year_Month

ORDER BY transaction_month;

-- 2. MONTHLY NEW VS RETURNING CUSTOMERS

WITH customer_first_purchase AS (

    SELECT
        "Customer ID",
        MIN(Transaction_Year_Month) AS first_purchase_month

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

monthly_customer_activity AS (

    SELECT DISTINCT
        Transaction_Year_Month AS transaction_month,
        "Customer ID"

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL
)

SELECT
    m.transaction_month,

    COUNT(*) AS active_customers,

    SUM(
        CASE
            WHEN m.transaction_month = f.first_purchase_month
            THEN 1
            ELSE 0
        END
    ) AS new_customers,

    SUM(
        CASE
            WHEN m.transaction_month > f.first_purchase_month
            THEN 1
            ELSE 0
        END
    ) AS returning_customers

FROM monthly_customer_activity m

JOIN customer_first_purchase f
    ON m."Customer ID" = f."Customer ID"

GROUP BY m.transaction_month

ORDER BY m.transaction_month;

-- 3. MONTHLY RETURNING CUSTOMER RATE

WITH customer_first_purchase AS (

    SELECT
        "Customer ID",
        MIN(Transaction_Year_Month) AS first_purchase_month

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

monthly_customer_activity AS (

    SELECT DISTINCT
        Transaction_Year_Month AS transaction_month,
        "Customer ID"

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL
),

customer_classification AS (

    SELECT
        m.transaction_month,
        m."Customer ID",

        CASE
            WHEN m.transaction_month = f.first_purchase_month
            THEN 'New'
            ELSE 'Returning'
        END AS customer_type

    FROM monthly_customer_activity m

    JOIN customer_first_purchase f
        ON m."Customer ID" = f."Customer ID"
)

SELECT
    transaction_month,

    COUNT(*) AS active_customers,

    SUM(
        CASE WHEN customer_type = 'Returning'
        THEN 1 ELSE 0 END
    ) AS returning_customers,

    ROUND(
        SUM(
            CASE WHEN customer_type = 'Returning'
            THEN 1 ELSE 0 END
        ) * 100.0 / COUNT(*),
        2
    ) AS returning_customer_percentage

FROM customer_classification

GROUP BY transaction_month

ORDER BY transaction_month;

-- 4. MONTH-OVER-MONTH CUSTOMER RETENTION

WITH monthly_customers AS (

    SELECT DISTINCT
        Transaction_Year_Month AS transaction_month,
        "Customer ID"

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL
),

monthly_customer_counts AS (

    SELECT
        transaction_month,
        COUNT(*) AS active_customers

    FROM monthly_customers

    GROUP BY transaction_month
),

customer_month_pairs AS (

    SELECT
        current_month.transaction_month,

        COUNT(*) AS current_month_customers,

        COUNT(next_month."Customer ID") AS retained_customers

    FROM monthly_customers current_month

    LEFT JOIN monthly_customers next_month

        ON current_month."Customer ID" = next_month."Customer ID"

        AND next_month.transaction_month =
            STRFTIME(
                '%Y-%m',
                DATE(current_month.transaction_month || '-01', '+1 month')
            )

    GROUP BY current_month.transaction_month
)

SELECT
    transaction_month,
    current_month_customers,
    retained_customers,

    ROUND(
        retained_customers * 100.0 /
        current_month_customers,
        2
    ) AS next_month_retention_percentage

FROM customer_month_pairs

ORDER BY transaction_month;

-- 5. CUSTOMER COHORT RETENTION MATRIX

WITH customer_first_purchase AS (

    SELECT
        "Customer ID",
        MIN(Transaction_Year_Month) AS cohort_month

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

customer_activity AS (

    SELECT DISTINCT
        "Customer ID",
        Transaction_Year_Month AS activity_month

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL
),

cohort_data AS (

    SELECT
        f.cohort_month,
        a.activity_month,
        a."Customer ID",

        (
            CAST(SUBSTR(a.activity_month, 1, 4) AS INTEGER) * 12
            + CAST(SUBSTR(a.activity_month, 6, 2) AS INTEGER)
        )
        -
        (
            CAST(SUBSTR(f.cohort_month, 1, 4) AS INTEGER) * 12
            + CAST(SUBSTR(f.cohort_month, 6, 2) AS INTEGER)
        ) AS cohort_index

    FROM customer_first_purchase f

    JOIN customer_activity a
        ON f."Customer ID" = a."Customer ID"
)

SELECT
    cohort_month,
    cohort_index,
    COUNT(DISTINCT "Customer ID") AS active_customers

FROM cohort_data

GROUP BY
    cohort_month,
    cohort_index

ORDER BY
    cohort_month,
    cohort_index;
WITH customer_first_purchase AS (
    SELECT
        "Customer ID",
        MIN(Transaction_Year_Month) AS cohort_month
    FROM retail_transactions
    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL
    GROUP BY "Customer ID"
),
customer_activity AS (
    SELECT DISTINCT
        "Customer ID",
        Transaction_Year_Month AS activity_month
    FROM retail_transactions
    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL
),
cohort_data AS (
    SELECT
        f.cohort_month,
        a.activity_month,
        a."Customer ID",
        (
            CAST(SUBSTR(a.activity_month, 1, 4) AS INTEGER) * 12
            + CAST(SUBSTR(a.activity_month, 6, 2) AS INTEGER)
        ) -
        (
            CAST(SUBSTR(f.cohort_month, 1, 4) AS INTEGER) * 12
            + CAST(SUBSTR(f.cohort_month, 6, 2) AS INTEGER)
        ) AS cohort_index
    FROM customer_first_purchase f
    JOIN customer_activity a
        ON f."Customer ID" = a."Customer ID"
)
SELECT
    COUNT(*) AS cohort_rows,
    COUNT(DISTINCT cohort_month) AS total_cohorts,
    MIN(cohort_index) AS minimum_cohort_index,
    MAX(cohort_index) AS maximum_cohort_index
FROM (
    SELECT cohort_month, cohort_index
    FROM cohort_data
    GROUP BY cohort_month, cohort_index
);

-- 6. CUSTOMER COHORT RETENTION PERCENTAGE

WITH customer_first_purchase AS (

    SELECT
        "Customer ID",
        MIN(Transaction_Year_Month) AS cohort_month

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

customer_activity AS (

    SELECT DISTINCT
        "Customer ID",
        Transaction_Year_Month AS activity_month

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL
),

cohort_data AS (

    SELECT
        f.cohort_month,
        a.activity_month,
        a."Customer ID",

        (
            CAST(SUBSTR(a.activity_month, 1, 4) AS INTEGER) * 12
            + CAST(SUBSTR(a.activity_month, 6, 2) AS INTEGER)
        )
        -
        (
            CAST(SUBSTR(f.cohort_month, 1, 4) AS INTEGER) * 12
            + CAST(SUBSTR(f.cohort_month, 6, 2) AS INTEGER)
        ) AS cohort_index

    FROM customer_first_purchase f

    JOIN customer_activity a
        ON f."Customer ID" = a."Customer ID"
),

cohort_sizes AS (

    SELECT
        cohort_month,
        COUNT(DISTINCT "Customer ID") AS cohort_size

    FROM customer_first_purchase
    GROUP BY cohort_month
),

cohort_activity_counts AS (

    SELECT
        cohort_month,
        cohort_index,
        COUNT(DISTINCT "Customer ID") AS active_customers

    FROM cohort_data

    GROUP BY cohort_month, cohort_index
)

SELECT
    c.cohort_month,
    c.cohort_index,
    c.active_customers,
    s.cohort_size,

    ROUND(
        c.active_customers * 100.0 / s.cohort_size,
        2
    ) AS retention_percentage

FROM cohort_activity_counts c

JOIN cohort_sizes s
    ON c.cohort_month = s.cohort_month

ORDER BY
    c.cohort_month,
    c.cohort_index;

-- 7. COHORT RETENTION MATRIX - PIVOT FORMAT

WITH customer_first_purchase AS (

    SELECT
        "Customer ID",
        MIN(Transaction_Year_Month) AS cohort_month

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

customer_activity AS (

    SELECT DISTINCT
        "Customer ID",
        Transaction_Year_Month AS activity_month

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL
),

cohort_data AS (

    SELECT
        f.cohort_month,
        a."Customer ID",

        (
            CAST(SUBSTR(a.activity_month, 1, 4) AS INTEGER) * 12
            + CAST(SUBSTR(a.activity_month, 6, 2) AS INTEGER)
        )
        -
        (
            CAST(SUBSTR(f.cohort_month, 1, 4) AS INTEGER) * 12
            + CAST(SUBSTR(f.cohort_month, 6, 2) AS INTEGER)
        ) AS cohort_index

    FROM customer_first_purchase f

    JOIN customer_activity a
        ON f."Customer ID" = a."Customer ID"
),

cohort_sizes AS (

    SELECT
        cohort_month,
        COUNT(*) AS cohort_size

    FROM customer_first_purchase

    GROUP BY cohort_month
),

cohort_retention AS (

    SELECT
        cohort_month,
        cohort_index,
        COUNT(DISTINCT "Customer ID") AS active_customers

    FROM cohort_data

    GROUP BY cohort_month, cohort_index
)

SELECT
    r.cohort_month,

    MAX(CASE WHEN r.cohort_index = 0
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_0,

    MAX(CASE WHEN r.cohort_index = 1
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_1,

    MAX(CASE WHEN r.cohort_index = 2
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_2,

    MAX(CASE WHEN r.cohort_index = 3
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_3,

    MAX(CASE WHEN r.cohort_index = 4
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_4,

    MAX(CASE WHEN r.cohort_index = 5
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_5,

    MAX(CASE WHEN r.cohort_index = 6
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_6,

    MAX(CASE WHEN r.cohort_index = 7
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_7,

    MAX(CASE WHEN r.cohort_index = 8
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_8,

    MAX(CASE WHEN r.cohort_index = 9
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_9,

    MAX(CASE WHEN r.cohort_index = 10
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_10,

    MAX(CASE WHEN r.cohort_index = 11
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_11,

    MAX(CASE WHEN r.cohort_index = 12
        THEN ROUND(r.active_customers * 100.0 / s.cohort_size, 2)
    END) AS month_12

FROM cohort_retention r

JOIN cohort_sizes s
    ON r.cohort_month = s.cohort_month

GROUP BY r.cohort_month

ORDER BY r.cohort_month;

-- 8. CUSTOMER RETENTION SUMMARY

WITH customer_purchase_history AS (

    SELECT
        "Customer ID",
        MIN(Transaction_Year_Month) AS first_purchase_month,
        MAX(Transaction_Year_Month) AS last_purchase_month,
        COUNT(DISTINCT Transaction_Year_Month) AS active_purchase_months,
        COUNT(DISTINCT Invoice) AS total_invoices,
        SUM(Line_Amount) AS total_positive_sales

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
)

SELECT

    COUNT(*) AS total_customers,

    SUM(
        CASE
            WHEN active_purchase_months > 1 THEN 1
            ELSE 0
        END
    ) AS repeat_customers,

    SUM(
        CASE
            WHEN active_purchase_months = 1 THEN 1
            ELSE 0
        END
    ) AS single_month_customers,

    ROUND(
        SUM(
            CASE
                WHEN active_purchase_months > 1 THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS repeat_customer_percentage,

    ROUND(AVG(active_purchase_months), 2)
        AS average_active_purchase_months,

    ROUND(AVG(total_invoices), 2)
        AS average_invoices_per_customer,

    ROUND(SUM(total_positive_sales), 2)
        AS total_positive_sales

FROM customer_purchase_history;
