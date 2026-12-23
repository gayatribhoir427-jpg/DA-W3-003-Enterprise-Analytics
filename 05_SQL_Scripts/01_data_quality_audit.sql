
-- ============================================================
-- DA-W3-003: SQL DATA QUALITY AUDIT
-- Table: retail_transactions
-- ============================================================

-- 1. TOTAL RECORDS
SELECT
    COUNT(*) AS total_records
FROM retail_transactions;


-- 2. MISSING VALUE CHECK
SELECT
    SUM(CASE WHEN Invoice IS NULL OR TRIM(Invoice) = '' THEN 1 ELSE 0 END)
        AS missing_invoice,

    SUM(CASE WHEN Description IS NULL OR TRIM(Description) = '' THEN 1 ELSE 0 END)
        AS missing_description,

    SUM(CASE WHEN "Customer ID" IS NULL THEN 1 ELSE 0 END)
        AS missing_customer_id,

    SUM(CASE WHEN Country IS NULL OR TRIM(Country) = '' THEN 1 ELSE 0 END)
        AS missing_country
FROM retail_transactions;


-- 3. UNIQUE BUSINESS ENTITIES
SELECT
    COUNT(DISTINCT Invoice) AS unique_invoices,
    COUNT(DISTINCT "Customer ID") AS unique_customers,
    COUNT(DISTINCT Product_Code) AS unique_products,
    COUNT(DISTINCT Country) AS unique_countries
FROM retail_transactions;


-- 4. TRANSACTION VALUE STATUS DISTRIBUTION
SELECT
    Transaction_Value_Status,
    COUNT(*) AS record_count,
    ROUND(SUM(Line_Amount), 2) AS total_line_amount
FROM retail_transactions
GROUP BY Transaction_Value_Status
ORDER BY record_count DESC;


-- 5. TRANSACTION DATE RANGE
SELECT
    MIN(Transaction_Date) AS earliest_transaction_date,
    MAX(Transaction_Date) AS latest_transaction_date
FROM retail_transactions;



-- 6. EXACT DUPLICATE ROW CHECK

SELECT
    COALESCE(SUM(duplicate_count - 1), 0)
        AS exact_duplicate_rows
FROM (
    SELECT
        COUNT(*) AS duplicate_count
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
);
