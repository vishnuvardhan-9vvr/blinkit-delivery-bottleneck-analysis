
USE blinkit_ops;


-- =========================================================
-- C1: CITY-WISE DELIVERY PERFORMANCE
-- =========================================================

SELECT
    c.city,
    COUNT(*) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1)
        AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2)
        AS avg_delivery_minutes
FROM orders o
JOIN dark_stores s
    ON o.store_id = s.store_id
JOIN clusters c
    ON s.cluster_id = c.cluster_id
GROUP BY c.city
ORDER BY c.city;


-- =========================================================
-- C2: HOUR-WISE DELIVERY PERFORMANCE
-- =========================================================

SELECT
    o.order_hour,
    COUNT(*) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1)
        AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2)
        AS avg_delivery_minutes
FROM orders o
GROUP BY o.order_hour
ORDER BY o.order_hour;


-- =========================================================
-- C3: CLUSTER-WISE DELIVERY PERFORMANCE
-- =========================================================

SELECT
    c.cluster_name,
    c.city,
    COUNT(*) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1)
        AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2)
        AS avg_delivery_minutes
FROM orders o
JOIN dark_stores s
    ON o.store_id = s.store_id
JOIN clusters c
    ON s.cluster_id = c.cluster_id
GROUP BY c.cluster_id, c.cluster_name, c.city
ORDER BY compliance_pct ASC;


-- =========================================================
-- C4: CATEGORY-WISE DELIVERY PERFORMANCE
-- =========================================================

SELECT
    cat.category_name,
    COUNT(*) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1)
        AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2)
        AS avg_delivery_minutes
FROM orders o
JOIN categories cat
    ON o.category_id = cat.category_id
GROUP BY cat.category_id, cat.category_name
ORDER BY compliance_pct ASC;


-- =========================================================
-- C5: THREE WORST CLUSTER AND DAY-PART COMBINATIONS
-- Uses two CTEs, HAVING and RANK()
-- =========================================================

WITH cell_stats AS (

    SELECT
        c.cluster_name,
        o.day_part,
        COUNT(*) AS orders,
        ROUND(
            100.0 * SUM(o.within_10_min) / COUNT(*), 1
        ) AS compliance_pct,
        SUM(CASE WHEN o.within_10_min = 0 THEN 1 ELSE 0 END)
            AS late_orders

    FROM orders o
    JOIN dark_stores s
        ON o.store_id = s.store_id
    JOIN clusters c
        ON s.cluster_id = c.cluster_id

    GROUP BY c.cluster_name, o.day_part

    HAVING COUNT(*) >= 100

),

ranked_cells AS (

    SELECT
        cluster_name,
        day_part,
        orders,
        compliance_pct,
        late_orders,
        RANK() OVER (
            ORDER BY compliance_pct ASC
        ) AS rnk

    FROM cell_stats

)

SELECT
    cluster_name,
    day_part,
    orders,
    compliance_pct,
    late_orders,
    rnk
FROM ranked_cells
WHERE rnk <= 3
ORDER BY rnk;


-- =========================================================
-- C6: WORST CLUSTER IN EACH CITY
-- Uses CTE and RANK() PARTITION BY
-- =========================================================

WITH cluster_stats AS (

    SELECT
        c.city,
        c.cluster_name,
        COUNT(*) AS orders,
        ROUND(
            100.0 * SUM(o.within_10_min) / COUNT(*), 1
        ) AS compliance_pct

    FROM orders o
    JOIN dark_stores s
        ON o.store_id = s.store_id
    JOIN clusters c
        ON s.cluster_id = c.cluster_id

    GROUP BY c.city, c.cluster_id, c.cluster_name

),

ranked_clusters AS (

    SELECT
        city,
        cluster_name,
        orders,
        compliance_pct,

        RANK() OVER (
            PARTITION BY city
            ORDER BY compliance_pct ASC
        ) AS rnk

    FROM cluster_stats

)

SELECT
    city,
    cluster_name,
    orders,
    compliance_pct
FROM ranked_clusters
WHERE rnk = 1
ORDER BY city;


-- =========================================================
-- C7: STORES MORE THAN 20 PERCENTAGE POINTS
-- BELOW NETWORK COMPLIANCE
-- Uses CTE and subquery
-- =========================================================

WITH store_stats AS (

    SELECT
        s.store_id,
        s.store_name,
        COUNT(*) AS orders,

        ROUND(
            100.0 * SUM(o.within_10_min) / COUNT(*), 1
        ) AS compliance_pct

    FROM orders o
    JOIN dark_stores s
        ON o.store_id = s.store_id

    GROUP BY s.store_id, s.store_name

)

SELECT
    store_id,
    store_name,
    orders,
    compliance_pct

FROM store_stats

WHERE compliance_pct < (

    SELECT
        100.0 * SUM(within_10_min) / COUNT(*)
    FROM orders

) - 20

ORDER BY compliance_pct ASC;


-- =========================================================
-- C8: WEEKLY CITY-WISE COMPLIANCE TREND
-- =========================================================

SELECT
    c.city,
    o.order_week,
    COUNT(*) AS orders,

    ROUND(
        100.0 * SUM(o.within_10_min) / COUNT(*), 1
    ) AS compliance_pct

