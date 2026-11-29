# NaijaMart MySQL Inventory Management

## Run
Open `naijamart_inventory.sql` in MySQL Workbench or another MySQL client and execute it against a MySQL 8.0+ server. The script creates `naijamart_db`, creates `products`, inserts 10 products, runs the required retrieval/sorting/limiting queries, demonstrates three updates, deletes product ID 10, and selects the remaining rows.

Prices are illustrative Nigerian market prices in naira and are sample data, not live quotes. The script uses no JOINs, foreign keys, or related tables.

## Screenshot submission checklist
Capture screenshots in MySQL Workbench after executing the script:
1. `naijamart_db` and the `products` table in the schema navigator / table structure.
2. Result grid for `SELECT * FROM products;` and representative filtering queries.
3. Result grids for the `ORDER BY` / `LIMIT` queries.
4. Action output and follow-up SELECT showing UPDATE results.
5. DELETE action output and final `SELECT * FROM products ORDER BY id;`.

Screenshots are not pre-generated because they need to show your own running MySQL instance and client results.
