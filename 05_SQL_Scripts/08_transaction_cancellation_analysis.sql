
-- ============================================================
-- STEP 8: TRANSACTION & CANCELLATION BEHAVIOUR ANALYSIS
-- Project: DA-W3-003 Enterprise Analytics
-- Database: enterprise_analytics.db
-- Table: retail_transactions
-- ============================================================


-- 23.1 OVERALL TRANSACTION BEHAVIOUR SUMMARY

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
    END) AS bad_debt_records,

    ROUND(SUM(CASE
        WHEN Transaction_Value_Status = 'Standard_Positive_Value'
        THEN Line_Amount ELSE 0
    END), 2) AS positive_sales,

    ROUND(SUM(CASE
        WHEN Transaction_Value_Status = 'Cancellation_Indicator_Negative_Value'
        THEN Line_Amount ELSE 0
    END), 2) AS cancellation_value,

    ROUND(SUM(CASE
        WHEN Transaction_Value_Status = 'Bad_Debt_Adjustment_Negative_Value'
        THEN Line_Amount ELSE 0
    END), 2) AS bad_debt_value,

    ROUND(SUM(Line_Amount), 2) AS net_transaction_value

FROM retail_transactions;


-- 23.2 TRANSACTION STATUS DISTRIBUTION

SELECT
    Transaction_Value_Status,

    COUNT(*) AS transaction_records,

    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM retail_transactions),
        2
    ) AS record_percentage,

    ROUND(SUM(Line_Amount), 2) AS total_transaction_value

FROM retail_transactions

GROUP BY Transaction_Value_Status

ORDER BY transaction_records DESC;


-- 23.3 MONTHLY CANCELLATION INDICATOR TREND

WITH monthly_summary AS (

    SELECT
        Transaction_Year_Month AS transaction_month,

        COUNT(*) AS total_transaction_records,

        SUM(CASE
            WHEN Transaction_Value_Status =
                 'Cancellation_Indicator_Negative_Value'
            THEN 1 ELSE 0
        END) AS cancellation_records,

        SUM(CASE
            WHEN Transaction_Value_Status =
                 'Cancellation_Indicator_Negative_Value'
            THEN ABS(Line_Amount) ELSE 0
        END) AS cancellation_indicator_value,

        SUM(CASE
            WHEN Transaction_Value_Status =
                 'Standard_Positive_Value'
            THEN Line_Amount ELSE 0
        END) AS positive_sales

    FROM retail_transactions

    WHERE Transaction_Year_Month IS NOT NULL

    GROUP BY Transaction_Year_Month
)

SELECT
    transaction_month,
    total_transaction_records,
    cancellation_records,

    ROUND(cancellation_indicator_value, 2)
        AS cancellation_indicator_value,

    ROUND(positive_sales, 2) AS positive_sales,

    ROUND(
        cancellation_indicator_value * 100.0 /
        NULLIF(positive_sales, 0),
        2
    ) AS cancellation_ratio

FROM monthly_summary

ORDER BY transaction_month;


-- 23.4 COUNTRY-WISE CANCELLATION INDICATOR ANALYSIS

WITH country_summary AS (

    SELECT
        Country,

        COUNT(*) AS total_transaction_records,

        SUM(CASE
            WHEN Transaction_Value_Status =
                 'Cancellation_Indicator_Negative_Value'
            THEN 1 ELSE 0
        END) AS cancellation_records,

        SUM(CASE
            WHEN Transaction_Value_Status =
                 'Cancellation_Indicator_Negative_Value'
            THEN ABS(Line_Amount) ELSE 0
        END) AS cancellation_indicator_value,

        SUM(CASE
            WHEN Transaction_Value_Status =
                 'Standard_Positive_Value'
            THEN Line_Amount ELSE 0
        END) AS positive_sales

    FROM retail_transactions

    GROUP BY Country
)

