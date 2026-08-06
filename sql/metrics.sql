-- Core game payment metrics
-- Compatible with PostgreSQL-style SQL.
WITH successful_payments AS (
    SELECT user_id, amount_usd
    FROM payments
    WHERE payment_status = 'Success'
),
user_revenue AS (
    SELECT user_id, SUM(amount_usd) AS revenue_usd
    FROM successful_payments
    GROUP BY user_id
),
base AS (
    SELECT
        u.user_id,
        u.region,
        u.acquisition_channel,
        u.lifecycle_segment,
        u.experiment_group,
        u.retained_day_7,
        CASE WHEN COALESCE(r.revenue_usd, 0) > 0 THEN 1 ELSE 0 END AS is_payer,
        COALESCE(r.revenue_usd, 0) AS revenue_usd
    FROM users u
    LEFT JOIN user_revenue r ON u.user_id = r.user_id
)
SELECT
    region,
    acquisition_channel,
    lifecycle_segment,
    COUNT(DISTINCT user_id) AS users,
    SUM(is_payer) AS payers,
    SUM(revenue_usd) AS revenue_usd,
    1.0 * SUM(is_payer) / COUNT(DISTINCT user_id) AS payer_conversion_rate,
    1.0 * SUM(revenue_usd) / COUNT(DISTINCT user_id) AS arpu_usd,
    CASE WHEN SUM(is_payer) > 0 THEN 1.0 * SUM(revenue_usd) / SUM(is_payer) ELSE 0 END AS arppu_usd,
    AVG(retained_day_7) AS day_7_retention
FROM base
GROUP BY 1, 2, 3
ORDER BY revenue_usd DESC;
