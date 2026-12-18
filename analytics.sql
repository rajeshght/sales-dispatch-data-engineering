-- 1. Total dispatched quantity in tonnes
SELECT ROUND(SUM(net_weight_kg) / 1000.0, 3) AS total_dispatch_tonnes
FROM stg_weighbridge;

-- 2. Customer-wise ordered quantity
SELECT c.customer_name,
       ROUND(SUM(s.ordered_quantity_kg) / 1000.0, 3) AS ordered_tonnes
FROM stg_customers c
JOIN stg_sales_orders s ON s.customer_id = c.customer_id
GROUP BY c.customer_name
ORDER BY ordered_tonnes DESC;

-- 3. Truck turnaround time
SELECT truck_number, in_time, out_time, turnaround_minutes
FROM stg_truck_movements
ORDER BY turnaround_minutes DESC NULLS LAST;

-- 4. Trucks with turnaround above 120 minutes
SELECT truck_number, turnaround_minutes
FROM stg_truck_movements
WHERE turnaround_minutes > 120
ORDER BY turnaround_minutes DESC;

-- 5. Dispatch by product
SELECT s.product_name,
       ROUND(SUM(w.net_weight_kg) / 1000.0, 3) AS dispatched_tonnes
FROM stg_sales_orders s
JOIN stg_truck_movements t ON t.order_id = s.order_id
JOIN stg_weighbridge w ON w.movement_id = t.movement_id
GROUP BY s.product_name
ORDER BY dispatched_tonnes DESC;

-- 6. Rank customers by ordered quantity (window function)
WITH customer_totals AS (
    SELECT c.customer_id, c.customer_name,
           SUM(s.ordered_quantity_kg) AS total_ordered_kg
    FROM stg_customers c
    JOIN stg_sales_orders s ON s.customer_id = c.customer_id
    GROUP BY c.customer_id, c.customer_name
)
SELECT customer_name, total_ordered_kg,
       DENSE_RANK() OVER (ORDER BY total_ordered_kg DESC) AS customer_rank
FROM customer_totals;
