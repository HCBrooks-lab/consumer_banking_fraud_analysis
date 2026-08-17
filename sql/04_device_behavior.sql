-- 1. Fraud risk by customer-device reuse
WITH device_frequency AS (
    SELECT
        customer_id,
        device_id,
        COUNT(*) AS device_tx_count
    FROM transactions
    GROUP BY customer_id, device_id
),
device_groups AS (
    SELECT
        t.is_fraud,
        t.amount,
        CASE
            WHEN d.device_tx_count = 1
                THEN 'Single-use'
            WHEN d.device_tx_count BETWEEN 2 AND 5
                THEN 'Low-use (2-5)'
            ELSE 'Established (6+)'
        END AS device_group,
        CASE
            WHEN d.device_tx_count = 1 THEN 1
            WHEN d.device_tx_count BETWEEN 2 AND 5 THEN 2
            ELSE 3
        END AS sort_order
    FROM transactions AS t
    INNER JOIN device_frequency AS d
        ON t.customer_id = d.customer_id
       AND t.device_id = d.device_id
)
SELECT
    device_group,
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
FROM device_groups
GROUP BY device_group, sort_order
ORDER BY sort_order;


-- 2. Fraud risk by customer-IP reuse
WITH ip_frequency AS (
    SELECT
        customer_id,
        ip_address,
        COUNT(*) AS ip_tx_count
    FROM transactions
    GROUP BY customer_id, ip_address
),
ip_groups AS (
    SELECT
        t.is_fraud,
        t.amount,
        CASE
            WHEN i.ip_tx_count = 1
                THEN 'Single-use'
            WHEN i.ip_tx_count BETWEEN 2 AND 5
                THEN 'Low-use (2-5)'
            ELSE 'Established (6+)'
        END AS ip_group,
        CASE
            WHEN i.ip_tx_count = 1 THEN 1
            WHEN i.ip_tx_count BETWEEN 2 AND 5 THEN 2
            ELSE 3
        END AS sort_order
    FROM transactions AS t
    INNER JOIN ip_frequency AS i
        ON t.customer_id = i.customer_id
       AND t.ip_address = i.ip_address
)
SELECT
    ip_group,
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
FROM ip_groups
GROUP BY ip_group, sort_order
ORDER BY sort_order;


-- 3. Fraud risk by number of devices used per customer
WITH customer_summary AS (
    SELECT
        customer_id,
        COUNT(DISTINCT device_id) AS device_count,
        COUNT(*) AS tx_count,
        SUM(is_fraud) AS fraud_count,
        SUM(
            CASE WHEN is_fraud = 1 THEN amount ELSE 0 END
        ) AS fraud_value
    FROM transactions
    GROUP BY customer_id
),
customer_groups AS (
    SELECT
        *,
        CASE
            WHEN device_count = 1 THEN '1 device'
            WHEN device_count BETWEEN 2 AND 3 THEN '2-3 devices'
            WHEN device_count BETWEEN 4 AND 5 THEN '4-5 devices'
            ELSE '6+ devices'
        END AS device_count_group,
        CASE
            WHEN device_count = 1 THEN 1
            WHEN device_count BETWEEN 2 AND 3 THEN 2
            WHEN device_count BETWEEN 4 AND 5 THEN 3
            ELSE 4
        END AS sort_order
    FROM customer_summary
)
SELECT
    device_count_group,
    COUNT(*) AS customer_count,
    SUM(tx_count) AS tx_count,
    SUM(fraud_count) AS fraud_count,
    ROUND(
        100.0 * SUM(fraud_count) / SUM(tx_count),
        4
    ) AS fraud_rate_pct,
    ROUND(SUM(fraud_value), 2) AS fraud_value
FROM customer_groups
GROUP BY device_count_group, sort_order
ORDER BY sort_order;