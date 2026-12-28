-- Extra queries I added for delivery and review analysis.
-- Tables are from 01_create_tables.sql, schema analytics.

-- 1. Average delivery days and late % by customer state
SELECT
    c.customer_state,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(EXTRACT(EPOCH FROM (o.order_delivered_customer_date
        - o.order_purchase_timestamp)) / 86400), 1) AS avg_delivery_days,
    ROUND(100.0 * AVG(CASE WHEN o.order_delivered_customer_date
        > o.order_estimated_delivery_date THEN 1 ELSE 0 END), 1) AS late_pct
FROM analytics.orders o
JOIN analytics.customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
HAVING COUNT(*) >= 500
ORDER BY late_pct DESC;

-- 2. Review score by delivery time bucket
SELECT
    CASE
        WHEN days <= 5 THEN '0-5'
        WHEN days <= 10 THEN '6-10'
        WHEN days <= 15 THEN '11-15'
        WHEN days <= 20 THEN '16-20'
        WHEN days <= 30 THEN '21-30'
        ELSE '30+'
    END AS delivery_bucket,
    COUNT(*) AS orders,
    ROUND(AVG(review_score), 2) AS avg_review
FROM (
    SELECT
        EXTRACT(EPOCH FROM (o.order_delivered_customer_date
            - o.order_purchase_timestamp)) / 86400 AS days,
        r.review_score
    FROM analytics.orders o
    JOIN analytics.reviews r ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
) t
GROUP BY delivery_bucket
ORDER BY MIN(days);

-- 3. Repeat customer rate (customer_unique_id is the actual person)
SELECT
    COUNT(*) AS customers,
    SUM(CASE WHEN orders > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(100.0 * AVG(CASE WHEN orders > 1 THEN 1 ELSE 0 END), 1) AS repeat_pct
FROM (
    SELECT c.customer_unique_id, COUNT(*) AS orders
    FROM analytics.orders o
    JOIN analytics.customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
) t;

-- 4. Payment type share for delivered orders
SELECT
    p.payment_type,
    COUNT(*) AS payments,
    ROUND(SUM(p.payment_value), 2) AS payment_value,
    ROUND(100.0 * SUM(p.payment_value)
        / SUM(SUM(p.payment_value)) OVER (), 1) AS share_pct
FROM analytics.payments p
JOIN analytics.orders o ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.payment_type
ORDER BY payment_value DESC;
