-- 1. Confirms row count and transaction ID uniqueness
SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT transaction_id) AS unique_transactions,
    COUNT(*) - COUNT(DISTINCT transaction_id) AS duplicate_transactions
FROM transactions;


-- 2. Checks required fields for missing values
SELECT
    SUM(CASE WHEN transaction_id IS NULL THEN 1 ELSE 0 END)
        AS missing_transaction_ids,
    SUM(CASE WHEN timestamp IS NULL THEN 1 ELSE 0 END)
        AS missing_timestamps,
    SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END)
        AS missing_customer_ids,
    SUM(CASE WHEN merchant_id IS NULL THEN 1 ELSE 0 END)
        AS missing_merchant_ids,
    SUM(CASE WHEN amount IS NULL THEN 1 ELSE 0 END)
        AS missing_amounts,
    SUM(CASE WHEN is_fraud IS NULL THEN 1 ELSE 0 END)
        AS missing_fraud_labels
FROM transactions;


-- 3. Validates fraud-type consistency
SELECT
    SUM(
        CASE
            WHEN is_fraud = 1 AND fraud_type IS NULL THEN 1
            ELSE 0
        END
    ) AS fraud_missing_type,
    SUM(
        CASE
            WHEN is_fraud = 0 AND fraud_type IS NOT NULL THEN 1
            ELSE 0
        END
    ) AS legitimate_with_fraud_type
FROM transactions;


-- 4. Confirms dataset coverage and numeric ranges
SELECT
    MIN(timestamp) AS earliest_timestamp,
    MAX(timestamp) AS latest_timestamp,
    MIN(amount) AS minimum_amount,
    MAX(amount) AS maximum_amount,
    COUNT(DISTINCT customer_id) AS unique_customers,
    COUNT(DISTINCT card_id) AS unique_cards,
    COUNT(DISTINCT device_id) AS unique_devices,
    COUNT(DISTINCT merchant_id) AS unique_merchants
FROM transactions;