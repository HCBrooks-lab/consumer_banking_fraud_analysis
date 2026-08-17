-- 1. Fraud patterns by transaction hour
SELECT
    transaction_hour AS hour,
    COUNT(*) AS tx_count,
    SUM(is_fraud) AS fraud_count,
    ROUND(
        100.0 * SUM(is_fraud) / COUNT(*),
        4
    ) AS fraud_rate_pct,
    ROUND(
        SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END),
        2
    ) AS fraud_value
FROM transactions
GROUP BY transaction_hour
ORDER BY fraud_rate_pct DESC, fraud_value DESC;


-- 2. Weekday versus weekend fraud activity
SELECT
    CASE
        WHEN is_weekend = 1 THEN 'Weekend'
        ELSE 'Weekday'
    END AS day_group,
    COUNT(*) AS tx_count,
    SUM(is_fraud) AS fraud_count,
    ROUND(
        100.0 * SUM(is_fraud) / COUNT(*),
        4
    ) AS fraud_rate_pct,
    ROUND(
        SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END),
        2
    ) AS fraud_value,
    ROUND(
        AVG(CASE WHEN is_fraud = 1 THEN amount END),
        2
    ) AS avg_fraud_amount
FROM transactions
GROUP BY is_weekend
ORDER BY fraud_rate_pct DESC;


-- 3. Top merchant categories by fraudulent value
SELECT
    merchant_category,
    COUNT(*) AS tx_count,
    SUM(is_fraud) AS fraud_count,
    ROUND(
        100.0 * SUM(is_fraud) / COUNT(*),
        4
    ) AS fraud_rate_pct,
    ROUND(
        SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END),
        2
    ) AS fraud_value,
    ROUND(
        AVG(CASE WHEN is_fraud = 1 THEN amount END),
        2
    ) AS avg_fraud_amount
FROM transactions
GROUP BY merchant_category
HAVING SUM(is_fraud) > 0
ORDER BY fraud_value DESC
LIMIT 10;