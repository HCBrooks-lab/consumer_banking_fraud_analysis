-- Evaluate review rules without assuming flagged transactions
-- would automatically be blocked.

WITH device_frequency AS (
    SELECT
        customer_id,
        device_id,
        COUNT(*) AS device_tx_count
    FROM transactions
    GROUP BY customer_id, device_id
),
customer_device_counts AS (
    SELECT
        customer_id,
        COUNT(DISTINCT device_id) AS customer_device_count
    FROM transactions
    GROUP BY customer_id
),
features AS (
    SELECT
        t.transaction_id,
        t.transaction_type,
        t.is_fraud,
        t.amount,
        d.device_tx_count,
        c.customer_device_count
    FROM transactions AS t
    INNER JOIN device_frequency AS d
        ON t.customer_id = d.customer_id
       AND t.device_id = d.device_id
    INNER JOIN customer_device_counts AS c
        ON t.customer_id = c.customer_id
),
rule_results AS (
    SELECT
        '1. Transfer only' AS rule_name,
        is_fraud,
        amount,
        CASE
            WHEN transaction_type = 'transfer' THEN 1
            ELSE 0
        END AS flagged
    FROM features

    UNION ALL

    SELECT
        '2. Single-use device',
        is_fraud,
        amount,
        CASE
            WHEN device_tx_count = 1 THEN 1
            ELSE 0
        END
    FROM features

    UNION ALL

    SELECT
        '3. Customer with 4+ devices',
        is_fraud,
        amount,
        CASE
            WHEN customer_device_count >= 4 THEN 1
            ELSE 0
        END
    FROM features

    UNION ALL

    SELECT
        '4. Strict combined rule',
        is_fraud,
        amount,
        CASE
            WHEN transaction_type = 'transfer'
              OR (
                    device_tx_count = 1
                AND customer_device_count >= 4
              )
            THEN 1
            ELSE 0
        END
    FROM features

    UNION ALL

    SELECT
        '5. Broad combined rule',
        is_fraud,
        amount,
        CASE
            WHEN transaction_type = 'transfer'
              OR device_tx_count = 1
              OR customer_device_count >= 4
            THEN 1
            ELSE 0
        END
    FROM features
),
totals AS (
    SELECT
        SUM(is_fraud) AS total_fraud,
        SUM(CASE WHEN is_fraud = 0 THEN 1 ELSE 0 END)
            AS total_legitimate,
        SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END)
            AS total_fraud_value
    FROM transactions
),
rule_metrics AS (
    SELECT
        rule_name,
        SUM(flagged) AS flagged,
        SUM(
            CASE
                WHEN flagged = 1 AND is_fraud = 1 THEN 1
                ELSE 0
            END
        ) AS true_positives,
        SUM(
            CASE
                WHEN flagged = 1 AND is_fraud = 0 THEN 1
                ELSE 0
            END
        ) AS false_positives,
        SUM(
            CASE
                WHEN flagged = 0 AND is_fraud = 1 THEN 1
                ELSE 0
            END
        ) AS missed_fraud,
        SUM(
            CASE
                WHEN flagged = 1 AND is_fraud = 1
                    THEN amount
                ELSE 0
            END
        ) AS captured_fraud_value
    FROM rule_results
    GROUP BY rule_name
)
SELECT
    rule_name,
    flagged,
    true_positives,
    false_positives,
    missed_fraud,
    ROUND(
        100.0 * true_positives / NULLIF(flagged, 0),
        2
    ) AS precision_pct,
    ROUND(
        100.0 * true_positives / totals.total_fraud,
        2
    ) AS recall_pct,
    ROUND(
        100.0 * false_positives / totals.total_legitimate,
        4
    ) AS false_positive_rate_pct,
    ROUND(captured_fraud_value, 2) AS captured_fraud_value,
    ROUND(
        100.0 * captured_fraud_value
        / totals.total_fraud_value,
        2
    ) AS value_capture_pct
FROM rule_metrics
CROSS JOIN totals
ORDER BY rule_name;