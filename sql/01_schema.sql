CREATE DATABASE IF NOT EXISTS retail360;
USE retail360;

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_segment VARCHAR(30) NOT NULL,
    signup_date DATE NOT NULL,
    city VARCHAR(50) NOT NULL,
    INDEX idx_customer_segment (customer_segment),
    INDEX idx_city (city)
);

CREATE TABLE orders (
    order_id VARCHAR(20) PRIMARY KEY,
    order_date DATE NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    product VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(12, 2) NOT NULL CHECK (unit_price >= 0),
    discount_pct DECIMAL(5, 2) NOT NULL CHECK (discount_pct >= 0 AND discount_pct <= 1),
    region VARCHAR(30) NOT NULL,
    sales_channel VARCHAR(30) NOT NULL,
    order_status VARCHAR(20) NOT NULL,
    revenue DECIMAL(14, 2) NOT NULL,
    cost DECIMAL(14, 2) NOT NULL,
    profit DECIMAL(14, 2) NOT NULL,
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX idx_order_date (order_date),
    INDEX idx_customer_id (customer_id),
    INDEX idx_category (category),
    INDEX idx_region (region),
    INDEX idx_status (order_status)
);

-- ============================================================================
-- DATA IMPORT INSTRUCTIONS (MySQL Workbench / CLI)
-- ============================================================================
-- 1. Import `customers` FIRST to satisfy foreign key constraints:
--    LOAD DATA LOCAL INFILE 'data/raw/customers_demo.csv'
--    INTO TABLE customers
--    FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n'
--    IGNORE 1 ROWS (customer_id, customer_segment, signup_date, city);
--
-- 2. Import `orders` SECOND:
--    LOAD DATA LOCAL INFILE 'data/raw/orders_demo.csv'
--    INTO TABLE orders
--    FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n'
--    IGNORE 1 ROWS (order_id, order_date, customer_id, product, category, quantity,
--                   unit_price, discount_pct, region, sales_channel, order_status,
--                   revenue, cost, profit);
