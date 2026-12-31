-- Build clean, order-level analytical mart from the 9 Olist raw CSVs.
-- Placeholder __RAW_DIR__ is replaced at runtime by src/build_mart.py.

WITH orders_clean AS (
    SELECT
        order_id,
        customer_id,
        order_status,
        order_purchase_timestamp,
        order_approved_at,
        order_delivered_carrier_date,
        order_delivered_customer_date,
        order_estimated_delivery_date,
        DATE_DIFF('day', CAST(order_purchase_timestamp AS DATE), CAST(order_delivered_customer_date AS DATE)) AS actual_delivery_days,
        DATE_DIFF('day', CAST(order_estimated_delivery_date AS DATE), CAST(order_delivered_customer_date AS DATE)) AS delay_days,
        DATE_DIFF('day', CAST(order_estimated_delivery_date AS DATE), CAST(order_delivered_customer_date AS DATE)) > 0 AS is_delayed,
        DATE_TRUNC('month', order_purchase_timestamp) AS purchase_month
    FROM read_csv_auto('__RAW_DIR__/olist_orders_dataset.csv')
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_delivered_customer_date >= order_purchase_timestamp
),

items_agg AS (
    SELECT
        oi.order_id,
        COUNT(*) AS items_count,
        ROUND(SUM(oi.price), 2) AS items_total_price,
        ROUND(SUM(oi.freight_value), 2) AS freight_total_value,
        ARG_MAX(
            COALESCE(t.product_category_name_english, p.product_category_name, 'unknown'),
            oi.price
        ) AS primary_category
    FROM read_csv_auto('__RAW_DIR__/olist_order_items_dataset.csv') oi
    LEFT JOIN read_csv_auto('__RAW_DIR__/olist_products_dataset.csv') p
        ON oi.product_id = p.product_id
    LEFT JOIN read_csv_auto('__RAW_DIR__/product_category_name_translation.csv') t
        ON p.product_category_name = t.product_category_name
    GROUP BY oi.order_id
),

payments_agg AS (
    SELECT
        order_id,
        ROUND(SUM(payment_value), 2) AS payment_total_value,
        COUNT(*) AS payment_methods_count,
        ARG_MAX(payment_type, payment_value) AS primary_payment_type
    FROM read_csv_auto('__RAW_DIR__/olist_order_payments_dataset.csv')
    GROUP BY order_id
),

reviews_dedup AS (
    SELECT
        order_id,
        review_score
    FROM (
        SELECT
            order_id,
            review_score,
            ROW_NUMBER() OVER (
                PARTITION BY order_id
                ORDER BY review_answer_timestamp DESC, review_creation_date DESC
            ) AS rn
        FROM read_csv_auto('__RAW_DIR__/olist_order_reviews_dataset.csv')
    )
    WHERE rn = 1
)

SELECT
    o.order_id,
    o.customer_id,
    c.customer_unique_id,
    c.customer_city,
    c.customer_state,
    o.purchase_month,
    o.order_purchase_timestamp,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    o.actual_delivery_days,
    o.delay_days,
    o.is_delayed,
    COALESCE(i.items_count, 0) AS items_count,
    COALESCE(i.items_total_price, 0.0) AS items_total_price,
    COALESCE(i.freight_total_value, 0.0) AS freight_total_value,
    COALESCE(i.primary_category, 'unknown') AS primary_category,
    COALESCE(p.payment_total_value, 0.0) AS payment_total_value,
    COALESCE(p.payment_methods_count, 0) AS payment_methods_count,
    COALESCE(p.primary_payment_type, 'unknown') AS primary_payment_type,
    r.review_score
FROM orders_clean o
LEFT JOIN read_csv_auto('__RAW_DIR__/olist_customers_dataset.csv') c
    ON o.customer_id = c.customer_id
LEFT JOIN items_agg i
    ON o.order_id = i.order_id
LEFT JOIN payments_agg p
    ON o.order_id = p.order_id
LEFT JOIN reviews_dedup r
    ON o.order_id = r.order_id
WHERE COALESCE(i.items_total_price, 0.0) >= 0
  AND COALESCE(i.freight_total_value, 0.0) >= 0;
