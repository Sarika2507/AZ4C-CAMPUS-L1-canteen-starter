
-- Part B: SQL queries

-- Q1 Revenue per menu category, highest first.
-- Columns: category, revenue (rounded to 2 decimals).
SELECT
    m.category,
    ROUND(SUM(o.qty * m.price), 2) AS revenue
FROM orders o
JOIN menu m ON o.item = m.item
GROUP BY m.category
ORDER BY revenue DESC;


-- Q2 The top 5 students by money spent, highest first (a tie: by student_id).
-- Columns: student_id, spent (2 decimals).
SELECT
    o.student_id,
    ROUND(SUM(o.qty * m.price), 2) AS spent
FROM orders o
JOIN menu m ON o.item = m.item
GROUP BY o.student_id
ORDER BY spent DESC, o.student_id ASC
LIMIT 5;


-- Q3 The menu items nobody ordered, in alphabetical order.
-- Column: item.
SELECT
    m.item
FROM menu m
LEFT JOIN orders o ON m.item = o.item
WHERE o.item IS NULL
ORDER BY m.item ASC;


-- Q4 For each day, the item sold most by quantity.
-- A tie is resolved alphabetically.
-- Columns: day, item, qty.
WITH daily_item_sales AS (
    SELECT
        day,
        item,
        SUM(qty) AS qty
    FROM orders
    GROUP BY day, item
),
ranked_sales AS (
    SELECT
        day,
        item,
        qty,
        ROW_NUMBER() OVER (
            PARTITION BY day
            ORDER BY qty DESC, item ASC
        ) AS position
    FROM daily_item_sales
)
SELECT
    day,
    item,
    qty
FROM ranked_sales
WHERE position = 1
ORDER BY day ASC;


-- Q5 Share of orders paid by each payment method.
-- Percentage rounded to 1 decimal, highest first.
SELECT
    payment,
    ROUND(
        100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders),
        1
    ) AS pct
FROM orders
GROUP BY payment
ORDER BY pct DESC, payment ASC;