SELECT
    Country,
    total_transaction_records,
    cancellation_records,

    ROUND(cancellation_indicator_value, 2)
        AS cancellation_indicator_value,

    ROUND(positive_sales, 2) AS positive_sales,

    ROUND(
        cancellation_indicator_value * 100.0 /
        NULLIF(positive_sales, 0),
        2
    ) AS cancellation_ratio

FROM country_summary

ORDER BY cancellation_ratio DESC;


-- 23.5 YEAR-WISE TRANSACTION BEHAVIOUR ANALYSIS

SELECT
    Transaction_Year,

    COUNT(*) AS total_transaction_records,

    SUM(CASE
        WHEN Transaction_Value_Status =
             'Standard_Positive_Value'
        THEN 1 ELSE 0
    END) AS positive_records,

    SUM(CASE
        WHEN Transaction_Value_Status =
             'Cancellation_Indicator_Negative_Value'
        THEN 1 ELSE 0
    END) AS cancellation_records,

    ROUND(SUM(CASE
        WHEN Transaction_Value_Status =
             'Standard_Positive_Value'
        THEN Line_Amount ELSE 0
    END), 2) AS positive_sales,

    ROUND(ABS(SUM(CASE
        WHEN Transaction_Value_Status =
             'Cancellation_Indicator_Negative_Value'
        THEN Line_Amount ELSE 0
    END)), 2) AS cancellation_indicator_value

FROM retail_transactions

WHERE Transaction_Year IS NOT NULL

GROUP BY Transaction_Year

ORDER BY Transaction_Year;


-- 23.6 OVERALL CANCELLATION INDICATOR RATIO

WITH overall_summary AS (

    SELECT

        SUM(CASE
            WHEN Transaction_Value_Status =
                 'Cancellation_Indicator_Negative_Value'
            THEN ABS(Line_Amount) ELSE 0
        END) AS total_cancellation_indicator_value,

        SUM(CASE
            WHEN Transaction_Value_Status =
                 'Standard_Positive_Value'
            THEN Line_Amount ELSE 0
        END) AS total_positive_sales

    FROM retail_transactions
)

SELECT
    ROUND(total_cancellation_indicator_value, 2)
        AS total_cancellation_indicator_value,

    ROUND(total_positive_sales, 2)
        AS total_positive_sales,

    ROUND(
        total_cancellation_indicator_value * 100.0 /
        NULLIF(total_positive_sales, 0),
        2
    ) AS overall_cancellation_ratio

FROM overall_summary;
-- 23.7 MONTHLY TRANSACTION STATUS DISTRIBUTION

SELECT
    Transaction_Year_Month AS transaction_month,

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

FROM retail_transactions

WHERE Transaction_Year_Month IS NOT NULL

GROUP BY Transaction_Year_Month

ORDER BY transaction_month;
-- 23.8 WEEKDAY TRANSACTION BEHAVIOUR ANALYSIS

SELECT
    Transaction_Weekday,

    COUNT(*) AS total_transaction_records,

    SUM(CASE
        WHEN Transaction_Value_Status = 'Standard_Positive_Value'
        THEN 1 ELSE 0
    END) AS positive_records,

    SUM(CASE
        WHEN Transaction_Value_Status =
             'Cancellation_Indicator_Negative_Value'
        THEN 1 ELSE 0
    END) AS cancellation_records,

    ROUND(SUM(CASE
        WHEN Transaction_Value_Status = 'Standard_Positive_Value'
        THEN Line_Amount ELSE 0
    END), 2) AS positive_sales,

    ROUND(ABS(SUM(CASE
        WHEN Transaction_Value_Status =
             'Cancellation_Indicator_Negative_Value'
        THEN Line_Amount ELSE 0
    END)), 2) AS cancellation_indicator_value

FROM retail_transactions

WHERE Transaction_Weekday IS NOT NULL

GROUP BY Transaction_Weekday

ORDER BY Transaction_Weekday;