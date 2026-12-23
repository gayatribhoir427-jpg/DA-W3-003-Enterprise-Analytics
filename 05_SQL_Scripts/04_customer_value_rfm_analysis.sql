
-- ============================================================
-- DA-W3-003: CUSTOMER VALUE & RFM ANALYSIS
-- ============================================================

-- 1. CUSTOMER VALUE SEGMENTATION

WITH customer_sales AS (

    SELECT
        "Customer ID",

        SUM(Line_Amount) AS total_customer_sales

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID"
),

customer_quartiles AS (

    SELECT
        "Customer ID",
        total_customer_sales,

        NTILE(4) OVER (
            ORDER BY total_customer_sales
        ) AS value_quartile

    FROM customer_sales
)

SELECT

    CASE value_quartile
        WHEN 1 THEN 'Low Value'
        WHEN 2 THEN 'Medium Value'
        WHEN 3 THEN 'High Value'
        WHEN 4 THEN 'Very High Value'
    END AS customer_value_segment,

    COUNT(*) AS customer_count,

    ROUND(SUM(total_customer_sales), 2) AS total_positive_sales,

    ROUND(
        SUM(total_customer_sales) * 100.0 /
        (SELECT SUM(total_customer_sales) FROM customer_sales),
        2
    ) AS sales_contribution_percentage

FROM customer_quartiles

GROUP BY value_quartile

ORDER BY value_quartile;

-- 2. CUSTOMER VALUE SEGMENT STATISTICS

WITH customer_sales AS (

    SELECT
        "Customer ID",
        SUM(Line_Amount) AS total_customer_sales

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID"
),

customer_quartiles AS (

    SELECT
        "Customer ID",
        total_customer_sales,

        NTILE(4) OVER (
            ORDER BY total_customer_sales
        ) AS value_quartile

    FROM customer_sales
)

SELECT

    CASE value_quartile
        WHEN 1 THEN 'Low Value'
        WHEN 2 THEN 'Medium Value'
        WHEN 3 THEN 'High Value'
        WHEN 4 THEN 'Very High Value'
    END AS customer_value_segment,

    COUNT(*) AS customer_count,

    ROUND(MIN(total_customer_sales), 2) AS minimum_customer_sales,

    ROUND(MAX(total_customer_sales), 2) AS maximum_customer_sales,

    ROUND(AVG(total_customer_sales), 2) AS average_customer_sales

FROM customer_quartiles

GROUP BY value_quartile

ORDER BY value_quartile;

-- 3. CUSTOMER VALUE SEGMENT DISTRIBUTION

WITH customer_sales AS (

    SELECT
        "Customer ID",
        SUM(Line_Amount) AS total_customer_sales

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL

    GROUP BY "Customer ID"
),

customer_quartiles AS (

    SELECT
        NTILE(4) OVER (
            ORDER BY total_customer_sales
        ) AS value_quartile

    FROM customer_sales
)

SELECT

    CASE value_quartile
        WHEN 1 THEN 'Low Value'
        WHEN 2 THEN 'Medium Value'
        WHEN 3 THEN 'High Value'
        WHEN 4 THEN 'Very High Value'
    END AS customer_value_segment,

    COUNT(*) AS customer_count,

    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (),
        2
    ) AS customer_percentage

FROM customer_quartiles

GROUP BY value_quartile

ORDER BY value_quartile;

-- 4. CUSTOMER RFM METRICS

WITH customer_rfm AS (

    SELECT

        "Customer ID",

        CAST(
            JULIANDAY('2011-12-10') -
            JULIANDAY(MAX(Transaction_Date))
            AS INTEGER
        ) AS recency_days,

        COUNT(DISTINCT Invoice) AS frequency,

        ROUND(SUM(Line_Amount), 2) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
)

SELECT *

FROM customer_rfm

ORDER BY monetary_value DESC

LIMIT 20;

-- 5. CUSTOMER RFM SCORING

