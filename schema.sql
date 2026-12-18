-- Create these tables inside sales_dispatch_db.
-- Staging tables are intentionally permissive for this learning project.

CREATE TABLE IF NOT EXISTS stg_customers (
    customer_id INTEGER,
    customer_name VARCHAR(100),
    location VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS stg_sales_orders (
    order_id INTEGER,
    customer_id INTEGER,
    order_date DATE,
    product_name VARCHAR(100),
    ordered_quantity_kg NUMERIC(12,2),
    order_status VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS stg_truck_movements (
    movement_id INTEGER,
    order_id INTEGER,
    truck_number VARCHAR(30),
    in_time TIMESTAMP,
    out_time TIMESTAMP,
    turnaround_minutes NUMERIC(12,2)
);

CREATE TABLE IF NOT EXISTS stg_weighbridge (
    weighment_id INTEGER,
    movement_id INTEGER,
    gross_weight_kg NUMERIC(12,2),
    tare_weight_kg NUMERIC(12,2),
    net_weight_kg NUMERIC(12,2),
    dispatch_tonnes NUMERIC(12,3)
);
