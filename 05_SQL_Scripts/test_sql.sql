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
    WHERE Transaction_Value_Status = 'Standard_Positive_Value'
      AND Country IS NOT NULL
    GROUP BY Country
) p

LEFT JOIN
(
    SELECT
        Country,
        ABS(SUM(Line_Amount)) AS cancellation_value
    FROM retail_transactions
    WHERE Transaction_Value_Status =
          'Cancellation_Indicator_Negative_Value'
      AND Country IS NOT NULL
    GROUP BY Country
) c

ON p.Country = c.Country

ORDER BY cancellation_ratio DESC;