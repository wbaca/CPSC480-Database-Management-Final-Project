# Restaurant Order & Inventory Manager

CPSC 408 Database Management — Final Project
Kavin Ravi, Will Baca

A Streamlit app backed by MySQL for managing a restaurant's menu, orders, ingredient
inventory, suppliers and customers. Placing an order automatically subtracts the
ingredients it uses; reports can be exported as CSV.

## Requirements
- MySQL **8.0.16 or newer** (older versions ignore CHECK constraints)
- Python 3.10+

## Setup
1. **Create and load the database**
   ```bash
   mysql -u root -p -e "CREATE DATABASE restaurant_order_inventory"
   mysql -u root -p restaurant_order_inventory < sql/data-dump.sql
   mysql -u root -p restaurant_order_inventory < sql/views_indexes.sql
   ```
2. **Install Python packages**
   ```bash
   python3 -m pip install -r requirements.txt
   ```
3. **Add your MySQL login**: copy `.streamlit/secrets.toml.example` to
   `.streamlit/secrets.toml` and fill in your password.
4. **Run**
   ```bash
   python3 -m streamlit run Database_Connection.py
   ```
   Using `python3 -m` for both commands keeps package installation and Streamlit
   on the same Python interpreter.
   The app opens at http://localhost:8501.

## Project structure
```
Database_Connection.py  home page / entry point (checks the MySQL connection)
pages/                  one file per screen (Streamlit builds the sidebar from these)
db/database.py          Database class: connection, queries, commit/rollback
repos/                  one class per area holding its SQL (MenuRepo, OrderRepo, ...)
sql/                    database dump + views/indexes script
```

## Rubric checklist
| # | Requirement | Where |
|---|---|---|
| 1 | Display records | Every page shows its records in a table: menu items, orders and their line items, ingredients, suppliers, customers and their order history, and each report |
| 2 | Query with filters | Menu (category, show unavailable), Orders (status, date range), Inventory (low stock only, show inactive suppliers), Customers (search by name/email, include inactive), Sales report (date range) |
| 3 | Create | Add menu item, add an ingredient to a menu item, place order (`orders` + `order_item` rows), add ingredient, add supplier, add customer |
| 4 | Delete (soft) | Menu items (`IsAvailable`), suppliers and customers (`IsActive`); each can be restored |
| 5 | Update | Edit menu item, ingredient, supplier or customer; restock an ingredient; change an ingredient amount in a menu item; mark an order completed or voided |
| 6 | Transactions (commit/rollback) | `OrderRepo.place_order`, `OrderRepo.void_order` |
| 7 | CSV export | Reports page |
| 8 | Group-by | Sales by day, popular items |
| 9 | Subquery | Best selling items: items above the average |
| 10 | Two 3-table joins | Popular items (4 tables), customer order history (3 tables) |
| 11 | PK/FK constraints | `sql/data-dump.sql` |
| 12 | Views, indexes | `v_low_stock`: used by the low stock report |
| 13 | 5+ entities | 8 tables |

## Demo video
TODO: link to screen recording