WITH customer_rfm AS (

    SELECT
        "Customer ID",

        CAST(
            JULIANDAY('2011-12-10') -
            JULIANDAY(MAX(Transaction_Date))
            AS INTEGER
        ) AS recency_days,

        COUNT(DISTINCT Invoice) AS frequency,

        SUM(Line_Amount) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

rfm_scores AS (

    SELECT
        "Customer ID",
        recency_days,
        frequency,
        ROUND(monetary_value, 2) AS monetary_value,

        NTILE(5) OVER (
            ORDER BY recency_days DESC
        ) AS recency_score,

        NTILE(5) OVER (
            ORDER BY frequency ASC
        ) AS frequency_score,

        NTILE(5) OVER (
            ORDER BY monetary_value ASC
        ) AS monetary_score

    FROM customer_rfm
)

SELECT
    *,
    recency_score || frequency_score || monetary_score AS rfm_score

FROM rfm_scores

ORDER BY monetary_value DESC

LIMIT 20;

-- INVESTIGATE MISSING RFM SCORES

WITH customer_rfm AS (

    SELECT
        "Customer ID",
        COUNT(DISTINCT Invoice) AS frequency,
        SUM(Line_Amount) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

rfm_scores AS (

    SELECT
        "Customer ID",
        frequency,
        monetary_value,

        NTILE(5) OVER (
            ORDER BY monetary_value ASC
        ) AS monetary_score

    FROM customer_rfm
)

SELECT *

FROM rfm_scores

WHERE
    monetary_score IS NULL
    OR monetary_value IS NULL

ORDER BY "Customer ID";
SELECT
    "Customer ID",
    frequency,
    ROUND(monetary_value, 2) AS monetary_value,
    monetary_score
FROM (
    SELECT
        "Customer ID",
        COUNT(DISTINCT Invoice) AS frequency,
        SUM(Line_Amount) AS monetary_value,
        NTILE(5) OVER (
            ORDER BY SUM(Line_Amount) ASC
        ) AS monetary_score
    FROM retail_transactions
    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL
    GROUP BY "Customer ID"
)
WHERE "Customer ID" = 13798;

-- 6. RFM CUSTOMER SEGMENT CLASSIFICATION

WITH customer_rfm AS (

    SELECT
        "Customer ID",

        CAST(
            JULIANDAY('2011-12-10') -
            JULIANDAY(MAX(Transaction_Date))
            AS INTEGER
        ) AS recency_days,

        COUNT(DISTINCT Invoice) AS frequency,
        SUM(Line_Amount) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

rfm_scores AS (

    SELECT
        *,
        NTILE(5) OVER (
            ORDER BY recency_days DESC
        ) AS recency_score,

        NTILE(5) OVER (
            ORDER BY frequency ASC
        ) AS frequency_score,

        NTILE(5) OVER (
            ORDER BY monetary_value ASC
        ) AS monetary_score

    FROM customer_rfm
),

rfm_classification AS (

    SELECT
        *,

        CASE
            WHEN recency_score >= 4
                 AND frequency_score >= 4
                 AND monetary_score >= 4
                THEN 'Champions'

            WHEN recency_score >= 3
                 AND frequency_score >= 4
                THEN 'Loyal Customers'

            WHEN recency_score >= 4
                 AND frequency_score BETWEEN 2 AND 3
                THEN 'Potential Loyalists'

            WHEN recency_score = 5
                 AND frequency_score = 1
                THEN 'Recent Customers'

            WHEN recency_score BETWEEN 2 AND 3
                 AND frequency_score >= 2
                THEN 'At Risk'

            WHEN recency_score = 1
                 AND frequency_score >= 3
                THEN 'Cannot Lose Them'

            WHEN recency_score <= 2
                 AND frequency_score <= 2
                THEN 'Hibernating'

            ELSE 'Others'
        END AS customer_segment

    FROM rfm_scores
)

SELECT
    customer_segment,
    COUNT(*) AS customer_count,
    ROUND(SUM(monetary_value), 2) AS total_positive_sales,
    ROUND(
        SUM(monetary_value) * 100.0 /
        (SELECT SUM(monetary_value) FROM customer_rfm),
        2
    ) AS sales_contribution_percentage

FROM rfm_classification

GROUP BY customer_segment

ORDER BY total_positive_sales DESC;

-- INVESTIGATE RFM CUSTOMER COUNT DIFFERENCE

SELECT

    COUNT(DISTINCT CASE
        WHEN "Customer ID" IS NOT NULL
         AND Invoice IS NOT NULL
         AND Transaction_Value_Status = 'Standard_Positive_Value'
        THEN "Customer ID"
    END) AS customers_without_date_filter,

    COUNT(DISTINCT CASE
        WHEN "Customer ID" IS NOT NULL
         AND Invoice IS NOT NULL
         AND Transaction_Value_Status = 'Standard_Positive_Value'
         AND Transaction_Date IS NOT NULL
        THEN "Customer ID"
    END) AS customers_with_date_filter,

    COUNT(DISTINCT CASE
        WHEN "Customer ID" IS NOT NULL
         AND Invoice IS NOT NULL
         AND Transaction_Value_Status = 'Standard_Positive_Value'
         AND Transaction_Date IS NULL
        THEN "Customer ID"
    END) AS customers_with_null_dates,

    ROUND(
        SUM(CASE
            WHEN "Customer ID" IS NOT NULL
             AND Invoice IS NOT NULL
             AND Transaction_Value_Status = 'Standard_Positive_Value'
             AND Transaction_Date IS NULL
            THEN Line_Amount
            ELSE 0
        END), 2
    ) AS sales_with_null_dates

FROM retail_transactions;

-- VERIFY RFM CUSTOMER POPULATION

WITH customer_rfm AS (

    SELECT
        "Customer ID",

        CAST(
            JULIANDAY('2011-12-10') -
            JULIANDAY(MAX(Transaction_Date))
            AS INTEGER
        ) AS recency_days,

        COUNT(DISTINCT Invoice) AS frequency,
        SUM(Line_Amount) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

rfm_scores AS (

    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary_value ASC) AS monetary_score

    FROM customer_rfm
)

SELECT
    COUNT(*) AS total_rfm_customers,
    ROUND(SUM(monetary_value), 2) AS total_rfm_sales,
    MIN(recency_score) AS minimum_recency_score,
    MAX(recency_score) AS maximum_recency_score,
    MIN(frequency_score) AS minimum_frequency_score,
    MAX(frequency_score) AS maximum_frequency_score,
    MIN(monetary_score) AS minimum_monetary_score,
    MAX(monetary_score) AS maximum_monetary_score

FROM rfm_scores;

-- CHECK RFM SEGMENT ASSIGNMENT

WITH customer_rfm AS (

    SELECT
        "Customer ID",

        CAST(
            JULIANDAY('2011-12-10') -
            JULIANDAY(MAX(Transaction_Date))
            AS INTEGER
        ) AS recency_days,

        COUNT(DISTINCT Invoice) AS frequency,
        SUM(Line_Amount) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

rfm_scores AS (

    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary_value ASC) AS monetary_score

    FROM customer_rfm
),

rfm_classification AS (

    SELECT
        *,

        CASE
            WHEN recency_score >= 4
                 AND frequency_score >= 4
                 AND monetary_score >= 4
                THEN 'Champions'

            WHEN recency_score >= 3
                 AND frequency_score >= 4
                THEN 'Loyal Customers'

            WHEN recency_score >= 4
                 AND frequency_score BETWEEN 2 AND 3
                THEN 'Potential Loyalists'

            WHEN recency_score = 5
                 AND frequency_score = 1
                THEN 'Recent Customers'

            WHEN recency_score BETWEEN 2 AND 3
                 AND frequency_score >= 2
                THEN 'At Risk'

            WHEN recency_score = 1
                 AND frequency_score >= 3
                THEN 'Cannot Lose Them'

            WHEN recency_score <= 2
                 AND frequency_score <= 2
                THEN 'Hibernating'

            ELSE 'Others'
        END AS customer_segment

    FROM rfm_scores
)

SELECT
    customer_segment,
    COUNT(*) AS customer_count

FROM rfm_classification

GROUP BY customer_segment

ORDER BY customer_count DESC;

-- FINAL RFM SEGMENT REVENUE CONTRIBUTION

WITH customer_rfm AS (

    SELECT
        "Customer ID",

        CAST(
            JULIANDAY('2011-12-10') -
            JULIANDAY(MAX(Transaction_Date))
            AS INTEGER
        ) AS recency_days,

        COUNT(DISTINCT Invoice) AS frequency,
        SUM(Line_Amount) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

rfm_scores AS (

    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary_value ASC) AS monetary_score

    FROM customer_rfm
),

rfm_classification AS (

    SELECT
        *,

        CASE
            WHEN recency_score >= 4
                 AND frequency_score >= 4
                 AND monetary_score >= 4
                THEN 'Champions'
            WHEN recency_score >= 3
                 AND frequency_score >= 4
                THEN 'Loyal Customers'
            WHEN recency_score >= 4
                 AND frequency_score BETWEEN 2 AND 3
                THEN 'Potential Loyalists'
            WHEN recency_score = 5
                 AND frequency_score = 1
                THEN 'Recent Customers'
            WHEN recency_score BETWEEN 2 AND 3
                 AND frequency_score >= 2
                THEN 'At Risk'
            WHEN recency_score = 1
                 AND frequency_score >= 3
                THEN 'Cannot Lose Them'
            WHEN recency_score <= 2
                 AND frequency_score <= 2
                THEN 'Hibernating'
            ELSE 'Others'
        END AS customer_segment

    FROM rfm_scores
)

SELECT
    customer_segment,
    COUNT(*) AS customer_count,
    ROUND(SUM(monetary_value), 2) AS total_positive_sales,

    ROUND(
        SUM(monetary_value) * 100.0 /
        (SELECT SUM(monetary_value) FROM customer_rfm),
        2
    ) AS sales_contribution_percentage

FROM rfm_classification

GROUP BY customer_segment

ORDER BY total_positive_sales DESC;

-- 7. RFM CUSTOMER SEGMENT PERCENTAGE

WITH customer_rfm AS (

    SELECT
        "Customer ID",

        CAST(
            JULIANDAY('2011-12-10') -
            JULIANDAY(MAX(Transaction_Date))
            AS INTEGER
        ) AS recency_days,

        COUNT(DISTINCT Invoice) AS frequency,
        SUM(Line_Amount) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

rfm_scores AS (

    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary_value ASC) AS monetary_score

    FROM customer_rfm
),

rfm_classification AS (

    SELECT
        *,

        CASE
            WHEN recency_score >= 4
                 AND frequency_score >= 4
                 AND monetary_score >= 4
                THEN 'Champions'
            WHEN recency_score >= 3
                 AND frequency_score >= 4
                THEN 'Loyal Customers'
            WHEN recency_score >= 4
                 AND frequency_score BETWEEN 2 AND 3
                THEN 'Potential Loyalists'
            WHEN recency_score = 5
                 AND frequency_score = 1
                THEN 'Recent Customers'
            WHEN recency_score BETWEEN 2 AND 3
                 AND frequency_score >= 2
                THEN 'At Risk'
            WHEN recency_score = 1
                 AND frequency_score >= 3
                THEN 'Cannot Lose Them'
            WHEN recency_score <= 2
                 AND frequency_score <= 2
                THEN 'Hibernating'
            ELSE 'Others'
        END AS customer_segment

    FROM rfm_scores
)

SELECT
    customer_segment,
    COUNT(*) AS customer_count,

    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM customer_rfm),
        2
    ) AS customer_percentage

FROM rfm_classification

GROUP BY customer_segment

ORDER BY customer_count DESC;

-- 8. RFM SCORE DISTRIBUTION

WITH customer_rfm AS (

    SELECT
        "Customer ID",

        CAST(
            JULIANDAY('2011-12-10') -
            JULIANDAY(MAX(Transaction_Date))
            AS INTEGER
        ) AS recency_days,

        COUNT(DISTINCT Invoice) AS frequency,
        SUM(Line_Amount) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

rfm_scores AS (

    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary_value ASC) AS monetary_score

    FROM customer_rfm
)

SELECT
    recency_score,
    frequency_score,
    monetary_score,

    recency_score || frequency_score || monetary_score AS rfm_score,

    COUNT(*) AS customer_count

FROM rfm_scores

GROUP BY
    recency_score,
    frequency_score,
    monetary_score

ORDER BY
    customer_count DESC,
    rfm_score DESC;

-- VERIFY COMPLETE RFM SCORE DISTRIBUTION

WITH customer_rfm AS (

    SELECT
        "Customer ID",

        CAST(
            JULIANDAY('2011-12-10') -
            JULIANDAY(MAX(Transaction_Date))
            AS INTEGER
        ) AS recency_days,

        COUNT(DISTINCT Invoice) AS frequency,
        SUM(Line_Amount) AS monetary_value

    FROM retail_transactions

    WHERE
        Transaction_Value_Status = 'Standard_Positive_Value'
        AND "Customer ID" IS NOT NULL
        AND Invoice IS NOT NULL
        AND Transaction_Date IS NOT NULL

    GROUP BY "Customer ID"
),

rfm_scores AS (

    SELECT
        NTILE(5) OVER (ORDER BY recency_days DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary_value ASC) AS monetary_score

    FROM customer_rfm
),

rfm_distribution AS (

    SELECT
        recency_score,
        frequency_score,
        monetary_score,
        COUNT(*) AS customer_count

    FROM rfm_scores

    GROUP BY
        recency_score,
        frequency_score,
        monetary_score
)

SELECT
    SUM(customer_count) AS total_customers,
    COUNT(*) AS total_score_combinations,
    MIN(customer_count) AS minimum_customers_per_combination,
    MAX(customer_count) AS maximum_customers_per_combination

FROM rfm_distribution;