FROM orders o
JOIN dark_stores s
    ON o.store_id = s.store_id
JOIN clusters c
    ON s.cluster_id = c.cluster_id

GROUP BY c.city, o.order_week

ORDER BY c.city, o.order_week;


-- =========================================================
-- C9: TOP THREE SOURCES OF LATE ORDERS
-- =========================================================

SELECT
    c.cluster_name,
    o.day_part,

    COUNT(*) AS late_orders,

    SUM(o.order_value_inr) AS late_order_value_inr

FROM orders o
JOIN dark_stores s
    ON o.store_id = s.store_id
JOIN clusters c
    ON s.cluster_id = c.cluster_id

WHERE o.delivery_minutes > 10

GROUP BY c.cluster_name, o.day_part

ORDER BY late_orders DESC

LIMIT 3;


-- =========================================================
-- C9b: TOTAL LATE ORDERS
-- =========================================================

SELECT
    COUNT(*) AS total_late_orders

FROM orders

WHERE delivery_minutes > 10;


-- =========================================================
-- C10(a): COUNT AND DISTINCT COUNT
-- =========================================================

SELECT
    COUNT(*) AS total_rows,

    COUNT(DISTINCT order_id) AS distinct_order_id,

    COUNT(DISTINCT store_id) AS distinct_store_id,

    COUNT(DISTINCT category_id) AS distinct_category_id,

    COUNT(DISTINCT order_hour) AS distinct_order_hour,

    COUNT(DISTINCT day_part) AS distinct_day_part

FROM orders;


-- =========================================================
-- C10(b): CREATE COMPOSITE INDEX
-- =========================================================

CREATE INDEX idx_orders_store_hour
ON orders (store_id, order_hour);


-- Display the two index columns

SHOW INDEX FROM orders
WHERE Key_name = 'idx_orders_store_hour';


-- =========================================================
-- C10(c): EXPLAIN THE THREE FILTER QUERIES
-- =========================================================

EXPLAIN
SELECT *
FROM orders
WHERE store_id = 5;


EXPLAIN
SELECT *
FROM orders
WHERE store_id = 5
AND order_hour = 19;


EXPLAIN
SELECT *
FROM orders
WHERE order_hour = 19;


-- =========================================================
-- D1-H2: FRESH PRODUCE COMPARISON
-- Exclude Koramangala-HSR Afternoon
-- =========================================================

SELECT

    CASE
        WHEN cat.category_name = 'Fresh Produce'
        THEN 'Fresh Produce'
        ELSE 'All Other Categories'
    END AS category_group,

    COUNT(*) AS orders,

    ROUND(
        100.0 * SUM(o.within_10_min) / COUNT(*), 1
    ) AS compliance_pct

FROM orders o

JOIN dark_stores s
    ON o.store_id = s.store_id

JOIN clusters c
    ON s.cluster_id = c.cluster_id

JOIN categories cat
    ON o.category_id = cat.category_id

WHERE NOT (
    c.cluster_name = 'Koramangala-HSR'
    AND o.day_part = 'Afternoon'
)

GROUP BY category_group

ORDER BY category_group;



EXPLAIN FORMAT=JSON
SELECT *
FROM orders
WHERE order_hour = 19;



-- A4a: Count orders with missing stores

SELECT COUNT(*) AS missing_store_orders
FROM orders o
LEFT JOIN dark_stores ds
    ON o.store_id = ds.store_id
WHERE ds.store_id IS NULL;




-- A4b: Order count for every store

SELECT
    ds.store_id,
    ds.store_name,
    COUNT(o.order_id) AS order_count
FROM dark_stores ds
LEFT JOIN orders o
    ON ds.store_id = o.store_id
GROUP BY ds.store_id, ds.store_name
ORDER BY order_count ASC;



-- A4c: Compare COUNT(*) with COUNT(order_id)

SELECT
    ds.store_id,
    ds.store_name,
    COUNT(*) AS order_count
FROM dark_stores ds
LEFT JOIN orders o
    ON ds.store_id = o.store_id
GROUP BY ds.store_id, ds.store_name
ORDER BY order_count ASC;




-- A5: Transaction demonstration

START TRANSACTION;

-- Count orders for store 16 in week 8
SELECT COUNT(*) AS store_16_week_8_orders
FROM orders
WHERE store_id = 16
AND order_week = 8;

-- Delete those orders
DELETE FROM orders
WHERE store_id = 16
AND order_week = 8;

-- Count all orders after DELETE
SELECT COUNT(*) AS orders_after_delete
FROM orders;

-- Roll back the deletion
ROLLBACK;

-- Count all orders after ROLLBACK
SELECT COUNT(*) AS orders_after_rollback
FROM orders;


START TRANSACTION;

SELECT COUNT(*) AS store_16_week_8_orders
FROM orders
WHERE store_id = 16 AND order_week = 8;

DELETE FROM orders
WHERE store_id = 16 AND order_week = 8;

SELECT COUNT(*) AS orders_after_delete
FROM orders;

ROLLBACK;

SELECT COUNT(*) AS orders_after_rollback
FROM orders;




