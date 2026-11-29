-- NaijaMart Inventory Management Database
-- Run this script in MySQL 8.0+.

CREATE DATABASE IF NOT EXISTS naijamart_db;
USE naijamart_db;

CREATE TABLE IF NOT EXISTS products (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    quantity INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_products_name (name),
    CONSTRAINT chk_products_price CHECK (price >= 0),
    CONSTRAINT chk_products_quantity CHECK (quantity >= 0)
);

-- Ten realistic products with illustrative Nigerian market prices (NGN).
INSERT INTO products (name, description, category, price, quantity) VALUES
('Ofada Rice 5kg', 'Locally sourced Ofada rice, 5kg bag', 'Food', 18500.00, 18),
('Indomie Chicken Noodles Pack', 'Instant chicken-flavour noodles, single pack', 'Food', 550.00, 120),
('Golden Penny Vegetable Oil 2L', 'Refined vegetable cooking oil, 2-litre bottle', 'Food', 7800.00, 7),
('Peak Milk Powder 400g', 'Full cream milk powder, 400g tin', 'Beverages', 6200.00, 24),
('Malt Drink 33cl', 'Malt beverage, 330ml bottle', 'Beverages', 900.00, 48),
('Bluetooth Speaker', 'Portable rechargeable Bluetooth speaker', 'Electronics', 14500.00, 6),
('Electric Kettle 1.7L', 'Automatic shut-off electric kettle', 'Electronics', 12500.00, 9),
('Laundry Detergent 1kg', 'Multipurpose laundry detergent powder, 1kg', 'Household', 2800.00, 32),
('Plantain Chips 100g', 'Crunchy packaged plantain chips, 100g', 'Snacks', 750.00, 65),
('Stainless Steel Spoon Set', 'Set of six stainless steel table spoons', 'Household', 3200.00, 14);

-- SELECT: retrieve all products.
SELECT * FROM products;

-- SELECT: product names, prices and quantities only.
SELECT name, price, quantity FROM products;

-- SELECT: products in a particular category (example: Food).
SELECT * FROM products WHERE category = 'Food';

-- SELECT: products priced above ₦5,000.
SELECT * FROM products WHERE price > 5000.00;

-- SELECT: products with stock quantities below 10.
SELECT * FROM products WHERE quantity < 10;

-- ORDER BY: products alphabetically by name.
SELECT * FROM products ORDER BY name ASC;

-- ORDER BY: most expensive to cheapest.
SELECT * FROM products ORDER BY price DESC;

-- LIMIT: five cheapest products.
SELECT * FROM products ORDER BY price ASC LIMIT 5;

-- LIMIT: three products with the highest stock quantities.
SELECT * FROM products ORDER BY quantity DESC LIMIT 3;

-- UPDATE: change the price of one identified product.
UPDATE products SET price = 19000.00 WHERE id = 1;

-- UPDATE: change the stock quantity of one identified product.
UPDATE products SET quantity = 25 WHERE id = 2;

-- UPDATE: change the category of one identified product.
UPDATE products SET category = 'Kitchen Appliances' WHERE id = 7;

-- DELETE: delete a particular product by ID.
DELETE FROM products WHERE id = 10;

-- Verify the remaining products after deletion.
SELECT * FROM products ORDER BY id;
